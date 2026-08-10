from unittest.mock import patch

import core.logger as logger_module


@patch("core.logger.logger.info")
def test_write_invokes_logger_info(mock_info):
    """_write should call logger.info with formatted text."""
    logger_module._write("INFO", "Test message")
    mock_info.assert_called_once()
    assert "INFO" in mock_info.call_args[0][0]


@patch("core.logger.logger.info")
def test_separator_writes_seventy_dashes(mock_info):
    """separator should log a line of dashes."""
    logger_module.separator()
    assert mock_info.call_count == 1
    assert "-" * 70 in mock_info.call_args[0][0]


@patch("core.logger.info")
def test_section_writes_header_title_and_footer(mock_info):
    """section should log a header, title, and footer."""
    logger_module.section("Section Title")
    assert mock_info.call_count == 3
    assert "Section Title" in mock_info.call_args_list[1][0][0]


@patch("core.logger.info")
def test_subitem_formats_text_as_bullet(mock_info):
    """subitem should format text with a bullet prefix."""
    logger_module.subitem("Detail text")
    mock_info.assert_called_once_with("    • Detail text")


@patch("core.logger.logger.info")
def test_blank_logs_empty_line(mock_info):
    """blank should log an empty line."""
    logger_module.blank()
    mock_info.assert_called_once_with("")


@patch("core.logger.logger.info")
def test_info_writes_info_message(mock_info):
    """info should log an INFO-level message with the provided text."""
    logger_module.info("Hello")
    assert "INFO" in mock_info.call_args[0][0]
    assert "Hello" in mock_info.call_args[0][0]


@patch("core.logger.logger.info")
def test_success_writes_success_message(mock_info):
    logger_module.success("Done")
    assert "SUCCESS" in mock_info.call_args[0][0]


@patch("core.logger.logger.info")
def test_warning_writes_warning_message(mock_info):
    logger_module.warning("Watch out")
    assert "WARNING" in mock_info.call_args[0][0]


@patch("core.logger.logger.info")
def test_error_writes_error_message(mock_info):
    logger_module.error("Problem")
    assert "ERROR" in mock_info.call_args[0][0]


@patch("core.logger.logger.info")
def test_start_and_end_run_return_execution_id_and_log_messages(mock_info):
    execution_id = logger_module.start_run()
    assert execution_id.startswith("RUN-")
    logger_module.end_run()
    assert mock_info.call_count >= 4
