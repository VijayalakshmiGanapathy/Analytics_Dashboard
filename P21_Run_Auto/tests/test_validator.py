"""
Unit tests for validator.py
"""

import subprocess
from pathlib import Path
from unittest.mock import Mock, patch

from core.validator import P21Validator


# ======================================================
# TC17
# Verify build_command() creates correct CLI command
# ======================================================

def test_build_command():
    validator = P21Validator()

    source = Path("data/B01/dirty")
    report = Path("reports/report.xlsx")

    command = validator.build_command(source, report)

    assert command[1] == "-jar"
    assert f"--source.sdtm={source}" in command
    assert f"--report={report}" in command


# ======================================================
# TC18
# Verify save_console_log() creates log file
# ======================================================

def test_save_console_log(tmp_path):
    validator = P21Validator()

    output_file = tmp_path / "P21_reports" / "report.xlsx"
    output_file.parent.mkdir()

    log_file = validator.save_console_log(
        output_file,
        "stdout text",
        "stderr text",
    )

    assert log_file.exists()

    content = log_file.read_text(encoding="utf-8")

    assert "STDOUT" in content
    assert "stderr text" in content


# ======================================================
# TC19
# Validation succeeds
# ======================================================

@patch("core.validator.time.perf_counter")
@patch("core.validator.subprocess.run")
def test_validate_success(mock_run, mock_timer, tmp_path):

    mock_timer.side_effect = [100, 105]

    output = tmp_path / "report.xlsx"
    output.write_text("dummy report")

    result = Mock()
    result.returncode = 0
    result.stdout = "Process completed"
    result.stderr = ""

    mock_run.return_value = result

    validator = P21Validator()

    response = validator.validate(
        tmp_path,
        output,
    )

    assert response["success"] is True
    assert response["return_code"] == 0
    assert response["report_created"] is True
    assert response["process_completed"] is True


# ======================================================
# TC20
# Report missing
# ======================================================

@patch("core.validator.time.perf_counter")
@patch("core.validator.subprocess.run")
@patch.object(P21Validator, "save_console_log")
def test_validate_report_not_created(
    mock_log,
    mock_run,
    mock_timer,
    tmp_path,
):

    mock_timer.side_effect = [100, 105]

    result = Mock()
    result.returncode = 0
    result.stdout = "Process completed"
    result.stderr = ""

    mock_run.return_value = result

    mock_log.return_value = tmp_path / "console.log"

    output = tmp_path / "missing.xlsx"

    validator = P21Validator()

    response = validator.validate(
        tmp_path,
        output,
    )

    assert response["success"] is False
    mock_log.assert_called_once()


# ======================================================
# TC21
# Process not completed
# ======================================================

@patch("core.validator.time.perf_counter")
@patch("core.validator.subprocess.run")
@patch.object(P21Validator, "save_console_log")
def test_validate_process_failed(
    mock_log,
    mock_run,
    mock_timer,
    tmp_path,
):

    mock_timer.side_effect = [100, 103]

    output = tmp_path / "report.xlsx"
    output.write_text("dummy")

    result = Mock()
    result.returncode = 0
    result.stdout = "Validation failed"
    result.stderr = ""

    mock_run.return_value = result

    mock_log.return_value = tmp_path / "console.log"

    validator = P21Validator()

    response = validator.validate(
        tmp_path,
        output,
    )

    assert response["success"] is False
    assert response["process_completed"] is False


# ======================================================
# TC22
# Timeout exception
# ======================================================

@patch("core.validator.time.perf_counter")
@patch("core.validator.subprocess.run")
@patch.object(P21Validator, "save_console_log")
def test_validate_timeout(
    mock_log,
    mock_run,
    mock_timer,
    tmp_path,
):

    mock_timer.side_effect = [100, 110]

    mock_run.side_effect = subprocess.TimeoutExpired(
        cmd="java",
        timeout=10,
    )

    mock_log.return_value = tmp_path / "timeout.log"

    validator = P21Validator()

    response = validator.validate(
        tmp_path,
        tmp_path / "report.xlsx",
        timeout=10,
    )

    assert response["success"] is False
    assert response["return_code"] == -1
    assert response["stderr"] == "Validation timed out."


# ======================================================
# TC23
# Unexpected exception
# ======================================================

@patch("core.validator.time.perf_counter")
@patch("core.validator.subprocess.run")
@patch.object(P21Validator, "save_console_log")
def test_validate_exception(
    mock_log,
    mock_run,
    mock_timer,
    tmp_path,
):

    mock_timer.side_effect = [100, 102]

    mock_run.side_effect = Exception("Java executable missing")

    mock_log.return_value = tmp_path / "error.log"

    validator = P21Validator()

    response = validator.validate(
        tmp_path,
        tmp_path / "report.xlsx",
    )

    assert response["success"] is False
    assert response["return_code"] == -1
    assert response["stderr"] == "Java executable missing"


# ======================================================
# TC24
# Verify report size calculation
# ======================================================

@patch("core.validator.time.perf_counter")
@patch("core.validator.subprocess.run")
def test_report_size(
    mock_run,
    mock_timer,
    tmp_path,
):

    mock_timer.side_effect = [100, 101]

    output = tmp_path / "report.xlsx"

    output.write_bytes(b"1234567890")

    result = Mock()

    result.returncode = 0
    result.stdout = "Process completed"
    result.stderr = ""

    mock_run.return_value = result

    validator = P21Validator()

    response = validator.validate(
        tmp_path,
        output,
    )

    assert response["report_size"] == 10