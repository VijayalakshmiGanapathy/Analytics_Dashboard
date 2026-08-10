"""
test_main.py

Unit tests for main.py
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import main


# ==========================================================
# Sample Batch Info
# ==========================================================

def sample_batch_info(tmp_path):

    batch_folder = tmp_path / "B01_DM_dates"

    batch_folder.mkdir()

    original = batch_folder / "Original_Data"

    original.mkdir()

    return {

        "batch_name": "B01_DM_dates",

        "host_generator_key": "dm_key",

        "rule_count": 2,

        "original_data": original,

        "batch_folder": batch_folder,

        "rule_ids": [
            "CG0001",
            "CG0002",
        ],

    }


# ==========================================================
# Successful Execution
# ==========================================================

@patch("main.PerformanceMonitor")
@patch("main.Downloader")
@patch("main.Injector")
@patch("main.Browser")
@patch("main.BatchManager")
def test_main_success(
    mock_batch_manager,
    mock_browser,
    mock_injector,
    mock_downloader,
    mock_monitor,
    tmp_path,
):

    info = sample_batch_info(tmp_path)

    manager = MagicMock()

    manager.get_batches.return_value = [
        "B01_DM_dates"
    ]

    manager.get_batch_info.return_value = info

    mock_batch_manager.return_value = manager

    driver = MagicMock()

    browser = MagicMock()

    browser.get_driver.return_value = driver

    mock_browser.return_value = browser

    injector = MagicMock()

    injector.run.return_value = {

        "selected_rules": 2,

        "missing_rules": [],

    }

    mock_injector.return_value = injector

    monitor = MagicMock()

    mock_monitor.return_value = monitor

    main.main()

    manager.get_batches.assert_called_once()

    manager.get_batch_info.assert_called_once()

    browser.get_driver.assert_called_once()

    injector.run.assert_called_once()

    monitor.start.assert_called_once()

    monitor.stop.assert_called_once()


# ==========================================================
# Missing Rules
# ==========================================================

@patch("main.PerformanceMonitor")
@patch("main.Downloader")
@patch("main.Injector")
@patch("main.Browser")
@patch("main.BatchManager")
def test_main_missing_rules(
    mock_batch_manager,
    mock_browser,
    mock_injector,
    mock_downloader,
    mock_monitor,
    tmp_path,
):

    info = sample_batch_info(tmp_path)

    manager = MagicMock()

    manager.get_batches.return_value = [
        "B01_DM_dates"
    ]

    manager.get_batch_info.return_value = info

    mock_batch_manager.return_value = manager

    browser = MagicMock()

    browser.get_driver.return_value = MagicMock()

    mock_browser.return_value = browser

    injector = MagicMock()

    injector.run.return_value = {

        "selected_rules": 1,

        "missing_rules": [

            "CG9999",

        ],

    }

    mock_injector.return_value = injector

    mock_monitor.return_value = MagicMock()

    main.main()


# ==========================================================
# Exception Handling
# ==========================================================

@patch("main.PerformanceMonitor")
@patch("main.BatchManager")
def test_main_exception(
    mock_batch_manager,
    mock_monitor,
):

    manager = MagicMock()

    manager.get_batches.return_value = [

        "B01_DM_dates",

    ]

    manager.get_batch_info.side_effect = Exception(

        "Batch Failed"

    )

    mock_batch_manager.return_value = manager

    mock_monitor.return_value = MagicMock()

    main.main()


# ==========================================================
# No Batches
# ==========================================================

@patch("main.PerformanceMonitor")
@patch("main.BatchManager")
def test_main_no_batches(
    mock_batch_manager,
    mock_monitor,
):

    manager = MagicMock()

    manager.get_batches.return_value = []

    mock_batch_manager.return_value = manager

    monitor = MagicMock()

    mock_monitor.return_value = monitor

    main.main()

    monitor.start.assert_called_once()

    monitor.stop.assert_called_once()


# ==========================================================
# Browser Closed
# ==========================================================

@patch("main.Browser.close_driver")
@patch("main.PerformanceMonitor")
@patch("main.Downloader")
@patch("main.Injector")
@patch("main.Browser")
@patch("main.BatchManager")
def test_browser_closed(
    mock_batch_manager,
    mock_browser,
    mock_injector,
    mock_downloader,
    mock_monitor,
    mock_close,
    tmp_path,
):

    info = sample_batch_info(tmp_path)

    manager = MagicMock()

    manager.get_batches.return_value = [

        "B01_DM_dates",

    ]

    manager.get_batch_info.return_value = info

    mock_batch_manager.return_value = manager

    driver = MagicMock()

    browser = MagicMock()

    browser.get_driver.return_value = driver

    mock_browser.return_value = browser

    injector = MagicMock()

    injector.run.return_value = {

        "selected_rules": 2,

        "missing_rules": [],

    }

    mock_injector.return_value = injector

    mock_monitor.return_value = MagicMock()

    main.main()

    mock_close.assert_called_once_with(

        driver

    )


# ==========================================================
# Custom Arguments
# ==========================================================

@patch("main.PerformanceMonitor")
@patch("main.BatchManager")
def test_main_arguments(
    mock_batch_manager,
    mock_monitor,
):

    manager = MagicMock()

    manager.get_batches.return_value = []

    mock_batch_manager.return_value = manager

    mock_monitor.return_value = MagicMock()

    main.main(

        run_mode="single",

        batch="B01_DM_dates",

        log_id="TEST001",

    )

    mock_batch_manager.assert_called_once_with(

        run_mode="single",

        batch="B01_DM_dates",

    )

    mock_monitor.assert_called_once_with(

        log_id="TEST001",

    )