"""
Unit tests for main.py
"""

from unittest.mock import MagicMock, patch

import pytest

from main import main



class TestInitialization:
    """
    Test cases covering the initialization and successful execution
    of the Kwalify Validation Automation workflow.
    """

    # ==========================================================
    # KW_001 - Successful execution (Study already exists)
    # ==========================================================

    @patch("main.PerformanceMonitor")
    @patch("main.ReportDownloader")
    @patch("main.ValidationManager")
    @patch("main.UploadManager")
    @patch("main.StudyManager")
    @patch("main.AuthManager")
    @patch("main.APIClient")
    @patch("main.StepTimer")
    @patch("main.end_run")
    @patch("main.start_run")
    def test_kw_001_successful_execution_study_exists(
        self,
        mock_start_run,
        mock_end_run,
        mock_timer,
        mock_api_client,
        mock_auth_manager,
        mock_study_manager,
        mock_upload_manager,
        mock_validation_manager,
        mock_report_downloader,
        mock_monitor,
    ):
        """
        KW_001

        Verify the automation completes successfully when
        the study already exists.
        """

        # --------------------------------------------------
        # Arrange
        # --------------------------------------------------

        mock_start_run.return_value = "RUN001"

        timer = MagicMock()
        timer.stop.return_value = 5.0
        mock_timer.return_value = timer

        monitor = MagicMock()
        mock_monitor.return_value = monitor

        batch = MagicMock()
        batch.name = "B01_DM"

        study_manager = mock_study_manager.return_value
        study_manager.get_batches.return_value = [batch]
        study_manager.study_exists.return_value = True

        validation_manager = mock_validation_manager.return_value
        validation_manager.run_validation.return_value = "RUN123"

        report = mock_report_downloader.return_value

        # --------------------------------------------------
        # Act
        # --------------------------------------------------

        main()

        # --------------------------------------------------
        # Assert
        # --------------------------------------------------

        mock_auth_manager.return_value.login.assert_called_once()

        study_manager.get_batches.assert_called_once()

        study_manager.study_exists.assert_called_once_with("B01_DM")

        mock_upload_manager.return_value.upload_batch.assert_called_once_with(
            "B01_DM",
            batch,
        )

        validation_manager.run_validation.assert_called_once_with(
            "B01_DM",
        )

        report.login.assert_called_once_with(
            batch_name="B01_DM",
            run_id="RUN123",
        )

        mock_end_run.assert_called_once()

        monitor.stop.assert_called_once()


class TestStudyWorkflow:

    """
    Test cases covering study management workflows,
    including study existence checks and study creation.
    """
    # ==========================================================
    # KW_002 - Create study when study does not exist
    # ==========================================================
    @patch("main.PerformanceMonitor")
    @patch("main.ReportDownloader")
    @patch("main.ValidationManager")
    @patch("main.UploadManager")
    @patch("main.StudyManager")
    @patch("main.AuthManager")
    @patch("main.APIClient")
    @patch("main.StepTimer")
    @patch("main.end_run")
    @patch("main.start_run")
    def test_kw_002_create_study_when_not_exists(
        self,
        mock_start_run,
        mock_end_run,
        mock_timer,
        mock_api_client,
        mock_auth_manager,
        mock_study_manager,
        mock_upload_manager,
        mock_validation_manager,
        mock_report_downloader,
        mock_monitor,
    ):
        """
        Verify that a new study is created when it does not already exist.
        """

        # --------------------------------------------------
        # Arrange
        # --------------------------------------------------

        mock_start_run.return_value = "RUN001"

        timer = MagicMock()
        timer.stop.return_value = 5.0
        mock_timer.return_value = timer

        monitor = MagicMock()
        mock_monitor.return_value = monitor

        batch = MagicMock()
        batch.name = "B01_DM"

        domains = ["DM", "AE", "LB"]

        study_manager = mock_study_manager.return_value
        study_manager.get_batches.return_value = [batch]
        study_manager.study_exists.return_value = False
        study_manager.get_batch_domains.return_value = domains

        validation_manager = mock_validation_manager.return_value
        validation_manager.run_validation.return_value = "RUN123"

        # --------------------------------------------------
        # Act
        # --------------------------------------------------

        main()

        # --------------------------------------------------
        # Assert
        # --------------------------------------------------

        study_manager.study_exists.assert_called_once_with(
            "B01_DM",
        )

        study_manager.create_study.assert_called_once_with(
            "B01_DM",
        )

        study_manager.get_batch_domains.assert_called_once_with(
            batch,
        )

        study_manager.save_domains.assert_called_once_with(
            "B01_DM",
            domains,
        )


    

class TestValidationWorkflow:
    """
    Test cases covering the Kwalify validation workflow,
    including validation failures and boundary conditions.
    """

    # ==========================================================
    # KW_003 - Validation failure
    # ==========================================================
    @patch("main.PerformanceMonitor")
    @patch("main.ReportDownloader")
    @patch("main.ValidationManager")
    @patch("main.UploadManager")
    @patch("main.StudyManager")
    @patch("main.AuthManager")
    @patch("main.APIClient")
    @patch("main.StepTimer")
    @patch("main.error")
    @patch("main.start_run")
    def test_kw_003_validation_failure(
        self,
        mock_start_run,
        mock_error,
        mock_timer,
        mock_api_client,
        mock_auth_manager,
        mock_study_manager,
        mock_upload_manager,
        mock_validation_manager,
        mock_report_downloader,
        mock_monitor,
    ):
        """
        Test ID:
            KW_003

        Description:
            Verify that the application raises an exception when the
            validation process fails for a study.

        Expected Result:
            - An exception is raised.
            - The validation failure is logged.
            - The performance monitor is stopped.
        """

        # --------------------------------------------------
        # Arrange
        # --------------------------------------------------

        mock_start_run.return_value = "RUN001"

        timer = MagicMock()
        timer.stop.return_value = 5.0
        mock_timer.return_value = timer

        monitor = MagicMock()
        mock_monitor.return_value = monitor

        batch = MagicMock()
        batch.name = "B01_DM"

        study_manager = mock_study_manager.return_value
        study_manager.get_batches.return_value = [batch]
        study_manager.study_exists.return_value = True

        validation_manager = mock_validation_manager.return_value
        validation_manager.run_validation.side_effect = Exception(
            "Validation failed"
        )

        # --------------------------------------------------
        # Act / Assert
        # --------------------------------------------------

        with pytest.raises(
            Exception,
            match="Validation failed",
        ):
            main()

        # --------------------------------------------------
        # Assert
        # --------------------------------------------------

        validation_manager.run_validation.assert_called_once_with(
            "B01_DM",
        )

        mock_error.assert_called_once_with(
            "Kwalify validation failed for study "
            "B01_DM: Validation failed"
        )

        monitor.stop.assert_called_once()



class TestFailureHandling:
    """
    Test Suite:
        Failure Handling

    Description:
        Contains test cases that verify the application's behaviour
        when failures occur during the Kwalify Validation Automation
        workflow.
    """

    # ==========================================================
    # KW_004 - Authentication failure
    # ==========================================================
    @patch("main.PerformanceMonitor")
    @patch("main.ReportDownloader")
    @patch("main.ValidationManager")
    @patch("main.UploadManager")
    @patch("main.StudyManager")
    @patch("main.AuthManager")
    @patch("main.APIClient")
    @patch("main.StepTimer")
    @patch("main.start_run")
    def test_kw_004_authentication_failure(
        self,
        mock_start_run,
        mock_timer,
        mock_api_client,
        mock_auth_manager,
        mock_study_manager,
        mock_upload_manager,
        mock_validation_manager,
        mock_report_downloader,
        mock_monitor,
    ):
        """
        Test ID:
            KW_004

        Description:
            Verify that the application stops execution when
            authentication fails before any study processing begins.

        Expected Result:
            - An exception is raised.
            - Study processing is not started.
            - The performance monitor is stopped.
        """

        # --------------------------------------------------
        # Arrange
        # --------------------------------------------------

        mock_start_run.return_value = "RUN001"

        timer = MagicMock()
        timer.stop.return_value = 5.0
        mock_timer.return_value = timer

        monitor = MagicMock()
        mock_monitor.return_value = monitor

        mock_auth_manager.return_value.login.side_effect = Exception(
            "Authentication failed"
        )

        # --------------------------------------------------
        # Act / Assert
        # --------------------------------------------------

        with pytest.raises(
            Exception,
            match="Authentication failed",
        ):
            main()

        # --------------------------------------------------
        # Assert
        # --------------------------------------------------

        mock_auth_manager.return_value.login.assert_called_once()

        mock_study_manager.return_value.get_batches.assert_not_called()

        mock_upload_manager.return_value.upload_batch.assert_not_called()

        mock_validation_manager.return_value.run_validation.assert_not_called()

        mock_report_downloader.return_value.login.assert_not_called()

        monitor.stop.assert_called_once()


    # ==========================================================
    # KW_005 - Upload failure
    # ==========================================================
    @patch("main.PerformanceMonitor")
    @patch("main.ReportDownloader")
    @patch("main.ValidationManager")
    @patch("main.UploadManager")
    @patch("main.StudyManager")
    @patch("main.AuthManager")
    @patch("main.APIClient")
    @patch("main.StepTimer")
    @patch("main.start_run")
    def test_kw_005_upload_failure(
        self,
        mock_start_run,
        mock_timer,
        mock_api_client,
        mock_auth_manager,
        mock_study_manager,
        mock_upload_manager,
        mock_validation_manager,
        mock_report_downloader,
        mock_monitor,
    ):
        """
        Test ID:
            KW_005

        Description:
            Verify that the application stops execution when
            batch upload fails.

        Expected Result:
            - An exception is raised.
            - Validation is not executed.
            - Report download is not initiated.
            - The performance monitor is stopped.
        """

        # --------------------------------------------------
        # Arrange
        # --------------------------------------------------

        mock_start_run.return_value = "RUN001"

        timer = MagicMock()
        timer.stop.return_value = 5.0
        mock_timer.return_value = timer

        monitor = MagicMock()
        mock_monitor.return_value = monitor

        batch = MagicMock()
        batch.name = "B01_DM"

        study_manager = mock_study_manager.return_value
        study_manager.get_batches.return_value = [batch]
        study_manager.study_exists.return_value = True

        mock_upload_manager.return_value.upload_batch.side_effect = Exception(
            "Upload failed"
        )

        # --------------------------------------------------
        # Act / Assert
        # --------------------------------------------------

        with pytest.raises(
            Exception,
            match="Upload failed",
        ):
            main()

        # --------------------------------------------------
        # Assert
        # --------------------------------------------------

        mock_auth_manager.return_value.login.assert_called_once()

        study_manager.get_batches.assert_called_once()

        study_manager.study_exists.assert_called_once_with(
            "B01_DM",
        )

        mock_upload_manager.return_value.upload_batch.assert_called_once_with(
            "B01_DM",
            batch,
        )

        mock_validation_manager.return_value.run_validation.assert_not_called()

        mock_report_downloader.return_value.login.assert_not_called()

        monitor.stop.assert_called_once()


    # ==========================================================
    # KW_006 - Report download failure
    # ==========================================================
    @patch("main.PerformanceMonitor")
    @patch("main.ReportDownloader")
    @patch("main.ValidationManager")
    @patch("main.UploadManager")
    @patch("main.StudyManager")
    @patch("main.AuthManager")
    @patch("main.APIClient")
    @patch("main.StepTimer")
    @patch("main.start_run")
    def test_kw_006_report_download_failure(
        self,
        mock_start_run,
        mock_timer,
        mock_api_client,
        mock_auth_manager,
        mock_study_manager,
        mock_upload_manager,
        mock_validation_manager,
        mock_report_downloader,
        mock_monitor,
    ):
        """
        Test ID:
            KW_006

        Description:
            Verify that the application raises an exception when
            the validation report download fails after a successful
            validation.

        Expected Result:
            - An exception is raised.
            - Validation completes successfully.
            - Report download is attempted.
            - The performance monitor is stopped.
        """

        # --------------------------------------------------
        # Arrange
        # --------------------------------------------------

        mock_start_run.return_value = "RUN001"

        timer = MagicMock()
        timer.stop.return_value = 5.0
        mock_timer.return_value = timer

        monitor = MagicMock()
        mock_monitor.return_value = monitor

        batch = MagicMock()
        batch.name = "B01_DM"

        study_manager = mock_study_manager.return_value
        study_manager.get_batches.return_value = [batch]
        study_manager.study_exists.return_value = True

        validation_manager = mock_validation_manager.return_value
        validation_manager.run_validation.return_value = "RUN123"

        report = mock_report_downloader.return_value
        report.login.side_effect = Exception(
            "Report download failed"
        )

        # --------------------------------------------------
        # Act / Assert
        # --------------------------------------------------

        with pytest.raises(
            Exception,
            match="Report download failed",
        ):
            main()

        # --------------------------------------------------
        # Assert
        # --------------------------------------------------

        mock_auth_manager.return_value.login.assert_called_once()

        study_manager.get_batches.assert_called_once()

        study_manager.study_exists.assert_called_once_with(
            "B01_DM",
        )

        mock_upload_manager.return_value.upload_batch.assert_called_once_with(
            "B01_DM",
            batch,
        )

        validation_manager.run_validation.assert_called_once_with(
            "B01_DM",
        )

        report.login.assert_called_once_with(
            batch_name="B01_DM",
            run_id="RUN123",
        )

        monitor.stop.assert_called_once()


class TestEdgeCases:
    """
    Test Suite:
        Edge Cases

    Description:
        Contains test cases that verify the application's behaviour
        under boundary and uncommon scenarios.
    """

    # ==========================================================
    # KW_007 - No batches available
    # ==========================================================
    @patch("main.PerformanceMonitor")
    @patch("main.ReportDownloader")
    @patch("main.ValidationManager")
    @patch("main.UploadManager")
    @patch("main.StudyManager")
    @patch("main.AuthManager")
    @patch("main.APIClient")
    @patch("main.StepTimer")
    @patch("main.end_run")
    @patch("main.start_run")
    def test_kw_007_no_batches_available(
        self,
        mock_start_run,
        mock_end_run,
        mock_timer,
        mock_api_client,
        mock_auth_manager,
        mock_study_manager,
        mock_upload_manager,
        mock_validation_manager,
        mock_report_downloader,
        mock_monitor,
    ):
        """
        Test ID:
            KW_007

        Description:
            Verify that the application completes successfully when
            no study batches are available for processing.

        Expected Result:
            - Authentication is successful.
            - No batch processing is performed.
            - Validation is not executed.
            - Report download is not initiated.
            - The performance monitor is stopped.
        """

        # --------------------------------------------------
        # Arrange
        # --------------------------------------------------

        mock_start_run.return_value = "RUN001"

        timer = MagicMock()
        timer.stop.return_value = 0.0
        mock_timer.return_value = timer

        monitor = MagicMock()
        mock_monitor.return_value = monitor

        study_manager = mock_study_manager.return_value
        study_manager.get_batches.return_value = []

        # --------------------------------------------------
        # Act
        # --------------------------------------------------

        main()

        # --------------------------------------------------
        # Assert
        # --------------------------------------------------

        mock_auth_manager.return_value.login.assert_called_once()

        study_manager.get_batches.assert_called_once()

        study_manager.study_exists.assert_not_called()

        mock_upload_manager.return_value.upload_batch.assert_not_called()

        mock_validation_manager.return_value.run_validation.assert_not_called()

        mock_report_downloader.return_value.login.assert_not_called()

        mock_end_run.assert_called_once()

        monitor.stop.assert_called_once()



    # ==========================================================
    # KW_008 - Multiple batches available
    # ==========================================================
    @patch("main.PerformanceMonitor")
    @patch("main.ReportDownloader")
    @patch("main.ValidationManager")
    @patch("main.UploadManager")
    @patch("main.StudyManager")
    @patch("main.AuthManager")
    @patch("main.APIClient")
    @patch("main.StepTimer")
    @patch("main.end_run")
    @patch("main.start_run")
    def test_kw_008_multiple_batches_available(
        self,
        mock_start_run,
        mock_end_run,
        mock_timer,
        mock_api_client,
        mock_auth_manager,
        mock_study_manager,
        mock_upload_manager,
        mock_validation_manager,
        mock_report_downloader,
        mock_monitor,
    ):
        """
        Test ID:
            KW_008

        Description:
            Verify that the application processes all available
            batches when multiple batches are returned.

        Expected Result:
            - Authentication is successful.
            - Every batch is uploaded.
            - Validation is executed for every batch.
            - Reports are downloaded for every batch.
            - The performance monitor is stopped.
        """

        # --------------------------------------------------
        # Arrange
        # --------------------------------------------------

        mock_start_run.return_value = "RUN001"

        timer = MagicMock()
        timer.stop.return_value = 10.0
        mock_timer.return_value = timer

        monitor = MagicMock()
        mock_monitor.return_value = monitor

        batch1 = MagicMock()
        batch1.name = "B01_DM"

        batch2 = MagicMock()
        batch2.name = "B02_AE"

        study_manager = mock_study_manager.return_value
        study_manager.get_batches.return_value = [batch1, batch2]
        study_manager.study_exists.return_value = True

        validation_manager = mock_validation_manager.return_value
        validation_manager.run_validation.side_effect = [
            "RUN001",
            "RUN002",
        ]

        # --------------------------------------------------
        # Act
        # --------------------------------------------------

        main()

        # --------------------------------------------------
        # Assert
        # --------------------------------------------------

        mock_auth_manager.return_value.login.assert_called_once()

        study_manager.get_batches.assert_called_once()

        assert study_manager.study_exists.call_count == 2

        assert mock_upload_manager.return_value.upload_batch.call_count == 2

        assert validation_manager.run_validation.call_count == 2

        assert mock_report_downloader.return_value.login.call_count == 2

        validation_manager.run_validation.assert_any_call("B01_DM")
        validation_manager.run_validation.assert_any_call("B02_AE")

        mock_report_downloader.return_value.login.assert_any_call(
            batch_name="B01_DM",
            run_id="RUN001",
        )

        mock_report_downloader.return_value.login.assert_any_call(
            batch_name="B02_AE",
            run_id="RUN002",
        )

        mock_end_run.assert_called_once()

        monitor.stop.assert_called_once()