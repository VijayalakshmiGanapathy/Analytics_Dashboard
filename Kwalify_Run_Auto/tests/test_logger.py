"""
Unit tests for core.logger
"""

import logging

from config.config import LOG_FOLDER
from core import logger
from unittest.mock import call, patch


class TestLoggerConfiguration:
    """Tests for logger module configuration."""

    def test_logger_name(self):
        """Verify the logger name."""
        assert logger.logger.name == "kwalify"

    def test_logger_level(self):
        """Verify the logger level."""
        assert logger.logger.level == logging.INFO

    def test_logger_has_two_handlers(self):
        """Verify exactly two handlers are attached."""
        assert len(logger.logger.handlers) == 2

    def test_log_file_path(self):
        """Verify the log file location."""
        expected = LOG_FOLDER / "automation.log"
        assert logger.LOG_FILE == expected

    def test_file_handler_type(self):
        """Verify the file handler is a RotatingFileHandler."""
        file_handler = logger.logger.handlers[0]

        assert isinstance(
            file_handler,
            logging.handlers.RotatingFileHandler,
        )

    def test_console_handler_type(self):
        """Verify the console handler is a StreamHandler."""
        console_handler = logger.logger.handlers[1]

        assert isinstance(
            console_handler,
            logging.StreamHandler,
        )

    
    def test_file_handler_formatter(self):
        """Verify the file handler formatter."""
        formatter = logger.logger.handlers[0].formatter

        assert formatter._fmt == "%(asctime)s | %(message)s"
        assert formatter.datefmt == "%Y-%m-%d %H:%M:%S"

    def test_console_handler_formatter(self):
        """Verify the console handler formatter."""
        formatter = logger.logger.handlers[1].formatter

        assert formatter._fmt == "%(message)s"

    def test_execution_id_format(self):
        """Verify the execution id format."""
        execution_id = logger.EXECUTION_ID

        assert execution_id.startswith("RUN-")
        assert len(execution_id.split("-")) == 4

    


class TestWriteFunction:
    """Tests for the _write function."""

    @patch("core.logger.logger.info")
    def test_write_logs_formatted_message(self, mock_logger_info):
        """Verify _write logs the correctly formatted message."""

        logger._write("INFO", "Sample Message")

        expected = (
            f"{logger.EXECUTION_ID} | "
            f"{'INFO':<7} | "
            "Sample Message"
        )

        mock_logger_info.assert_called_once_with(expected)

class TestInfoFunction:
    """Tests for info()."""

    @patch("core.logger._write")
    def test_info_calls_write(self, mock_write):
        """Verify info delegates to _write."""

        logger.info("Application Started")

        mock_write.assert_called_once_with(
            "INFO",
            "Application Started",
        )


class TestSuccessFunction:
    """Tests for success()."""

    @patch("core.logger._write")
    def test_success_calls_write(self, mock_write):
        """Verify success delegates to _write."""

        logger.success("Completed")

        mock_write.assert_called_once_with(
            "SUCCESS",
            "Completed",
        )


class TestWarningFunction:
    """Tests for warning()."""

    @patch("core.logger._write")
    def test_warning_calls_write(self, mock_write):
        """Verify warning delegates to _write."""

        logger.warning("Low Memory")

        mock_write.assert_called_once_with(
            "WARNING",
            "Low Memory",
        )   


class TestErrorFunction:
    """Tests for error()."""

    @patch("core.logger._write")
    def test_error_calls_write(self, mock_write):
        """Verify error delegates to _write."""

        logger.error("Unexpected Error")

        mock_write.assert_called_once_with(
            "ERROR",
            "Unexpected Error",
        )

class TestSeparatorFunction:
    """Tests for separator()."""

    @patch("core.logger._write")
    def test_separator_calls_write(self, mock_write):
        """Verify separator writes a separator line."""

        logger.separator()

        mock_write.assert_called_once_with(
            "INFO",
            "-" * 70,
        )


class TestBlankFunction:
    """Tests for blank()."""

    @patch("core.logger.logger.info")
    def test_blank_logs_empty_line(self, mock_logger_info):
        """Verify blank writes an empty log line."""

        logger.blank()

        mock_logger_info.assert_called_once_with("")


class TestStartRun:
    """Tests for start_run()."""

    @patch("core.logger.separator")
    @patch("core.logger.info")
    def test_start_run(self, mock_info, mock_separator):
        """Verify start_run logs the expected messages."""

        execution_id = logger.start_run()

        assert execution_id == logger.EXECUTION_ID

        assert mock_separator.call_count == 2

        mock_info.assert_called_once_with(
            "Kwalify Automation Started",
        )

class TestEndRun:
    """Tests for end_run()."""

    @patch("core.logger.separator")
    @patch("core.logger.success")
    def test_end_run(self, mock_success, mock_separator):
        """Verify end_run logs the expected messages."""

        logger.end_run()

        assert mock_separator.call_count == 2

        mock_success.assert_called_once_with(
            "Automation Completed",
        )