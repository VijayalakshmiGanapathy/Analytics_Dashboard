"""
test_logger.py

Unit tests for core.logger
"""

from unittest.mock import patch

from core import logger


# ==========================================================
# _write()
# ==========================================================

@patch("core.logger.logger.info")
def test_write(mock_info):

    logger._write("INFO", "Test Message")

    mock_info.assert_called_once()

    message = mock_info.call_args[0][0]

    assert "INFO" in message
    assert "Test Message" in message
    assert logger.EXECUTION_ID in message


# ==========================================================
# separator()
# ==========================================================

@patch("core.logger._write")
def test_separator(mock_write):

    logger.separator()

    mock_write.assert_called_once_with(
        "INFO",
        "-" * 70,
    )


# ==========================================================
# section()
# ==========================================================

@patch("core.logger.info")
def test_section(mock_info):

    logger.section("Batch Started")

    assert mock_info.call_count == 3

    mock_info.assert_any_call("=" * 60)

    mock_info.assert_any_call("Batch Started")


# ==========================================================
# subitem()
# ==========================================================

@patch("core.logger.info")
def test_subitem(mock_info):

    logger.subitem("Uploading DM.csv")

    mock_info.assert_called_once_with(
        "    • Uploading DM.csv"
    )


# ==========================================================
# blank()
# ==========================================================

@patch("core.logger.logger.info")
def test_blank(mock_logger):

    logger.blank()

    mock_logger.assert_called_once_with("")


# ==========================================================
# info()
# ==========================================================

@patch("core.logger._write")
def test_info(mock_write):

    logger.info("Information")

    mock_write.assert_called_once_with(
        "INFO",
        "Information",
    )


# ==========================================================
# success()
# ==========================================================

@patch("core.logger._write")
def test_success(mock_write):

    logger.success("Completed")

    mock_write.assert_called_once_with(
        "SUCCESS",
        "Completed",
    )


# ==========================================================
# warning()
# ==========================================================

@patch("core.logger._write")
def test_warning(mock_write):

    logger.warning("Warning Message")

    mock_write.assert_called_once_with(
        "WARNING",
        "Warning Message",
    )


# ==========================================================
# error()
# ==========================================================

@patch("core.logger._write")
def test_error(mock_write):

    logger.error("Failure")

    mock_write.assert_called_once_with(
        "ERROR",
        "Failure",
    )


# ==========================================================
# start_run()
# ==========================================================

@patch("core.logger.separator")
@patch("core.logger.info")
def test_start_run(
    mock_info,
    mock_separator,
):

    execution_id = logger.start_run()

    assert execution_id == logger.EXECUTION_ID

    assert mock_separator.call_count == 2

    mock_info.assert_called_once_with(
        "Kwalify Automation Started"
    )


# ==========================================================
# end_run()
# ==========================================================

@patch("core.logger.separator")
@patch("core.logger.success")
def test_end_run(
    mock_success,
    mock_separator,
):

    logger.end_run()

    assert mock_separator.call_count == 2

    mock_success.assert_called_once_with(
        "Automation Completed"
    )


# ==========================================================
# EXECUTION_ID
# ==========================================================

def test_execution_id():

    assert logger.EXECUTION_ID.startswith("RUN-")

    assert len(logger.EXECUTION_ID) > 20


# ==========================================================
# Logger Configuration
# ==========================================================

def test_logger_configuration():

    assert logger.logger.level == 20

    assert len(logger.logger.handlers) == 2