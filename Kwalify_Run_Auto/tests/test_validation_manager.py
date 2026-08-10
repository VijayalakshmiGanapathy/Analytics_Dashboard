"""
Unit tests for validation_manager.py
"""




import pytest

import requests

from config.constants import VALIDATION_BASE_URL

from config.config import (
    VALIDATE_INITIAL_TIMEOUT, 
    VALIDATE_POLL_INTERVAL, 
    VALIDATE_POLL_MAX_WAIT,
    VALIDATION_ARTIFACT_STABILITY_WAIT,
    KWALIFY_RESULT_PATH,
    VALIDATION_ARTIFACT_SUFFIX,
    VALIDATION_ARTIFACT_MAX_WAIT,
)

from core.validation_manager import ValidationManager

from Metric_Logger.ssh_client import SSHClient
from Metric_Logger.config import TEST_SERVER

from unittest.mock import MagicMock, mock_open, patch, call


class TestValidationManagerConfiguration:
    """
    Unit tests for ValidationManager configuration and initialization.
    """

    # ==========================================================
    # VM_001 - __init__()
    # ==========================================================

    def test_init(self):
        """
        Test ID : VM_001

        Verify ValidationManager initializes the client
        and optional monitor correctly.
        """

        # Arrange
        client = MagicMock()
        monitor = MagicMock()

        # Act
        manager = ValidationManager(
            client=client,
            monitor=monitor,
        )

        # Assert
        assert manager.client is client
        assert manager.monitor is monitor


class TestValidationManagerBasicAPI:
    """
    Unit tests for ValidationManager basic API methods.
    """

    # ==========================================================
    # VM_002 - convert()
    # ==========================================================

    def test_convert_success(self):
        """
        Test ID : VM_002

        Verify convert() returns the JSON response.
        """

        # Arrange
        expected = {"status": "success"}

        response = MagicMock()
        response.json.return_value = expected

        client = MagicMock()
        client.post.return_value = response

        manager = ValidationManager(client)

        # Act
        result = manager.convert("B01_DM")

        # Assert
        assert result == expected

        client.post.assert_called_once_with(
            f"{VALIDATION_BASE_URL}/validation/convert/",
            params={
                "study_id": "B01_DM",
            },
            retries=1,
            timeout=None,
        )

    # ==========================================================
    # VM_003 - consolidate()
    # ==========================================================

    def test_consolidate_success(self):
        """
        Test ID : VM_003

        Verify consolidate() returns the JSON response.
        """

        # Arrange
        expected = {
            "status": "success",
        }

        response = MagicMock()
        response.json.return_value = expected

        client = MagicMock()
        client.post.return_value = response

        manager = ValidationManager(client)

        # Act
        result = manager.consolidate(
            "B01_DM",
            "RUN001",
        )

        # Assert
        assert result == expected

        client.post.assert_called_once_with(
            f"{VALIDATION_BASE_URL}/validation/consolidate/",
            params={
                "study_id": "B01_DM",
                "run_id": "RUN001",
            },
            retries=1,
            timeout=None,
        )

    # ==========================================================
    # VM_004 - consolidate()
    # ==========================================================

    def test_consolidate_parameters(self):
        """
        Test ID : VM_004

        Verify consolidate() sends the correct
        study ID and run ID to the API.
        """

        # Arrange
        response = MagicMock()
        response.json.return_value = {}

        client = MagicMock()
        client.post.return_value = response

        manager = ValidationManager(client)

        # Act
        manager.consolidate(
            "Study_001",
            "RUN123",
        )

        # Assert
        _, kwargs = client.post.call_args

        assert kwargs["params"]["study_id"] == "Study_001"
        assert kwargs["params"]["run_id"] == "RUN123"
        assert kwargs["retries"] == 1
        assert kwargs["timeout"] is None



# ==========================================================
# TestValidationManagerValidate
# ==========================================================

class TestValidationManagerValidate:
    """
    Unit tests for ValidationManager.validate().
    """

    # ==========================================================
    # VM_005 - validate()
    # ==========================================================

    def test_validate_success(self):
        """
        Test ID : VM_005

        Verify validate() returns the API response on success.
        """

        # Arrange
        expected = {"run_id": "RUN001"}

        response = MagicMock()
        response.json.return_value = expected

        client = MagicMock()
        client.post.return_value = response

        manager = ValidationManager(client)

        with patch.object(
            manager,
            "_list_run_ids",
            return_value=[],
        ):

            # Act
            result = manager.validate("B01_DM")

        # Assert
        assert result == expected

    # ==========================================================
    # VM_006 - validate()
    # ==========================================================

    def test_validate_api_parameters(self):
        """
        Test ID : VM_006

        Verify validate() calls the correct API endpoint
        with the expected parameters.
        """

        # Arrange
        response = MagicMock()
        response.json.return_value = {}

        client = MagicMock()
        client.post.return_value = response

        manager = ValidationManager(client)

        with patch.object(
            manager,
            "_list_run_ids",
            return_value=[],
        ):

            # Act
            manager.validate("Study001")

        # Assert
        client.post.assert_called_once_with(
            f"{VALIDATION_BASE_URL}/validation/validate/",
            params={
                "study_id": "Study001",
            },
            retries=1,
            timeout=VALIDATE_INITIAL_TIMEOUT,
        )

    # ==========================================================
    # VM_007 - validate()
    # ==========================================================

    @patch("core.validation_manager.warning")
    def test_validate_timeout_calls_polling(
        self,
        mock_warning,
    ):
        """
        Test ID : VM_007

        Verify validate() falls back to polling when
        the POST request times out.
        """

        # Arrange
        client = MagicMock()
        client.post.side_effect = requests.exceptions.Timeout()

        manager = ValidationManager(client)

        with (
            patch.object(
                manager,
                "_list_run_ids",
                return_value=["RUN001"],
            ),
            patch.object(
                manager,
                "_poll_for_new_run",
                return_value={"run_id": "RUN002"},
            ) as mock_poll,
        ):

            # Act
            result = manager.validate("B01_DM")

        # Assert
        assert result == {"run_id": "RUN002"}

        mock_poll.assert_called_once()

        mock_warning.assert_called_once()

    # ==========================================================
    # VM_008 - validate()
    # ==========================================================

    def test_validate_calls_list_run_ids(self):
        """
        Test ID : VM_008

        Verify validate() retrieves existing run IDs
        before starting validation.
        """

        # Arrange
        response = MagicMock()
        response.json.return_value = {}

        client = MagicMock()
        client.post.return_value = response

        manager = ValidationManager(client)

        with patch.object(
            manager,
            "_list_run_ids",
            return_value=[],
        ) as mock_runs:

            # Act
            manager.validate("B01_DM")

        # Assert
        mock_runs.assert_called_once_with("B01_DM")

    # ==========================================================
    # VM_009 - validate()
    # ==========================================================

    def test_validate_polling_arguments(self):
        """
        Test ID : VM_009

        Verify validate() passes the correct arguments
        to _poll_for_new_run() after a timeout.
        """

        # Arrange
        existing_runs = ["RUN001", "RUN002"]

        client = MagicMock()
        client.post.side_effect = requests.exceptions.Timeout()

        manager = ValidationManager(client)

        with (
            patch.object(
                manager,
                "_list_run_ids",
                return_value=existing_runs,
            ),
            patch.object(
                manager,
                "_poll_for_new_run",
                return_value={},
            ) as mock_poll,
            patch("core.validation_manager.warning"),
        ):

            # Act
            manager.validate("Study001")

        # Assert
        mock_poll.assert_called_once_with(
            "Study001",
            existing_runs,
        )


# ==========================================================
# TestValidationManagerListRunIds
# ==========================================================

class TestValidationManagerListRunIds:
    """
    Unit tests for ValidationManager._list_run_ids().
    """

    # ==========================================================
    # VM_010 - _list_run_ids()
    # ==========================================================

    def test_list_run_ids_success(self):
        """
        Test ID : VM_010

        Verify _list_run_ids() returns a dictionary
        keyed by run ID.
        """

        # Arrange
        api_response = [
            {
                "run_id": "RUN001",
                "status": "Completed",
            },
            {
                "run_id": "RUN002",
                "status": "Running",
            },
        ]

        response = MagicMock()
        response.json.return_value = api_response

        client = MagicMock()
        client.get.return_value = response

        manager = ValidationManager(client)

        # Act
        result = manager._list_run_ids("B01_DM")

        # Assert
        assert result == {
            "RUN001": api_response[0],
            "RUN002": api_response[1],
        }

    # ==========================================================
    # VM_011 - _list_run_ids()
    # ==========================================================

    def test_list_run_ids_empty_response(self):
        """
        Test ID : VM_011

        Verify _list_run_ids() returns an empty
        dictionary when no runs exist.
        """

        # Arrange
        response = MagicMock()
        response.json.return_value = []

        client = MagicMock()
        client.get.return_value = response

        manager = ValidationManager(client)

        # Act
        result = manager._list_run_ids("B01_DM")

        # Assert
        assert result == {}

    # ==========================================================
    # VM_012 - _list_run_ids()
    # ==========================================================

    def test_list_run_ids_api_parameters(self):
        """
        Test ID : VM_012

        Verify _list_run_ids() calls the correct
        API endpoint with the expected parameters.
        """

        # Arrange
        response = MagicMock()
        response.json.return_value = []

        client = MagicMock()
        client.get.return_value = response

        manager = ValidationManager(client)

        # Act
        manager._list_run_ids("Study001")

        # Assert
        client.get.assert_called_once_with(
            f"{VALIDATION_BASE_URL}/runs/",
            params={
                "study_id": "Study001",
            },
        )

    # ==========================================================
    # VM_013 - _list_run_ids()
    # ==========================================================

    def test_list_run_ids_single_run(self):
        """
        Test ID : VM_013

        Verify _list_run_ids() correctly handles
        a single validation run.
        """

        # Arrange
        api_response = [
            {
                "run_id": "RUN123",
                "status": "Completed",
            },
        ]

        response = MagicMock()
        response.json.return_value = api_response

        client = MagicMock()
        client.get.return_value = response

        manager = ValidationManager(client)

        # Act
        result = manager._list_run_ids("Study001")

        # Assert
        assert len(result) == 1
        assert "RUN123" in result
        assert result["RUN123"]["status"] == "Completed"


    

# ==========================================================
# TestValidationManagerPollForNewRun
# ==========================================================

class TestValidationManagerPollForNewRun:
    """
    Unit tests for ValidationManager._poll_for_new_run().
    """

    # ==========================================================
    # VM_014 - _poll_for_new_run()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.time.sleep")
    def test_poll_for_new_run_success(
        self,
        mock_sleep,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_014

        Verify _poll_for_new_run() detects a new validation run,
        waits for the validation artifact, and returns the run ID.
        """

        # Arrange
        client = MagicMock()
        manager = ValidationManager(client)

        existing_runs = {}

        new_runs = {
            "RUN001": {
                "run_id": "RUN001",
                "timestamp": 100,
            },
        }

        manager._list_run_ids = MagicMock(
            return_value=new_runs,
        )

        manager._wait_for_artifact = MagicMock()

        # Act
        result = manager._poll_for_new_run(
            "Study001",
            existing_runs,
        )

        # Assert
        assert result == {
            "run_id": "RUN001",
        }

        manager._wait_for_artifact.assert_called_once_with(
            "Study001",
            "RUN001",
        )

        mock_sleep.assert_called_once_with(
            VALIDATE_POLL_INTERVAL,
        )

        mock_success.assert_called_once()

    # ==========================================================
    # VM_015 - _poll_for_new_run()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.time.sleep")
    def test_poll_for_new_run_selects_latest_run(
        self,
        mock_sleep,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_015

        Verify _poll_for_new_run() selects the newest run when
        multiple new validation runs are detected.
        """

        # Arrange
        client = MagicMock()
        manager = ValidationManager(client)

        existing_runs = {}

        new_runs = {
            "RUN001": {
                "run_id": "RUN001",
                "timestamp": 100,
            },
            "RUN002": {
                "run_id": "RUN002",
                "timestamp": 200,
            },
            "RUN003": {
                "run_id": "RUN003",
                "timestamp": 150,
            },
        }

        manager._list_run_ids = MagicMock(
            return_value=new_runs,
        )

        manager._wait_for_artifact = MagicMock()

        # Act
        result = manager._poll_for_new_run(
            "Study001",
            existing_runs,
        )

        # Assert
        assert result == {
            "run_id": "RUN002",
        }

        manager._wait_for_artifact.assert_called_once_with(
            "Study001",
            "RUN002",
        )

        mock_sleep.assert_called_once_with(
            VALIDATE_POLL_INTERVAL,
        )

        mock_success.assert_called_once()



    # ==========================================================
    # VM_016 - _poll_for_new_run()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.time.sleep")
    def test_poll_for_new_run_after_multiple_polls(
        self,
        mock_sleep,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_016

        Verify _poll_for_new_run() continues polling until a
        new validation run appears.
        """

        # Arrange
        client = MagicMock()
        manager = ValidationManager(client)

        existing_runs = {}

        manager._list_run_ids = MagicMock(
            side_effect=[
                {},  # First poll - no run
                {},  # Second poll - no run
                {
                    "RUN001": {
                        "run_id": "RUN001",
                        "timestamp": 100,
                    },
                },  # Third poll - run appears
            ],
        )

        manager._wait_for_artifact = MagicMock()

        # Act
        result = manager._poll_for_new_run(
            "Study001",
            existing_runs,
        )

        # Assert
        assert result == {
            "run_id": "RUN001",
        }

        assert manager._list_run_ids.call_count == 3

        manager._wait_for_artifact.assert_called_once_with(
            "Study001",
            "RUN001",
        )

        assert mock_sleep.call_count == 3

        mock_success.assert_called_once()


    # ==========================================================
    # VM_017 - _poll_for_new_run()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.time.sleep")
    def test_poll_for_new_run_selects_latest_after_multiple_polls(
        self,
        mock_sleep,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_017

        Verify _poll_for_new_run() selects the latest validation
        run when multiple new runs appear after several polling
        iterations.
        """

        # Arrange
        client = MagicMock()
        manager = ValidationManager(client)

        existing_runs = {}

        manager._list_run_ids = MagicMock(
            side_effect=[
                {},
                {},
                {
                    "RUN001": {
                        "run_id": "RUN001",
                        "timestamp": 100,
                    },
                    "RUN002": {
                        "run_id": "RUN002",
                        "timestamp": 300,
                    },
                    "RUN003": {
                        "run_id": "RUN003",
                        "timestamp": 200,
                    },
                },
            ],
        )

        manager._wait_for_artifact = MagicMock()

        # Act
        result = manager._poll_for_new_run(
            "Study001",
            existing_runs,
        )

        # Assert
        assert result == {
            "run_id": "RUN002",
        }

        assert manager._list_run_ids.call_count == 3

        manager._wait_for_artifact.assert_called_once_with(
            "Study001",
            "RUN002",
        )

        assert mock_sleep.call_count == 3

        mock_success.assert_called_once()



    # ==========================================================
    # VM_018 - _poll_for_new_run()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.time.sleep")
    def test_poll_for_new_run_logs_messages(
        self,
        mock_sleep,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_018

        Verify _poll_for_new_run() logs progress while polling
        and logs success when a new validation run is detected.
        """

        # Arrange
        client = MagicMock()
        manager = ValidationManager(client)

        manager._list_run_ids = MagicMock(
            side_effect=[
                {},
                {
                    "RUN001": {
                        "run_id": "RUN001",
                        "timestamp": 100,
                    },
                },
            ],
        )

        manager._wait_for_artifact = MagicMock()

        # Act
        result = manager._poll_for_new_run(
            "Study001",
            {},
        )

        # Assert
        assert result == {"run_id": "RUN001"}

        assert mock_info.call_count == 2
        mock_success.assert_called_once()

        assert "Still waiting" in mock_info.call_args_list[0].args[0]
        assert "confirmed complete" in mock_success.call_args.args[0]


    # ==========================================================
    # VM_019 - _poll_for_new_run()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    def test_poll_for_new_run_timeout(
        self,
        mock_sleep,
    ):
        """
        Test ID : VM_019

        Verify _poll_for_new_run() raises TimeoutError when
        no validation run appears before the polling timeout.
        """

        # Arrange
        client = MagicMock()
        manager = ValidationManager(client)

        manager._list_run_ids = MagicMock(return_value={})

        # Act / Assert
        with pytest.raises(
            TimeoutError,
            match="did not complete within",
        ):
            manager._poll_for_new_run(
                "Study001",
                {},
            )


    # ==========================================================
    # VM_020 - _poll_for_new_run()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    def test_poll_for_new_run_polling_iterations(
        self,
        mock_sleep,
    ):
        """
        Test ID : VM_020

        Verify _poll_for_new_run() performs the expected number
        of polling iterations before timing out.
        """

        # Arrange
        client = MagicMock()
        manager = ValidationManager(client)

        manager._list_run_ids = MagicMock(return_value={})

        expected_iterations = (
            VALIDATE_POLL_MAX_WAIT // VALIDATE_POLL_INTERVAL
        )

        # Act / Assert
        with pytest.raises(TimeoutError):
            manager._poll_for_new_run(
                "Study001",
                {},
            )

        assert manager._list_run_ids.call_count == expected_iterations
        assert mock_sleep.call_count == expected_iterations


class TestValidationManagerWaitForArtifact:
    """Unit tests for ValidationManager._wait_for_artifact()."""


    # ==========================================================
    # VM_021 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_already_stable(
        self,
        mock_ssh_client,
        mock_sleep,
    ):
        """
        Test ID : VM_021

        Verify _wait_for_artifact() returns immediately when the
        validation artifact size is stable across two polls.
        """

        # Arrange
        ssh = MagicMock()
        ssh.run.side_effect = [
            "1024",
            "1024",
        ]
        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        # Act
        manager._wait_for_artifact(
            "Study001",
            "RUN001",
        )

        # Assert
        assert ssh.run.call_count == 2
        ssh.close.assert_called_once()
        mock_sleep.assert_called_once_with(
            VALIDATION_ARTIFACT_STABILITY_WAIT
        )


    # ==========================================================
    # VM_022 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_missing_then_stable(
        self,
        mock_ssh_client,
        mock_sleep,
    ):
        """
        Test ID : VM_022

        Verify _wait_for_artifact() continues polling when the
        artifact is initially missing and returns after the file
        appears and its size becomes stable.
        """

        # Arrange
        ssh = MagicMock()
        ssh.run.side_effect = [
            "MISSING",
            "2048",
            "2048",
        ]
        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        # Act
        manager._wait_for_artifact(
            "Study001",
            "RUN001",
        )

        # Assert
        assert ssh.run.call_count == 3
        assert mock_sleep.call_count == 2
        ssh.close.assert_called_once()


    # ==========================================================
    # VM_023 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_size_changes_then_stable(
        self,
        mock_ssh_client,
        mock_sleep,
    ):
        """
        Test ID : VM_023

        Verify _wait_for_artifact() waits until the artifact size
        stops changing before returning.
        """

        # Arrange
        ssh = MagicMock()
        ssh.run.side_effect = [
            "1024",
            "2048",
            "4096",
            "4096",
        ]
        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        # Act
        manager._wait_for_artifact(
            "Study001",
            "RUN001",
        )

        # Assert
        assert ssh.run.call_count == 4
        assert mock_sleep.call_count == 3
        ssh.close.assert_called_once()



    # ==========================================================
    # VM_024 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_executes_expected_ssh_command(
        self,
        mock_ssh_client,
        mock_sleep,
    ):
        """
        Test ID : VM_024

        Verify _wait_for_artifact() executes the expected SSH
        command to check the validation artifact size.
        """

        # Arrange
        ssh = MagicMock()
        ssh.run.side_effect = [
            "1024",
            "1024",
        ]
        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        expected_path = (
            f"{KWALIFY_RESULT_PATH}/Study001/"
            f"RUN001{VALIDATION_ARTIFACT_SUFFIX}"
        )

        expected_command = (
            f"stat -c %s '{expected_path}' "
            "2>/dev/null || echo MISSING"
        )

        # Act
        manager._wait_for_artifact(
            "Study001",
            "RUN001",
        )

        # Assert
        ssh.run.assert_any_call(expected_command)


    # ==========================================================
    # VM_025 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.info")
    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_logs_progress(
        self,
        mock_ssh_client,
        mock_sleep,
        mock_info,
    ):
        """
        Test ID : VM_025

        Verify _wait_for_artifact() logs progress while waiting
        for the validation artifact to stabilize.
        """

        # Arrange
        ssh = MagicMock()
        ssh.run.side_effect = [
            "MISSING",
            "1024",
            "1024",
        ]
        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        # Act
        manager._wait_for_artifact(
            "Study001",
            "RUN001",
        )

        # Assert
        assert mock_info.call_count == 2

        assert "Artifact not yet present" in (
            mock_info.call_args_list[0].args[0]
        )

        assert "Artifact size" in (
            mock_info.call_args_list[1].args[0]
        )


    # ==========================================================
    # VM_026 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_closes_ssh_connection_on_success(
        self,
        mock_ssh_client,
        mock_sleep,
    ):
        """
        Test ID : VM_026

        Verify _wait_for_artifact() always closes the SSH
        connection after successful completion.
        """

        # Arrange
        ssh = MagicMock()
        ssh.run.side_effect = [
            "4096",
            "4096",
        ]
        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        # Act
        manager._wait_for_artifact(
            "Study001",
            "RUN001",
        )

        # Assert
        ssh.close.assert_called_once()



    # ==========================================================
    # VM_027 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_closes_ssh_connection_on_timeout(
        self,
        mock_ssh_client,
        mock_sleep,
    ):
        """
        Test ID : VM_027

        Verify _wait_for_artifact() closes the SSH connection
        even when a timeout occurs.
        """

        # Arrange
        ssh = MagicMock()
        ssh.run.return_value = "MISSING"
        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        # Act / Assert
        with pytest.raises(TimeoutError):
            manager._wait_for_artifact(
                "Study001",
                "RUN001",
            )

        ssh.close.assert_called_once()



    # ==========================================================
    # VM_028 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_timeout_when_artifact_never_appears(
        self,
        mock_ssh_client,
        mock_sleep,
    ):
        """
        Test ID : VM_028

        Verify _wait_for_artifact() raises TimeoutError when
        the validation artifact never appears.
        """

        # Arrange
        ssh = MagicMock()
        ssh.run.return_value = "MISSING"
        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        # Act / Assert
        with pytest.raises(
            TimeoutError,
            match="did not appear/stabilize",
        ):
            manager._wait_for_artifact(
                "Study001",
                "RUN001",
            )



    # ==========================================================
    # VM_029 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_timeout_when_size_keeps_changing(
        self,
        mock_ssh_client,
        mock_sleep,
    ):
        """
        Test ID : VM_029

        Verify _wait_for_artifact() raises TimeoutError when
        the artifact size continuously changes and never
        becomes stable.
        """

        # Arrange
        ssh = MagicMock()

        iterations = (
            VALIDATION_ARTIFACT_MAX_WAIT //
            VALIDATION_ARTIFACT_STABILITY_WAIT
        )

        ssh.run.side_effect = [
            str(100 + i)
            for i in range(iterations)
    ]   

        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        # Act / Assert
        with pytest.raises(TimeoutError):
            manager._wait_for_artifact(
                "Study001",
                "RUN001",
            )   



    # ==========================================================
    # VM_030 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_timeout_when_artifact_is_unstable(
        self,
        mock_ssh_client,
        mock_sleep,
    ):
        """
        Test ID : VM_030

        Verify _wait_for_artifact() continues polling when the
        artifact repeatedly appears and disappears until the
        polling timeout is reached.
        """

        # Arrange
        ssh = MagicMock()

        iterations = (
            VALIDATION_ARTIFACT_MAX_WAIT //
            VALIDATION_ARTIFACT_STABILITY_WAIT
        )

        ssh.run.side_effect = [
            "MISSING" if i % 2 == 0 else "1024"
            for i in range(iterations)
        ]

        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        # Act / Assert
        with pytest.raises(TimeoutError):
            manager._wait_for_artifact(
                "Study001",
                "RUN001",
            )

        ssh.close.assert_called_once()



    # ==========================================================
    # VM_031 - _wait_for_artifact()
    # ==========================================================

    @patch("core.validation_manager.time.sleep")
    @patch("core.validation_manager.SSHClient")
    def test_wait_for_artifact_polling_iterations_before_timeout(
        self,
        mock_ssh_client,
        mock_sleep,
    ):
        """
        Test ID : VM_031

        Verify _wait_for_artifact() performs the expected
        number of polling iterations before raising
        TimeoutError.
        """

        # Arrange
        ssh = MagicMock()
        ssh.run.return_value = "MISSING"
        mock_ssh_client.return_value = ssh

        client = MagicMock()
        manager = ValidationManager(client)

        expected_iterations = (
            VALIDATION_ARTIFACT_MAX_WAIT
            // VALIDATION_ARTIFACT_STABILITY_WAIT
        )

        # Act / Assert
        with pytest.raises(TimeoutError):
            manager._wait_for_artifact(
                "Study001",
                "RUN001",
            )

        assert ssh.run.call_count == expected_iterations
        assert mock_sleep.call_count == expected_iterations
        ssh.close.assert_called_once()


    # ==========================================================
    # VM_032 - consolidate()
    # ==========================================================

    def test_consolidate_returns_response_json(self):
        """
        Test ID : VM_032

        Verify consolidate() returns the JSON response
        received from the validation API.
        """

        # Arrange
        expected_response = {
            "status": "success",
            "run_id": "RUN001",
        }

        response = MagicMock()
        response.json.return_value = expected_response

        client = MagicMock()
        client.post.return_value = response

        manager = ValidationManager(client)

        # Act
        result = manager.consolidate(
            "Study001",
            "RUN001",
        )

        # Assert
        assert result == expected_response
        client.post.assert_called_once()
        response.json.assert_called_once_with()



    # ==========================================================
    # VM_033 - consolidate()
    # ==========================================================

    def test_consolidate_calls_api_with_expected_parameters(
        self,
    ):
        """
        Test ID : VM_033

        Verify consolidate() calls the validation API with the
        expected endpoint, query parameters, retry count, and
        timeout configuration.
        """

        # Arrange
        client = MagicMock()

        response = MagicMock()
        response.json.return_value = {}

        client.post.return_value = response

        manager = ValidationManager(client)

        # Act
        manager.consolidate(
            "Study001",
            "RUN001",
        )

        # Assert
        client.post.assert_called_once_with(
            f"{VALIDATION_BASE_URL}/validation/consolidate/",
            params={
                "study_id": "Study001",
                "run_id": "RUN001",
            },
            retries=1,
            timeout=None,
        )


    # ==========================================================
    # VM_034 - consolidate()
    # ==========================================================

    def test_consolidate_propagates_client_post_exception(
        self,
    ):
        """
        Test ID : VM_034

        Verify consolidate() propagates exceptions raised by
        the API client during the consolidate request.
        """

        # Arrange
        client = MagicMock()

        client.post.side_effect = RuntimeError(
            "API request failed"
        )

        manager = ValidationManager(client)

        # Act / Assert
        with pytest.raises(
            RuntimeError,
            match="API request failed",
        ):
            manager.consolidate(
                "Study001",
                "RUN001",
            )

        client.post.assert_called_once_with(
            f"{VALIDATION_BASE_URL}/validation/consolidate/",
            params={
                "study_id": "Study001",
                "run_id": "RUN001",
            },
            retries=1,
            timeout=None,
        )

# ==========================================================
# Run Validation Tests
# ==========================================================

class TestRunValidation:
    """
    Unit tests for the ValidationManager.run_validation() method.
    """

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_completes_successfully_and_returns_run_id(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_035

        Verify run_validation() executes the complete validation
        workflow successfully and returns the run ID.
        """

        # Arrange
        timer_instance = MagicMock()
        timer_instance.stop.side_effect = [
            1.2,
            2.4,
            0.8,
            4.4,
        ]
        mock_timer.return_value = timer_instance

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={"run_id": "RUN001"}
        )

        manager.consolidate = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        # Act
        result = manager.run_validation("Study001")

        # Assert
        assert result == "RUN001"

        manager.convert.assert_called_once_with("Study001")
        manager.validate.assert_called_once_with("Study001")
        manager.consolidate.assert_called_once_with(
            "Study001",
            "RUN001",
        )



    # ==========================================================
    # VM_036 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_executes_workflow_in_correct_order(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_036

        Verify run_validation() executes the workflow in the
        correct order:
        Convert -> Validate -> Consolidate.
        """

        # Arrange
        timer_instance = MagicMock()
        timer_instance.stop.side_effect = [
            1.0,
            2.0,
            1.0,
            4.0,
        ]
        mock_timer.return_value = timer_instance

        execution_order = []

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        def convert_side_effect(study_name):
            execution_order.append("convert")
            return {"status": "SUCCESS"}

        def validate_side_effect(study_name):
            execution_order.append("validate")
            return {"run_id": "RUN001"}

        def consolidate_side_effect(study_name, run_id):
            execution_order.append("consolidate")
            return {"status": "SUCCESS"}

        manager.convert = MagicMock(
            side_effect=convert_side_effect
        )

        manager.validate = MagicMock(
            side_effect=validate_side_effect
        )

        manager.consolidate = MagicMock(
            side_effect=consolidate_side_effect
        )

        # Act
        manager.run_validation("Study001")

        # Assert
        assert execution_order == [
            "convert",
            "validate",
            "consolidate",
        ]


    # ==========================================================
    # VM_037 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_passes_validation_run_id_to_consolidate(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_037

        Verify run_validation() passes the run_id returned by
        validate() to consolidate().
        """

        # Arrange
        timer_instance = MagicMock()
        timer_instance.stop.side_effect = [
            1.0,  # Convert
            2.0,  # Validate
            1.0,  # Consolidate
            4.0,  # Total
        ]
        mock_timer.return_value = timer_instance

        expected_run_id = "RUN12345"

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={"run_id": expected_run_id}
        )

        manager.consolidate = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        # Act
        result = manager.run_validation("Study001")

        # Assert
        assert result == expected_run_id

        manager.consolidate.assert_called_once_with(
            "Study001",
            expected_run_id,
        )



    # ==========================================================
    # VM_038 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_calls_monitor_methods(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_038

        Verify run_validation() invokes the monitor methods
        during the validation workflow.
        """

        # Arrange
        timer_instance = MagicMock()
        timer_instance.stop.side_effect = [
            1.0,
            2.0,
            1.0,
            4.0,
        ]
        mock_timer.return_value = timer_instance

        client = MagicMock()

        manager = ValidationManager(client)

        manager.monitor = MagicMock()

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={"run_id": "RUN001"}
        )

        manager.consolidate = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        # Act
        manager.run_validation("Study001")

        # Assert
        manager.monitor.capture.assert_any_call(
            batch="Study001",
            step="Before Convert",
        )

        manager.monitor.capture.assert_any_call(
            batch="Study001",
            step="Before Consolidation",
        )

        manager.monitor.start_interval_monitor.assert_called_once_with(
            batch="Study001",
            step="During Validation",
        )

        manager.monitor.stop_interval_monitor.assert_called_once()

        assert manager.monitor.batch_info.call_count == 4

        assert manager.monitor.record_step_timeline.call_count == 3



    # ==========================================================
    # VM_039 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_executes_when_monitor_is_none(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_039

        Verify run_validation() completes successfully when
        no monitor is configured.
        """

        # Arrange
        timer_instance = MagicMock()
        timer_instance.stop.side_effect = [
            1.0,
            2.0,
            1.0,
            4.0,
        ]
        mock_timer.return_value = timer_instance

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={"run_id": "RUN001"}
        )

        manager.consolidate = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        # Act
        result = manager.run_validation("Study001")

        # Assert
        assert result == "RUN001"

        manager.convert.assert_called_once_with("Study001")

        manager.validate.assert_called_once_with("Study001")

        manager.consolidate.assert_called_once_with(
            "Study001",
            "RUN001",
        )


    # ==========================================================
    # VM_040 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_logs_info_messages(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_040

        Verify run_validation() logs the expected
        informational messages during the workflow.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.side_effect = [
            1.0,
            2.0,
            1.0,
            4.0,
        ]
        mock_timer.return_value = timer

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={"run_id": "RUN001"}
        )

        manager.consolidate = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        # Act
        manager.run_validation("Study001")

        # Assert
        mock_info.assert_any_call("Converting study...")

        mock_info.assert_any_call("Running validation...")

        mock_info.assert_any_call("Consolidating results...")

        mock_info.assert_any_call("Run ID : RUN001")

        assert mock_info.call_count == 4



    # ==========================================================
    # VM_041 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_logs_success_messages(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_041

        Verify run_validation() logs the expected
        success messages for each completed step.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.side_effect = [
            1.25,
            2.50,
            0.75,
            4.50,
        ]
        mock_timer.return_value = timer

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={"run_id": "RUN001"}
        )

        manager.consolidate = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        # Act
        manager.run_validation("Study001")

        # Assert
        mock_success.assert_any_call(
            "Conversion completed (1.25s)"
        )

        mock_success.assert_any_call(
            "Validation completed (2.50s)"
        )

        mock_success.assert_any_call(
            "Consolidation completed (0.75s)"
        )

        mock_success.assert_any_call(
            "Validation workflow completed (4.50s)"
        )

        assert mock_success.call_count == 4


    # ==========================================================
    # VM_042 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_stops_when_convert_raises_exception(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_042

        Verify run_validation() propagates the exception when
        convert() fails and does not execute the remaining
        workflow steps.
        """

        # Arrange
        timer = MagicMock()
        mock_timer.return_value = timer

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            side_effect=RuntimeError(
                "Conversion failed"
            )
        )

        manager.validate = MagicMock()

        manager.consolidate = MagicMock()

        # Act / Assert
        with pytest.raises(
            RuntimeError,
            match="Conversion failed",
        ):
            manager.run_validation("Study001")

        manager.convert.assert_called_once_with(
            "Study001"
        )

        manager.validate.assert_not_called()

        manager.consolidate.assert_not_called()



    # ==========================================================
    # VM_043 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_stops_when_validate_raises_exception(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_043

        Verify run_validation() propagates the exception when
        validate() fails and does not execute the
        consolidation step.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.side_effect = [
            1.0,  # Convert
        ]
        mock_timer.return_value = timer

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            side_effect=RuntimeError(
                "Validation failed"
            )
        )

        manager.consolidate = MagicMock()

        # Act / Assert
        with pytest.raises(
            RuntimeError,
            match="Validation failed",
        ):
                manager.run_validation("Study001")

        manager.convert.assert_called_once_with(
            "Study001"
        )

        manager.validate.assert_called_once_with(
            "Study001"
        )

        manager.consolidate.assert_not_called()



    # ==========================================================
    # VM_044 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_stops_when_consolidate_raises_exception(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_044

        Verify run_validation() propagates the exception when
        consolidate() fails after successful conversion and
        validation.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.side_effect = [
            1.0,  # Convert
            2.0,  # Validate
        ]
        mock_timer.return_value = timer

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={"run_id": "RUN001"}
        )

        manager.consolidate = MagicMock(
            side_effect=RuntimeError(
                "Consolidation failed"
            )
        )

        # Act / Assert
        with pytest.raises(
            RuntimeError,
            match="Consolidation failed",
        ):
            manager.run_validation("Study001")

        manager.convert.assert_called_once_with(
            "Study001"
        )

        manager.validate.assert_called_once_with(
            "Study001"
        )

        manager.consolidate.assert_called_once_with(
            "Study001",
            "RUN001",
        )



    # ==========================================================
    # VM_046 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_raises_key_error_when_run_id_is_missing(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_046

        Verify that run_validation() raises a KeyError when the
        validation response does not contain the required run_id.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.side_effect = [
            1.0,    # Convert
            2.0,    # Validate
        ]
        mock_timer.return_value = timer

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={
                "status": "SUCCESS",
            }
        )

        manager.consolidate = MagicMock()

        # Act / Assert
        with pytest.raises(KeyError, match="run_id"):
            manager.run_validation("Study001")

        manager.convert.assert_called_once_with(
            "Study001"
        )

        manager.validate.assert_called_once_with(
            "Study001"
        )

        manager.consolidate.assert_not_called()



    # ==========================================================
    # VM_047 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_returns_run_id_when_consolidation_response_is_empty(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_047

        Verify that run_validation() returns the validation run_id
        even when consolidate() returns an empty response.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.side_effect = [
            1.0,    # Convert
            2.0,    # Validate
            1.5,    # Consolidate
            4.5,    # Total
        ]
        mock_timer.return_value = timer

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={
                "run_id": "RUN001",
            }
        )

        manager.consolidate = MagicMock(
            return_value={}
        )

        # Act
        result = manager.run_validation("Study001")

        # Assert
        assert result == "RUN001"

        manager.convert.assert_called_once_with(
            "Study001"
        )

        manager.validate.assert_called_once_with(
            "Study001"
        )

        manager.consolidate.assert_called_once_with(
            "Study001",
            "RUN001",
        )





    # ==========================================================
    # VM_045 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_uses_step_timer_for_each_workflow_stage(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_045

        Verify that run_validation() creates and uses StepTimer
        instances for the total workflow and each individual step.
        """

        # Arrange
        total_timer = MagicMock()
        convert_timer = MagicMock()
        validate_timer = MagicMock()
        consolidate_timer = MagicMock()

        total_timer.stop.return_value = 4.5
        convert_timer.stop.return_value = 1.0
        validate_timer.stop.return_value = 2.0
        consolidate_timer.stop.return_value = 1.5

        mock_timer.side_effect = [
            total_timer,
            convert_timer,
            validate_timer,
            consolidate_timer,
        ]

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={"run_id": "RUN001"}
        )

        manager.consolidate = MagicMock(
            return_value={}
        )

        # Act
        result = manager.run_validation("Study001")

        # Assert
        assert result == "RUN001"

        assert mock_timer.call_count == 4

        total_timer.start.assert_called_once()
        convert_timer.start.assert_called_once()
        validate_timer.start.assert_called_once()
        consolidate_timer.start.assert_called_once()

        total_timer.stop.assert_called_once()
        convert_timer.stop.assert_called_once()
        validate_timer.stop.assert_called_once()
        consolidate_timer.stop.assert_called_once()


    # ==========================================================
    # VM_048 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_accepts_empty_study_name(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_048

        Verify that run_validation() passes an empty study name
        to all workflow steps without modification.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.side_effect = [
            1.0,    # Convert
            2.0,    # Validate
            1.5,    # Consolidate
            4.5,    # Total
        ]
        mock_timer.return_value = timer

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={"run_id": "RUN001"}
        )

        manager.consolidate = MagicMock(
            return_value={}
        )

        # Act
        result = manager.run_validation("")

        # Assert
        assert result == "RUN001"

        manager.convert.assert_called_once_with("")

        manager.validate.assert_called_once_with("")

        manager.consolidate.assert_called_once_with(
            "",
            "RUN001",
        )



    # ==========================================================
    # VM_049 - run_validation()
    # ==========================================================

    @patch("core.validation_manager.success")
    @patch("core.validation_manager.info")
    @patch("core.validation_manager.StepTimer")
    def test_run_validation_accepts_special_characters_in_study_name(
        self,
        mock_timer,
        mock_info,
        mock_success,
    ):
        """
        Test ID : VM_049

        Verify that run_validation() passes a study name
        containing special characters unchanged to all
        workflow steps.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.side_effect = [
            1.0,    # Convert
            2.0,    # Validate
            1.5,    # Consolidate
            4.5,    # Total
        ]
        mock_timer.return_value = timer

        client = MagicMock()

        manager = ValidationManager(client)
        manager.monitor = None

        study_name = "Study_001-ABC@Test#2026"

        manager.convert = MagicMock(
            return_value={"status": "SUCCESS"}
        )

        manager.validate = MagicMock(
            return_value={"run_id": "RUN001"}
        )

        manager.consolidate = MagicMock(
            return_value={}
        )

        # Act
        result = manager.run_validation(study_name)

        # Assert
        assert result == "RUN001"

        manager.convert.assert_called_once_with(
            study_name
        )

        manager.validate.assert_called_once_with(
            study_name
        )

        manager.consolidate.assert_called_once_with(
            study_name,
            "RUN001",
        )