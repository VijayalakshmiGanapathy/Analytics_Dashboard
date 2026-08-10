"""
Unit tests for core.api_client
"""


from unittest.mock import MagicMock, patch

from core.api_client import APIClient



from config.config import MAX_RETRIES

import pytest
import requests

class TestAPIClientConfiguration:
    """Tests for APIClient configuration and authentication."""

    @patch("core.api_client.requests.Session")
    def test_init(self, mock_session):
        """Verify APIClient initializes session and token."""
        mock_session_instance = MagicMock()
        mock_session.return_value = mock_session_instance

        # Act
        client = APIClient()

        # Assert
        assert client.session == mock_session_instance
        assert client.token is None

    @patch("core.api_client.requests.Session")
    def test_set_token(self, mock_session):
        """Verify set_token() stores token and updates session headers."""
        mock_session_instance = MagicMock()
        mock_session.return_value = mock_session_instance

        client = APIClient()

        token = "dummy_jwt_token"

        # Act
        client.set_token(token)

        # Assert
        assert client.token == token

        mock_session_instance.headers.update.assert_called_once_with(
            {
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            }
        )

    @patch("core.api_client.requests.Session")
    def test_clear_token(self, mock_session):
        """Verify clear_token() removes authentication."""
        mock_session_instance = MagicMock()
        mock_session.return_value = mock_session_instance

        client = APIClient()
        client.token = "dummy_jwt_token"

        # Act
        client.clear_token()

        # Assert
        assert client.token is None

        mock_session_instance.headers.pop.assert_called_once_with(
            "Authorization",
            None,
        )

class TestAPIClientBehavior:

    @patch("core.api_client.requests.Session")
    def test_request_success(self, mock_session):
        """Verify request() returns a successful response."""

        # Arrange
        mock_session_instance = MagicMock()
        mock_session.return_value = mock_session_instance

        mock_response = MagicMock()
        mock_response.ok = True

        mock_session_instance.request.return_value = mock_response

        client = APIClient()

        # Act
        response = client.request(
            method="GET",
            url="https://test.com",
        )

        # Assert
        assert response == mock_response

        mock_session_instance.request.assert_called_once_with(
            method="GET",
            url="https://test.com",
            timeout=1000,
        )

    @patch("core.api_client.requests.Session")
    def test_request_uses_custom_retry_count(self, mock_session):
        """Verify custom retry count is used."""

        # Arrange
        mock_session_instance = MagicMock()
        mock_session.return_value = mock_session_instance

        mock_session_instance.request.side_effect = requests.ConnectionError

        client = APIClient()

        # Act / Assert
        with pytest.raises(requests.ConnectionError):
            client.request(
                method="GET",
                url="https://test.com",
                retries=5,
            )

        assert mock_session_instance.request.call_count == 5  



    @patch("core.api_client.time.sleep")
    @patch("core.api_client.requests.Session")
    def test_request_uses_default_retry_count(
        self,
        mock_session,
        mock_sleep,
    ):
        """Verify MAX_RETRIES is used by default."""

        mock_session_instance = MagicMock()
        mock_session.return_value = mock_session_instance

        mock_session_instance.request.side_effect = requests.ConnectionError

        client = APIClient()

        with pytest.raises(requests.ConnectionError):
            client.request(
                method="GET",
                url="https://test.com",
            )

        assert mock_session_instance.request.call_count == MAX_RETRIES


    @patch("core.api_client.requests.Session")
    def test_request_http_error(self, mock_session):
        """Verify HTTP errors call raise_for_status()."""

        mock_session_instance = MagicMock()
        mock_session.return_value = mock_session_instance

        mock_response = MagicMock()
        mock_response.ok = False

        mock_response.raise_for_status.side_effect = requests.HTTPError

        mock_session_instance.request.return_value = mock_response

        client = APIClient()

        with pytest.raises(requests.HTTPError):
            client.request(
                method="GET",
                url="https://test.com",
                retries=1,
            )

        mock_response.raise_for_status.assert_called_once()


    @patch("core.api_client.time.sleep")
    @patch("core.api_client.requests.Session")
    def test_request_retry_then_success(
        self,
        mock_session,
        mock_sleep,
    ):
        """Verify request succeeds after retry."""

        mock_session_instance = MagicMock()
        mock_session.return_value = mock_session_instance

        mock_response = MagicMock()
        mock_response.ok = True

        mock_session_instance.request.side_effect = [
            requests.ConnectionError,
            mock_response,
        ]

        client = APIClient()

        response = client.request(
            method="GET",
            url="https://test.com",
            retries=2,
        )

        assert response == mock_response

        assert mock_session_instance.request.call_count == 2

        mock_sleep.assert_called_once()


    @patch("core.api_client.time.sleep")
    @patch("core.api_client.requests.Session")
    def test_request_retry_exhausted(
        self,
        mock_session,
        mock_sleep,
    ):
        """Verify exception is raised after all retries fail."""

        mock_session_instance = MagicMock()
        mock_session.return_value = mock_session_instance

        mock_session_instance.request.side_effect = requests.ConnectionError

        client = APIClient()

        with pytest.raises(requests.ConnectionError):
            client.request(
                method="GET",
                url="https://test.com",
                retries=3,
            )

        assert mock_session_instance.request.call_count == 3

        assert mock_sleep.call_count == 2




    @patch.object(APIClient, "request")
    def test_get(self, mock_request):
        """Verify get() delegates to request()."""

        # Arrange
        client = APIClient()

        url = "https://test.com"
        params = {"study": "ABC"}

        # Act
        client.get(
            url=url,
            params=params,
        )

        # Assert
        mock_request.assert_called_once_with(
            "GET",
            url,
            params=params,
        )

    @patch.object(APIClient, "request")
    def test_post(self, mock_request):
        """Verify post() delegates to request()."""

        # Arrange
        client = APIClient()

        url = "https://test.com"

        params = {"id": 1}

        json_data = {"name": "Study"}

        # Act
        client.post(
            url=url,
            params=params,
            json=json_data,
        )

        # Assert
        mock_request.assert_called_once_with(
            "POST",
            url,
            params=params,
            json=json_data,
            files=None,
            data=None,
            retries=None,
            timeout=1000,
        )

    @patch.object(APIClient, "request")
    def test_put(self, mock_request):
        """Verify put() delegates to request()."""

        # Arrange
        client = APIClient()

        url = "https://test.com"

        # Act
        client.put(
            url=url,
            json={"status": "Complete"},
        )

        # Assert
        mock_request.assert_called_once_with(
            "PUT",
            url,
            json={"status": "Complete"},
        )

    @patch.object(APIClient, "request")
    def test_delete(self, mock_request):
        """Verify delete() delegates to request()."""

        # Arrange
        client = APIClient()

        url = "https://test.com"

        # Act
        client.delete(
            url=url,
        )

        # Assert
        mock_request.assert_called_once_with(
            "DELETE",
            url,
        )



import pytest
import requests
from unittest.mock import MagicMock, patch

from core.api_client import APIClient


@pytest.mark.parametrize(
        "status_code", 
        [400, 401, 403, 404, 500]
        )
def test_request_http_status_errors(status_code):
    """Verify HTTP error responses raise HTTPError."""

    with patch("core.api_client.requests.Session") as mock_session:
        # Arrange
        mock_session_instance = MagicMock()
        mock_session.return_value = mock_session_instance

        mock_response = MagicMock()
        mock_response.ok = False
        mock_response.status_code = status_code
        mock_response.text = "API Error"
        mock_response.raise_for_status.side_effect = requests.HTTPError

        mock_session_instance.request.return_value = mock_response

        client = APIClient()

        # Act / Assert
        with pytest.raises(requests.HTTPError):
            client.request(
                method="GET",
                url="https://test.com",
                retries=1,
            )

        mock_response.raise_for_status.assert_called_once()

@patch("core.api_client.time.sleep")
@patch("core.api_client.requests.Session")
def test_connection_error(
    mock_session,
    mock_sleep,
):
    """Verify ConnectionError is raised after retries."""

    # Arrange
    mock_session_instance = MagicMock()
    mock_session.return_value = mock_session_instance

    mock_session_instance.request.side_effect = requests.ConnectionError

    client = APIClient()

    # Act / Assert
    with pytest.raises(requests.ConnectionError):
        client.request(
            method="GET",
            url="https://test.com",
            retries=2,
        )

    assert mock_session_instance.request.call_count == 2
    assert mock_sleep.call_count == 1


@patch("core.api_client.time.sleep")
@patch("core.api_client.requests.Session")
def test_timeout_error(
    mock_session,
    mock_sleep,
):
    """Verify Timeout exception is retried."""

    # Arrange
    mock_session_instance = MagicMock()
    mock_session.return_value = mock_session_instance

    mock_session_instance.request.side_effect = requests.Timeout

    client = APIClient()

    # Act / Assert
    with pytest.raises(requests.Timeout):
        client.request(
            method="GET",
            url="https://test.com",
            retries=3,
        )

    assert mock_session_instance.request.call_count == 3
    assert mock_sleep.call_count == 2


@patch("core.api_client.time.sleep")
@patch("core.api_client.requests.Session")
def test_request_exception(
    mock_session,
    mock_sleep,
):
    """Verify generic RequestException is retried."""

    # Arrange
    mock_session_instance = MagicMock()
    mock_session.return_value = mock_session_instance

    mock_session_instance.request.side_effect = requests.RequestException

    client = APIClient()

    # Act / Assert
    with pytest.raises(requests.RequestException):
         client.request(
            method="GET",
            url="https://test.com",
            retries=2,
        )

    assert mock_session_instance.request.call_count == 2