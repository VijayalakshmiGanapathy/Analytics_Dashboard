"""
Unit tests for logger.py
"""

from unittest.mock import patch

from core import logger


# ======================================================
# TC29
# Verify info() logs INFO message
# ======================================================
@patch("core.logger.logger.info")
def test_info(mock_logger):
    logger.info("Test message")

    mock_logger.assert_called_once()

    logged_message = mock_logger.call_args[0][0]

    assert "INFO" in logged_message
    assert "Test message" in logged_message


# ======================================================
# TC30
# Verify success() logs SUCCESS message
# ======================================================
@patch("core.logger.logger.info")
def test_success(mock_logger):
    logger.success("Completed")

    logged_message = mock_logger.call_args[0][0]

    assert "SUCCESS" in logged_message
    assert "Completed" in logged_message


# ======================================================
# TC31
# Verify warning() logs WARNING message
# ======================================================
@patch("core.logger.logger.info")
def test_warning(mock_logger):
    logger.warning("Low disk space")

    logged_message = mock_logger.call_args[0][0]

    assert "WARNING" in logged_message
    assert "Low disk space" in logged_message


# ======================================================
# TC32
# Verify error() logs ERROR message
# ======================================================
@patch("core.logger.logger.info")
def test_error(mock_logger):
    logger.error("Failure")

    logged_message = mock_logger.call_args[0][0]

    assert "ERROR" in logged_message
    assert "Failure" in logged_message


# ======================================================
# TC33
# Verify blank() writes empty line
# ======================================================
@patch("core.logger.logger.info")
def test_blank(mock_logger):
    logger.blank()

    mock_logger.assert_called_once_with("")


# ======================================================
# TC34
# Verify separator() writes separator line
# ======================================================
@patch("core.logger._write")
def test_separator(mock_write):
    logger.separator()

    mock_write.assert_called_once_with(
        "INFO",
        "-" * 70,
    )


# ======================================================
# TC35
# Verify subitem() formats bullet correctly
# ======================================================
@patch("core.logger.info")
def test_subitem(mock_info):
    logger.subitem("Dataset1")

    mock_info.assert_called_once_with(
        "    • Dataset1"
    )


# ======================================================
# TC36
# Verify section() writes heading correctly
# ======================================================
@patch("core.logger.info")
def test_section(mock_info):
    logger.section("Batch Started")

    line = "=" * 60

    assert mock_info.call_count == 3

    mock_info.assert_any_call(line)
    mock_info.assert_any_call("Batch Started")


# ======================================================
# TC37
# Verify start_run() logs start messages
# ======================================================
@patch("core.logger.separator")
@patch("core.logger.info")
def test_start_run(mock_info, mock_separator):
    execution_id = logger.start_run()

    assert execution_id == logger.EXECUTION_ID

    assert mock_separator.call_count == 2

    mock_info.assert_called_with(
        "Kwalify Automation Started"
    )


# ======================================================
# TC38
# Verify end_run() logs completion
# ======================================================
@patch("core.logger.separator")
@patch("core.logger.success")
def test_end_run(mock_success, mock_separator):
    logger.end_run()

    assert mock_separator.call_count == 2

    mock_success.assert_called_once_with(
        "Automation Completed"
    )