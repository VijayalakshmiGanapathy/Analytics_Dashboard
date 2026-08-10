"""
test_injection_locators.py

Unit tests for locators.injection_locators
"""

from selenium.webdriver.common.by import By

from locators.injection_locators import InjectionLocators


# ==========================================================
# navigation_radio()
# ==========================================================

def test_navigation_radio_upload():

    locator = InjectionLocators.navigation_radio("Upload")

    assert locator == (
        By.XPATH,
        "//label[.//p[normalize-space()='Upload']]",
    )


def test_navigation_radio_run():

    locator = InjectionLocators.navigation_radio("Run")

    assert locator == (
        By.XPATH,
        "//label[.//p[normalize-space()='Run']]",
    )


def test_navigation_radio_audit():

    locator = InjectionLocators.navigation_radio("Audit")

    assert locator == (
        By.XPATH,
        "//label[.//p[normalize-space()='Audit']]",
    )


# ==========================================================
# Navigation Locators
# ==========================================================

def test_upload_radio_button():

    assert InjectionLocators.UPLOAD_RADIO_BUTTON == (
        By.XPATH,
        "//label[.//p[normalize-space()='Upload']]",
    )


def test_run_radio_button():

    assert InjectionLocators.RUN_RADIO_BUTTON == (
        By.XPATH,
        "//label[.//p[normalize-space()='Run']]",
    )


def test_audit_radio_button():

    assert InjectionLocators.AUDIT_RADIO_BUTTON == (
        By.XPATH,
        "//label[.//p[normalize-space()='Audit']]",
    )


# ==========================================================
# Upload Locators
# ==========================================================

def test_file_upload_input():

    assert InjectionLocators.FILE_UPLOAD_INPUT == (
        By.XPATH,
        "//input[@type='file']",
    )


# ==========================================================
# Rule Selection Locators
# ==========================================================

def test_rule_search_box():

    assert InjectionLocators.RULE_SEARCH_BOX == (
        By.XPATH,
        "//input[@placeholder='Rule ID or message…']",
    )


def test_select_filtered_button():

    assert InjectionLocators.SELECT_FILTERED_BUTTON == (
        By.XPATH,
        "//button[.//p[contains(normalize-space(),'Select filtered')]]",
    )


# ==========================================================
# Run Locator
# ==========================================================

def test_run_injection_button():

    locator = InjectionLocators.RUN_INJECTION_BUTTON

    assert locator[0] == By.XPATH

    assert "run injection" in locator[1].lower()


# ==========================================================
# Results Locators
# ==========================================================

def test_download_manifest_button():

    locator = InjectionLocators.DOWNLOAD_MANIFEST_BUTTON

    assert locator[0] == By.XPATH

    assert "download manifest" in locator[1].lower()


def test_download_imputed_dataset_button():

    locator = InjectionLocators.DOWNLOAD_IMPUTED_DATASET_BUTTON

    assert locator[0] == By.XPATH

    assert "download imputed dataset csv" in locator[1].lower()


# ==========================================================
# Table Locators
# ==========================================================

def test_dataframe():

    assert InjectionLocators.DATAFRAME == (
        By.CSS_SELECTOR,
        "div[data-testid='stDataFrame']",
    )


def test_download_csv_button():

    assert InjectionLocators.DOWNLOAD_CSV_BUTTON == (
        By.XPATH,
        "//button[@aria-label='Download as CSV']",
    )


# ==========================================================
# Locator Types
# ==========================================================

def test_all_locators_are_tuples():

    locators = [

        InjectionLocators.UPLOAD_RADIO_BUTTON,
        InjectionLocators.RUN_RADIO_BUTTON,
        InjectionLocators.AUDIT_RADIO_BUTTON,
        InjectionLocators.FILE_UPLOAD_INPUT,
        InjectionLocators.RULE_SEARCH_BOX,
        InjectionLocators.SELECT_FILTERED_BUTTON,
        InjectionLocators.RUN_INJECTION_BUTTON,
        InjectionLocators.DOWNLOAD_MANIFEST_BUTTON,
        InjectionLocators.DOWNLOAD_IMPUTED_DATASET_BUTTON,
        InjectionLocators.DATAFRAME,
        InjectionLocators.DOWNLOAD_CSV_BUTTON,

    ]

    for locator in locators:

        assert isinstance(locator, tuple)

        assert len(locator) == 2

        assert locator[0] in (
            By.XPATH,
            By.CSS_SELECTOR,
            By.ID,
            By.NAME,
            By.CLASS_NAME,
            By.TAG_NAME,
            By.LINK_TEXT,
            By.PARTIAL_LINK_TEXT,
        )