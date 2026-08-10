"""
Unit tests for core.auth
"""

from unittest.mock import MagicMock, patch

from core.auth import AuthManager

from config.constants import (
    AUTH_BASE_URL,
    LOGIN_ENDPOINT,
)

import pytest

class TestAuthManagerConfiguration:
    """Tests for AuthManager configuration."""

    def test_init(self):
        """Verify AuthManager initializes correctly."""

        # Arrange
        mock_client = MagicMock()

        # Act
        auth_manager = AuthManager(mock_client)

        # Assert
        assert auth_manager.client == mock_client


class TestAuthManagerBehavior:
    """Tests for AuthManager login."""

    @patch("core.auth.os.getenv")
    def test_login_success(self, mock_getenv):
        """Verify login succeeds and returns access token."""

        # Arrange
        mock_getenv.side_effect = [
            "test_user",
            "test_password",
        ]

        mock_client = MagicMock()

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "jwt_token"
        }

        mock_client.post.return_value = mock_response

        auth_manager = AuthManager(mock_client)

        # Act
        token = auth_manager.login()

        # Assert
        assert token == "jwt_token"

    @patch("core.auth.os.getenv")
    def test_login_payload(self, mock_getenv):
        """Verify login sends the correct payload."""

        # Arrange
        username = "test_user"
        password = "test_password"

        mock_getenv.side_effect = [
            username,
            password,
        ]

        mock_client = MagicMock()

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "jwt_token"
        }

        mock_client.post.return_value = mock_response

        auth_manager = AuthManager(mock_client)

        # Act
        auth_manager.login()

        # Assert
        mock_client.post.assert_called_once_with(
            AUTH_BASE_URL + LOGIN_ENDPOINT,
            json={
                "username": username,
                "password": password,
            },
        )

    @patch("core.auth.os.getenv")
    def test_login_sets_token(self, mock_getenv):
        """Verify login stores the access token."""

        # Arrange
        mock_getenv.side_effect = [
            "test_user",
            "test_password",
        ]

        mock_client = MagicMock()

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "jwt_token"
        }

        mock_client.post.return_value = mock_response

        auth_manager = AuthManager(mock_client)

        # Act
        auth_manager.login()

        # Assert
        mock_client.set_token.assert_called_once_with(
            "jwt_token",
        )

    @patch("core.auth.os.getenv")
    def test_login_reads_environment_variables(self, mock_getenv):
        """Verify USERNAME and PASSWORD are read from environment."""

        # Arrange
        mock_getenv.side_effect = [
            "test_user",
            "test_password",
        ]

        mock_client = MagicMock()

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "jwt_token"
        }

        mock_client.post.return_value = mock_response

        auth_manager = AuthManager(mock_client)

        # Act
        auth_manager.login()

        # Assert
        assert mock_getenv.call_count == 2

        mock_getenv.assert_any_call("USERNAME")
        mock_getenv.assert_any_call("PASSWORD")


    @patch("core.auth.os.getenv")
    def test_login_missing_username(self, mock_getenv):
        """Verify login handles missing username."""

        # Arrange
        mock_getenv.side_effect = [
            None,
            "test_password",
        ]

        mock_client = MagicMock()

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "jwt_token",
        }

        mock_client.post.return_value = mock_response

        auth_manager = AuthManager(mock_client)

        # Act
        auth_manager.login()

        # Assert
        mock_client.post.assert_called_once_with(
            AUTH_BASE_URL + LOGIN_ENDPOINT,
            json={
                "username": None,
                "password": "test_password",
            },
        )


    @patch("core.auth.os.getenv")
    def test_login_missing_password(self, mock_getenv):
        """Verify login handles missing password."""

        # Arrange
        mock_getenv.side_effect = [
            "test_user",
            None,
        ]

        mock_client = MagicMock()

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "jwt_token",
        }

        mock_client.post.return_value = mock_response

        auth_manager = AuthManager(mock_client)

        # Act
        auth_manager.login()

        # Assert
        mock_client.post.assert_called_once_with(
            AUTH_BASE_URL + LOGIN_ENDPOINT,
            json={
                "username": "test_user",
                "password": None,
            },
        )


    @patch("core.auth.os.getenv")
    def test_login_api_failure(self, mock_getenv):
        """Verify login propagates API request failures."""

        # Arrange
        mock_getenv.side_effect = [
            "test_user",
            "test_password",
        ]

        mock_client = MagicMock()
        mock_client.post.side_effect = Exception("API Failure")

        auth_manager = AuthManager(mock_client)

        # Act / Assert
        with pytest.raises(Exception, match="API Failure"):
            auth_manager.login()


    @patch("core.auth.os.getenv")
    def test_login_invalid_json(self, mock_getenv):
        """Verify invalid JSON response is propagated."""

        # Arrange
        mock_getenv.side_effect = [
            "test_user",
            "test_password",
        ]

        mock_client = MagicMock()

        mock_response = MagicMock()
        mock_response.json.side_effect = ValueError("Invalid JSON")

        mock_client.post.return_value = mock_response

        auth_manager = AuthManager(mock_client)

        # Act / Assert
        with pytest.raises(ValueError, match="Invalid JSON"):
            auth_manager.login()


    @patch("core.auth.os.getenv")
    def test_login_missing_access_token(self, mock_getenv):
        """Verify KeyError is raised when access_token is missing."""

        # Arrange
        mock_getenv.side_effect = [
            "test_user",
            "test_password",
        ]

        mock_client = MagicMock()

        mock_response = MagicMock()
        mock_response.json.return_value = {}

        mock_client.post.return_value = mock_response

        auth_manager = AuthManager(mock_client)

        # Act / Assert
        with pytest.raises(KeyError):
            auth_manager.login()



    @patch("core.auth.os.getenv")
    def test_login_set_token_failure(self, mock_getenv):
        """Verify exception from set_token is propagated."""

        # Arrange
        mock_getenv.side_effect = [
            "test_user",
            "test_password",
        ]

        mock_client = MagicMock()

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "jwt_token",
        }

        mock_client.post.return_value = mock_response
        mock_client.set_token.side_effect = RuntimeError("Token Error")

        auth_manager = AuthManager(mock_client)

        # Act / Assert
        with pytest.raises(RuntimeError, match="Token Error"):
            auth_manager.login()