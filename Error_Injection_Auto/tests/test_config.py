"""
test_config.py

Unit tests for config.py
"""

from pathlib import Path

import config


# ==========================================================
# Execution Mode
# ==========================================================

def test_run_mode():

    assert config.RUN_MODE in (
        "single",
        "all",
    )


def test_single_batch():

    assert isinstance(
        config.SINGLE_BATCH,
        str,
    )

    assert config.SINGLE_BATCH != ""


# ==========================================================
# URLs
# ==========================================================

def test_injection_harness_url():

    assert isinstance(
        config.INJECTION_HARNESS_URL,
        str,
    )

    assert config.INJECTION_HARNESS_URL.startswith(
        "http"
    )


# ==========================================================
# Browser
# ==========================================================

def test_headless():

    assert isinstance(
        config.HEADLESS,
        bool,
    )


def test_page_load_timeout():

    assert config.PAGE_LOAD_TIMEOUT > 0


def test_element_timeout():

    assert config.ELEMENT_TIMEOUT > 0


def test_download_timeout():

    assert config.DOWNLOAD_TIMEOUT > 0


# ==========================================================
# Folder Paths
# ==========================================================

def test_data_folder():

    assert isinstance(
        config.DATA_FOLDER,
        Path,
    )


def test_static_folder():

    assert isinstance(
        config.STATIC_FOLDER,
        Path,
    )


def test_log_folder():

    assert isinstance(
        config.LOG_FOLDER,
        Path,
    )


# ==========================================================
# Workbook
# ==========================================================

def test_batch_workbook():

    assert isinstance(
        config.BATCH_WORKBOOK,
        Path,
    )

    assert config.BATCH_WORKBOOK.name.endswith(
        ".xlsx"
    )


def test_batch_sheet_name():

    assert isinstance(
        config.BATCH_SHEET_NAME,
        str,
    )

    assert config.BATCH_SHEET_NAME != ""


# ==========================================================
# Folder Names
# ==========================================================

def test_original_data_folder():

    assert config.ORIGINAL_DATA_FOLDER == "Original_Data"


def test_imputed_data_folder():

    assert config.IMPUTED_DATA_FOLDER == "imputed"


# ==========================================================
# Downloads
# ==========================================================

def test_imputed_zip_name():

    assert config.IMPUTED_ZIP_NAME.endswith(
        ".zip"
    )


# ==========================================================
# Logging
# ==========================================================

def test_log_max_size():

    assert config.LOG_MAX_SIZE_MB > 0


# ==========================================================
# Batch Failure
# ==========================================================

def test_continue_on_batch_failure():

    assert isinstance(
        config.CONTINUE_ON_BATCH_FAILURE,
        bool,
    )


# ==========================================================
# Retry
# ==========================================================

def test_max_retries():

    assert config.MAX_RETRIES >= 0


def test_retry_wait():

    assert config.RETRY_WAIT_SECONDS >= 0


# ==========================================================
# Waits
# ==========================================================

def test_wait_values():

    assert config.SHORT_WAIT < config.MEDIUM_WAIT
    assert config.MEDIUM_WAIT < config.LONG_WAIT


# ==========================================================
# Authentication
# ==========================================================

def test_username():

    assert isinstance(
        config.USERNAME,
        str,
    )


def test_password():

    assert isinstance(
        config.PASSWORD,
        str,
    )


# ==========================================================
# Email Notification
# ==========================================================

def test_email_notification():

    assert isinstance(
        config.ENABLE_EMAIL_NOTIFICATION,
        bool,
    )


# ==========================================================
# Paths Relationship
# ==========================================================

def test_batch_workbook_location():

    assert (
        config.BATCH_WORKBOOK.parent
        == config.STATIC_FOLDER
    )


# ==========================================================
# Timeout Relationship
# ==========================================================

def test_timeout_relationship():

    assert (
        config.PAGE_LOAD_TIMEOUT
        >= config.ELEMENT_TIMEOUT
    )

    assert (
        config.DOWNLOAD_TIMEOUT
        >= config.PAGE_LOAD_TIMEOUT
    )