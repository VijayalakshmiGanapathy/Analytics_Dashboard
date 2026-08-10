"""
test_report_downloader.py

Unit tests for the ReportDownloader class.
"""

from pathlib import Path

from unittest.mock import MagicMock, patch

from core.report_downloader import ReportDownloader

from selenium.webdriver.common.by import By

from selenium.common.exceptions import NoSuchElementException

from config.config import (
    FRONTEND_URL, 
    FRONTEND_USERNAME,
    FRONTEND_PASSWORD,
)

import pytest

class TestReportDownloaderInitialization:
    """
    Unit tests for ReportDownloader initialization.
    """

    # ==========================================================
    # RD_001 - __init__()
    # ==========================================================

    @patch("core.report_downloader.WebDriverWait")
    @patch("core.report_downloader.webdriver.Chrome")
    @patch("core.report_downloader.ChromeDriverManager")
    @patch("core.report_downloader.Service")
    @patch("core.report_downloader.Options")
    def test_init_configures_chrome_options(
        self,
        mock_options,
        mock_service,
        mock_driver_manager,
        mock_chrome,
        mock_wait,
    ):
        """
        Test ID : RD_001

        Verify that ReportDownloader configures the required
        Chrome options and download preferences during
        initialization.
        """

        # Arrange
        options = MagicMock()
        mock_options.return_value = options

        mock_driver_manager.return_value.install.return_value = (
            "chromedriver.exe"
        )

        mock_chrome.return_value = MagicMock()

        # Act
        ReportDownloader()

        # Assert

        # Verify Chrome arguments
        expected_arguments = [
            r"--user-data-dir=D:\Test Automation\Kwalify_Run_Auto\chrome_profile",
            "--remote-debugging-port=9222",
            "--no-first-run",
            "--no-default-browser-check",
        ]

        actual_arguments = [
            call.args[0]
            for call in options.add_argument.call_args_list
        ]

        assert actual_arguments == expected_arguments

        # Verify download preferences
        options.add_experimental_option.assert_called_once()

        option_name, preferences = (
            options.add_experimental_option.call_args.args
        )

        assert option_name == "prefs"

        expected_preferences = {
            "download.default_directory":
                r"D:\Test Automation\Kwalify_Run_Auto\downloads",
                "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
        }

        assert preferences == expected_preferences


    # ==========================================================
    # RD_002 - __init__()
    # ==========================================================

    @patch("core.report_downloader.WebDriverWait")
    @patch("core.report_downloader.webdriver.Chrome")
    @patch("core.report_downloader.ChromeDriverManager")
    @patch("core.report_downloader.Service")
    @patch("core.report_downloader.Options")
    def test_init_creates_chrome_webdriver(
        self,
        mock_options,
        mock_service,
        mock_driver_manager,
        mock_chrome,
        mock_wait,
    ):
        """
        Test ID : RD_002

        Verify that ReportDownloader creates the Chrome
        WebDriver using the configured Service and Options.
        """

        # Arrange
        options = MagicMock()
        mock_options.return_value = options

        mock_driver_manager.return_value.install.return_value = (
            "chromedriver.exe"
        )

        service = MagicMock()
        mock_service.return_value = service

        driver = MagicMock()
        mock_chrome.return_value = driver

        # Act
        downloader = ReportDownloader()

        # Assert
        mock_driver_manager.return_value.install.assert_called_once()

        mock_service.assert_called_once_with(
            "chromedriver.exe"
        )

        mock_chrome.assert_called_once_with(
            service=service,
            options=options,
        )

        assert downloader.driver is driver



    # ==========================================================
    # RD_003 - __init__()
    # ==========================================================

    @patch("core.report_downloader.WebDriverWait")
    @patch("core.report_downloader.webdriver.Chrome")
    @patch("core.report_downloader.ChromeDriverManager")
    @patch("core.report_downloader.Service")
    @patch("core.report_downloader.Options")
    def test_init_initializes_webdriver_wait(
        self,
        mock_options,
        mock_service,
        mock_driver_manager,
        mock_chrome,
        mock_wait,
    ):
        """
        Test ID : RD_003

        Verify that ReportDownloader initializes
        WebDriverWait with the Chrome WebDriver and
        a timeout of 20 seconds.
        """

        # Arrange
        options = MagicMock()
        mock_options.return_value = options

        mock_driver_manager.return_value.install.return_value = (
            "chromedriver.exe"
        )

        driver = MagicMock()
        mock_chrome.return_value = driver

        wait = MagicMock()
        mock_wait.return_value = wait

        # Act
        downloader = ReportDownloader()

        # Assert
        mock_wait.assert_called_once_with(
            driver,
            20,
        )

        assert downloader.wait is wait



class TestLoginSuccess:
    """
    Unit tests for the ReportDownloader.login() method.
    """

    # ==========================================================
    # RD_004 - login()
    # ==========================================================

    @patch("core.report_downloader.time.sleep")
    @patch("core.report_downloader.StepTimer")
    @patch("core.report_downloader.success")
    @patch("core.report_downloader.info")
    def test_login_skips_authentication_when_already_logged_in(
        self,
        mock_info,
        mock_success,
        mock_timer,
        mock_sleep,
    ):
        """
        Test ID : RD_004

        Verify that login() skips the authentication step when
        the user is already logged in.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.return_value = 2.35
        mock_timer.return_value = timer

        downloader = ReportDownloader.__new__(ReportDownloader)

        downloader.driver = MagicMock()
        downloader.wait = MagicMock()

        downloader.driver.current_url = (
            "http://localhost/dashboard"
        )

        downloader.driver.execute_script = MagicMock()

        downloader.driver.get = MagicMock()

        study_row = MagicMock()
        row = MagicMock()
        download_button = MagicMock()

        row.find_element.return_value = download_button

        download_folder = MagicMock()

        with (
            patch("core.report_downloader.Path") as mock_path,
            patch("core.report_downloader.shutil.move"),
        ):

            latest_file = MagicMock()
            latest_file.name = "Validation_Report.xlsx"
            latest_file.stat.return_value.st_mtime = 100

            download_folder.glob.side_effect = [
                [],
                [latest_file],
            ]

            mock_path.return_value = download_folder

            downloader.wait.until.side_effect = [
                None,               # table
                study_row,          # study row
                None,               # url_contains
                row,                # run row
                None,               # button clickable
            ]

            # Act
            downloader.login(
                "Study001",
                "RUN001",
            )

        # Assert

        downloader.driver.get.assert_any_call(FRONTEND_URL)

        downloader.driver.find_element.assert_not_called()



    # ==========================================================
    # RD_005 - login()
    # ==========================================================

    @patch("core.report_downloader.time.sleep")
    @patch("core.report_downloader.StepTimer")
    @patch("core.report_downloader.success")
    @patch("core.report_downloader.info")
    def test_login_authenticates_when_not_logged_in(
        self,
        mock_info,
        mock_success,
        mock_timer,
        mock_sleep,
    ):
        """
        Test ID : RD_005

        Verify that login() performs frontend authentication
        when the user is not already logged in.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.return_value = 2.50
        mock_timer.return_value = timer

        downloader = ReportDownloader.__new__(ReportDownloader)

        downloader.driver = MagicMock()
        downloader.wait = MagicMock()

        # Force authentication
        downloader.driver.current_url = FRONTEND_URL

        username = MagicMock()
        password = MagicMock()
        login_button = MagicMock()

        downloader.driver.find_element.side_effect = [
            password,
            login_button,
        ]

        study_row = MagicMock()
        row = MagicMock()
        download_button = MagicMock()

        row.find_element.return_value = download_button

        latest_file = MagicMock()
        latest_file.name = "Validation_Report.xlsx"
        latest_file.stat.return_value.st_mtime = 100

        download_folder = MagicMock()
        report_folder = MagicMock()

        with (
            patch("core.report_downloader.Path") as mock_path,
            patch("core.report_downloader.shutil.move"),
        ):

            mock_path.side_effect = [
                download_folder,
                report_folder,
            ]

            download_folder.glob.side_effect = [
                [],
                [latest_file],
            ]

            downloader.wait.until.side_effect = [
                username,      # Username textbox
                None,          # Dashboard URL
                None,          # Table
                study_row,     # Study row
                None,          # Study URL
                row,           # Run row
                None,          # Download button clickable
            ]

            # Act
            downloader.login(
                "Study001",
                "RUN001",
            )

        # Assert
        username.send_keys.assert_called_once_with(
            FRONTEND_USERNAME
        )

        password.send_keys.assert_called_once_with(
            FRONTEND_PASSWORD
        )

        login_button.click.assert_called_once()


    # ==========================================================
    # RD_006 - login()
    # ==========================================================

    @patch("core.report_downloader.time.sleep")
    @patch("core.report_downloader.StepTimer")
    @patch("core.report_downloader.success")
    @patch("core.report_downloader.info")
    def test_login_opens_selected_study(
        self,
        mock_info,
        mock_success,
        mock_timer,
        mock_sleep,
    ):
        """
        Test ID : RD_006

        Verify that login() opens the requested study from
        the Admin Dashboard after successful authentication.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.return_value = 2.40
        mock_timer.return_value = timer

        downloader = ReportDownloader.__new__(ReportDownloader)

        downloader.driver = MagicMock()
        downloader.wait = MagicMock()

        # Skip authentication
        downloader.driver.current_url = f"{FRONTEND_URL}/dashboard"

        study_row = MagicMock()
        row = MagicMock()
        download_button = MagicMock()
        row.find_element.return_value = download_button

        latest_file = MagicMock()
        latest_file.name = "Validation_Report.xlsx"
        latest_file.stat.return_value.st_mtime = 100

        download_folder = MagicMock()
        report_folder = MagicMock()

        with (
            patch("core.report_downloader.Path") as mock_path,
            patch("core.report_downloader.shutil.move"),
        ):

            mock_path.side_effect = [
                download_folder,
                report_folder,
            ]

            download_folder.glob.side_effect = [
                [],
                [latest_file],
            ]

            downloader.wait.until.side_effect = [
                None,          # Table loaded
                study_row,     # Study row
                None,          # Study page loaded
                row,           # Run row
                None,          # Download button clickable
            ]

            # Act
            downloader.login(
                "Study001",
                "RUN001",
            )

        # Assert

        downloader.driver.get.assert_any_call(
            f"{FRONTEND_URL}/admin/dashboard"
        )

        downloader.driver.execute_script.assert_any_call(
            "arguments[0].scrollIntoView({block:'center'});",
            study_row,
        )

        study_row.click.assert_called_once()



    # ==========================================================
    # RD_007 - login()
    # ==========================================================

    @patch("core.report_downloader.time.sleep")
    @patch("core.report_downloader.StepTimer")
    @patch("core.report_downloader.success")
    @patch("core.report_downloader.info")
    def test_login_removes_existing_validation_reports(
        self,
        mock_info,
        mock_success,
        mock_timer,
        mock_sleep,
    ):
        """
        Test ID : RD_007

        Verify that login() removes existing validation reports
        before downloading a new report.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.return_value = 2.45
        mock_timer.return_value = timer

        downloader = ReportDownloader.__new__(ReportDownloader)

        downloader.driver = MagicMock()
        downloader.wait = MagicMock()

        # Skip authentication
        downloader.driver.current_url = f"{FRONTEND_URL}/dashboard"

        study_row = MagicMock()
        row = MagicMock()
        download_button = MagicMock()
        row.find_element.return_value = download_button

        old_file1 = MagicMock()
        old_file2 = MagicMock()

        latest_file = MagicMock()
        latest_file.name = "Validation_Report_Study001.xlsx"
        latest_file.stat.return_value.st_mtime = 100

        download_folder = MagicMock()
        report_folder = MagicMock()

        with (
            patch("core.report_downloader.Path") as mock_path,
            patch("core.report_downloader.shutil.move"),
        ):

            mock_path.side_effect = [
                download_folder,
                report_folder,
            ]

            download_folder.glob.side_effect = [
                [old_file1, old_file2],   # Existing reports
                [latest_file],            # Newly downloaded report
            ]

            downloader.wait.until.side_effect = [
                None,          # Table
                study_row,     # Study row
                None,          # Study page
                row,           # Run row
                None,          # Download button
            ]

            # Act
            downloader.login(
                "Study001",
                "RUN001",
            )

        # Assert

        download_folder.mkdir.assert_called_once_with(
            exist_ok=True
        )

        old_file1.unlink.assert_called_once()

        old_file2.unlink.assert_called_once()


    # ==========================================================
    # RD_008 - login()
    # ==========================================================

    @patch("core.report_downloader.time.sleep")
    @patch("core.report_downloader.StepTimer")
    @patch("core.report_downloader.success")
    @patch("core.report_downloader.info")
    def test_login_clicks_download_button(
        self,
        mock_info,
        mock_success,
        mock_timer,
        mock_sleep,
    ):
        """
        Test ID : RD_008

        Verify that login() clicks the download button for the
        requested validation run.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.return_value = 2.60
        mock_timer.return_value = timer

        downloader = ReportDownloader.__new__(ReportDownloader)

        downloader.driver = MagicMock()
        downloader.wait = MagicMock()

        # Skip authentication
        downloader.driver.current_url = f"{FRONTEND_URL}/dashboard"

        study_row = MagicMock()

        row = MagicMock()
        download_button = MagicMock()
        row.find_element.return_value = download_button

        latest_file = MagicMock()
        latest_file.name = "Validation_Report_B01.xlsx"
        latest_file.stat.return_value.st_mtime = 100

        download_folder = MagicMock()
        report_folder = MagicMock()

        with (
            patch("core.report_downloader.Path") as mock_path,
            patch("core.report_downloader.shutil.move"),
        ):

            mock_path.side_effect = [
                download_folder,
                report_folder,
            ]

            download_folder.glob.side_effect = [
                [],
                [latest_file],
            ]

            downloader.wait.until.side_effect = [
                None,          # Table
                study_row,     # Study row
                None,          # Study page
                row,           # Run row
                None,          # Download button clickable
            ]

            # Act
            downloader.login(
                "Study001",
                "RUN001",
            )

        # Assert

        row.find_element.assert_called_once_with(
            By.XPATH,
            ".//button[.//mat-icon[normalize-space()='save_alt']]",
        )

        downloader.driver.execute_script.assert_any_call(
            "arguments[0].scrollIntoView({block:'center'});",
            download_button,
        )

        downloader.driver.execute_script.assert_any_call(
            "arguments[0].click();",
            download_button,
        )


    # ==========================================================
    # RD_009 - login()
    # ==========================================================

    @patch("core.report_downloader.time.sleep")
    @patch("core.report_downloader.StepTimer")
    @patch("core.report_downloader.success")
    @patch("core.report_downloader.info")
    @patch("core.report_downloader.shutil.move")
    def test_login_moves_downloaded_report(
        self,
        mock_move,
        mock_info,
        mock_success,
        mock_timer,
        mock_sleep,
    ):
        """
        Test ID : RD_009

        Verify that the downloaded validation report is moved
        after a successful download.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.return_value = 2.75
        mock_timer.return_value = timer

        downloader = ReportDownloader.__new__(ReportDownloader)

        downloader.driver = MagicMock()
        downloader.wait = MagicMock()

        downloader.driver.current_url = f"{FRONTEND_URL}/dashboard"

        study_row = MagicMock()

        row = MagicMock()
        download_button = MagicMock()
        row.find_element.return_value = download_button

        latest_file = MagicMock()
        latest_file.name = "Validation_Report_B01.xlsx"
        latest_file.stat.return_value.st_mtime = 100

        download_folder = MagicMock()
        report_folder = MagicMock()

        with patch("core.report_downloader.Path") as mock_path:

            mock_path.side_effect = [
                download_folder,
                report_folder,
            ]

            download_folder.glob.side_effect = [
                [],
                [latest_file],
            ]

            downloader.wait.until.side_effect = [
                None,
                study_row,
                None,
                row,
                None,
            ]

            # Act
            downloader.login(
                "B01_DM_dates",
                "RUN001",
            )

        # Assert

        mock_move.assert_called_once()

        src, dest = mock_move.call_args.args

        assert src == str(latest_file)

        assert isinstance(dest, str)


    
    # ==========================================================
    # RD_010 - login()
    # ==========================================================

    @patch("core.report_downloader.time.sleep")
    @patch("core.report_downloader.StepTimer")
    @patch("core.report_downloader.success")
    @patch("core.report_downloader.info")
    def test_login_raises_runtime_error_when_report_download_fails(
        self,
        mock_info,
        mock_success,
        mock_timer,
        mock_sleep,
    ):
        """
        Test ID : RD_010

        Verify that login() raises RuntimeError when the
        validation report is not downloaded.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.return_value = 2.80
        mock_timer.return_value = timer

        downloader = ReportDownloader.__new__(ReportDownloader)

        downloader.driver = MagicMock()
        downloader.wait = MagicMock()

        # Skip authentication
        downloader.driver.current_url = f"{FRONTEND_URL}/dashboard"

        study_row = MagicMock()
        row = MagicMock()
        download_button = MagicMock()
        row.find_element.return_value = download_button

        download_folder = MagicMock()
        report_folder = MagicMock()

        with patch("core.report_downloader.Path") as mock_path:

            mock_path.side_effect = [
                download_folder,
                report_folder,
            ]

            # No downloaded files found
            download_folder.glob.side_effect = [
                [],         # Cleanup
                *([[]] * 60)  # Polling loop (60 attempts)
            ]

            downloader.wait.until.side_effect = [
                None,          # Table
                study_row,     # Study row
                None,          # Study page
                row,           # Run row
                None,          # Download button clickable
            ]

            # Act / Assert
            with pytest.raises(
                RuntimeError,
                match="Validation report download failed.",
            ):
                downloader.login(
                    "B01_DM_dates",
                    "RUN001",
                )



    # ==========================================================
    # RD_011 - login()
    # ==========================================================

    @patch("core.report_downloader.time.sleep")
    @patch("core.report_downloader.StepTimer")
    @patch("core.report_downloader.success")
    @patch("core.report_downloader.info")
    @patch("core.report_downloader.shutil.move")
    def test_login_closes_browser_after_successful_download(
        self,
        mock_move,
        mock_info,
        mock_success,
        mock_timer,
        mock_sleep,
    ):
        """
        Test ID : RD_011

        Verify that the browser is closed after a successful
        report download.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.return_value = 2.75
        mock_timer.return_value = timer

        downloader = ReportDownloader.__new__(ReportDownloader)

        downloader.driver = MagicMock()
        downloader.wait = MagicMock()

        # Skip authentication
        downloader.driver.current_url = f"{FRONTEND_URL}/dashboard"

        study_row = MagicMock()

        row = MagicMock()
        download_button = MagicMock()
        row.find_element.return_value = download_button

        latest_file = MagicMock()
        latest_file.name = "Validation_Report_B01.xlsx"
        latest_file.stat.return_value.st_mtime = 100

        download_folder = MagicMock()
        report_folder = MagicMock()

        with patch("core.report_downloader.Path") as mock_path:

            mock_path.side_effect = [
                download_folder,
                report_folder,
            ]

            download_folder.glob.side_effect = [
                [],
                [latest_file],
            ]

            downloader.wait.until.side_effect = [
                None,
                study_row,
                None,
                row,
                None,
            ]

            # Act
            downloader.login(
                "B01_DM_dates",
                "RUN001",
            )

        # Assert
        downloader.driver.quit.assert_called_once()


    
    # ==========================================================
    # RD_012 - login()
    # ==========================================================

    @patch("core.report_downloader.time.sleep")
    @patch("core.report_downloader.StepTimer")
    @patch("core.report_downloader.success")
    @patch("core.report_downloader.info")
    @patch("core.report_downloader.shutil.move")
    def test_login_ignores_exception_when_deleting_existing_reports(
        self,
        mock_move,
        mock_info,
        mock_success,
        mock_timer,
        mock_sleep,
    ):
        """
        Test ID : RD_012

        Verify that login() ignores exceptions raised while
        deleting existing validation reports and continues
        downloading the latest report.
        """

        # Arrange
        timer = MagicMock()
        timer.stop.return_value = 2.50
        mock_timer.return_value = timer

        downloader = ReportDownloader.__new__(ReportDownloader)

        downloader.driver = MagicMock()
        downloader.wait = MagicMock()

        # Skip authentication
        downloader.driver.current_url = f"{FRONTEND_URL}/dashboard"

        study_row = MagicMock()

        row = MagicMock()
        download_button = MagicMock()
        row.find_element.return_value = download_button

        # Existing report that cannot be deleted
        old_file = MagicMock()
        old_file.unlink.side_effect = Exception("Unable to delete file")

        # Newly downloaded report
        latest_file = MagicMock()
        latest_file.name = "Validation_Report_B01.xlsx"
        latest_file.stat.return_value.st_mtime = 100

        download_folder = MagicMock()
        report_folder = MagicMock()

        with patch("core.report_downloader.Path") as mock_path:

            mock_path.side_effect = [
                download_folder,
                report_folder,
            ]

            download_folder.glob.side_effect = [
                [old_file],          # Existing reports
                [latest_file],       # Downloaded report
            ]

            downloader.wait.until.side_effect = [
                None,          # Table loaded
                study_row,     # Study row
                None,          # Study page loaded
                row,           # Validation run row
                None,          # Download button clickable
            ]

            # Act
            downloader.login(
                "B01_DM_dates",
                "RUN001",
            )

        # Assert
        old_file.unlink.assert_called_once()

        # Workflow should continue successfully
        mock_move.assert_called_once()

        downloader.driver.quit.assert_called_once()