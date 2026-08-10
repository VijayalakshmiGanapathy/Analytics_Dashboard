"""
Unit tests for main.py
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import main


def create_batch_info():
    return {
        "batch_name": "B01_DM",
        "run_id": "Run1",
        "dirty_folder": Path("dirty"),
        "dataset_count": 2,
        "csv_files": [
            Path("DM.csv"),
            Path("AE.csv"),
        ],
        "output_file": Path("report.xlsx"),
    }


# =====================================================
# TC39
# Configuration validation
# =====================================================

@patch("main.error")
@patch("main.JAVA_EXE")
def test_java_missing(mock_java, mock_error):

    mock_java.exists.return_value = False

    main.main()

    mock_error.assert_called_once_with(
        "Java Executable Missing"
    )


# =====================================================
# TC40
# Successful execution
# =====================================================

@patch("main.DATA_FOLDER")
@patch("main.CONFIG_XML")
@patch("main.P21_JAR")
@patch("main.JAVA_EXE")
@patch("main.BatchManager")
@patch("main.P21Validator")
@patch("main.StepTimer")
def test_main_success(
    mock_timer,
    mock_validator,
    mock_manager,
    mock_java,
    mock_p21,
    mock_xml,
    mock_data,
):

    # Configuration OK
    for item in (
        mock_java,
        mock_p21,
        mock_xml,
        mock_data,
    ):
        item.exists.return_value = True

    manager = MagicMock()

    manager.get_batches.return_value = [
        Path("B01_DM")
    ]

    manager.get_batch_info.return_value = (
        create_batch_info()
    )

    mock_manager.return_value = manager

    validator = MagicMock()

    validator.validate.return_value = {

        "success": True,

        "report_size": 1024,

        "console_log": None,

    }

    mock_validator.return_value = validator

    # Two StepTimer objects
    overall = MagicMock()
    overall.stop.return_value = 12.5

    batch = MagicMock()
    batch.stop.return_value = 3.2

    mock_timer.side_effect = [
        overall,
        batch,
    ]

    main.main()

    validator.validate.assert_called_once()

    manager.get_batch_info.assert_called_once()


# =====================================================
# TC41
# Validation failure
# =====================================================

@patch("main.DATA_FOLDER")
@patch("main.CONFIG_XML")
@patch("main.P21_JAR")
@patch("main.JAVA_EXE")
@patch("main.BatchManager")
@patch("main.P21Validator")
@patch("main.StepTimer")
def test_validation_failed(
    mock_timer,
    mock_validator,
    mock_manager,
    mock_java,
    mock_p21,
    mock_xml,
    mock_data,
):

    for item in (
        mock_java,
        mock_p21,
        mock_xml,
        mock_data,
    ):
        item.exists.return_value = True

    manager = MagicMock()

    manager.get_batches.return_value = [
        Path("B01_DM")
    ]

    manager.get_batch_info.return_value = (
        create_batch_info()
    )

    mock_manager.return_value = manager

    validator = MagicMock()

    validator.validate.return_value = {

        "success": False,

        "console_log": Path("console.log"),

        "report_size": 0,

    }

    mock_validator.return_value = validator

    overall = MagicMock()
    overall.stop.return_value = 10

    batch = MagicMock()
    batch.stop.return_value = 2

    mock_timer.side_effect = [
        overall,
        batch,
    ]

    main.main()

    validator.validate.assert_called_once()


# =====================================================
# TC42
# Exception inside batch
# =====================================================

@patch("main.DATA_FOLDER")
@patch("main.CONFIG_XML")
@patch("main.P21_JAR")
@patch("main.JAVA_EXE")
@patch("main.BatchManager")
@patch("main.P21Validator")
@patch("main.StepTimer")
def test_batch_exception(
    mock_timer,
    mock_validator,
    mock_manager,
    mock_java,
    mock_p21,
    mock_xml,
    mock_data,
):

    for item in (
        mock_java,
        mock_p21,
        mock_xml,
        mock_data,
    ):
        item.exists.return_value = True

    manager = MagicMock()

    manager.get_batches.return_value = [
        Path("B01_DM")
    ]

    manager.get_batch_info.side_effect = Exception(
        "Folder Missing"
    )

    mock_manager.return_value = manager

    overall = MagicMock()
    overall.stop.return_value = 4

    mock_timer.return_value = overall

    main.main()


# =====================================================
# TC43
# Verify constructor arguments
# =====================================================

@patch("main.DATA_FOLDER")
@patch("main.CONFIG_XML")
@patch("main.P21_JAR")
@patch("main.JAVA_EXE")
@patch("main.BatchManager")
def test_constructor_arguments(
    mock_manager,
    mock_java,
    mock_p21,
    mock_xml,
    mock_data,
):

    for item in (
        mock_java,
        mock_p21,
        mock_xml,
        mock_data,
    ):
        item.exists.return_value = True

    manager = MagicMock()

    manager.get_batches.return_value = []

    mock_manager.return_value = manager

    with patch("main.P21Validator"), \
         patch("main.StepTimer") as timer:

        overall = MagicMock()
        overall.stop.return_value = 0

        timer.return_value = overall

        main.main(
            run_mode="single",
            batch="B01_DM",
        )

    mock_manager.assert_called_once_with(
        run_mode="single",
        batch="B01_DM",
    )