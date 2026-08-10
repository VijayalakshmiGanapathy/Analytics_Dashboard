"""
injection_locators.py

Locators for the SDTM Error Injection Harness.
"""

from selenium.webdriver.common.by import By


class InjectionLocators:

    # ==========================================================
    # Navigation
    # ==========================================================

    @staticmethod
    def navigation_radio(page_name):

        return (
            By.XPATH,
            f"//label[.//p[normalize-space()='{page_name}']]",
        )

    UPLOAD_RADIO_BUTTON = navigation_radio("Upload")

    RUN_RADIO_BUTTON = navigation_radio("Run")

    AUDIT_RADIO_BUTTON = navigation_radio("Audit")

    # ==========================================================
    # Upload
    # ==========================================================

    FILE_UPLOAD_INPUT = (
        By.XPATH,
        "//input[@type='file']",
    )

    # ==========================================================
    # Rule Selection
    # ==========================================================

    RULE_SEARCH_BOX = (
        By.XPATH,
        "//input[@placeholder='Rule ID or message…']",
    )

    SELECT_FILTERED_BUTTON = (
        By.XPATH,
        "//button[.//p[contains(normalize-space(),'Select filtered')]]",
    )

    # ==========================================================
    # Run
    # ==========================================================

    RUN_INJECTION_BUTTON = (
        By.XPATH,
        "//button[@data-testid='stBaseButton-primary' and .//p[contains(translate(normalize-space(.),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'run injection')]]",
    )
    # ==========================================================
    # Results
    # ==========================================================

    DOWNLOAD_MANIFEST_BUTTON = (
        By.XPATH,
        "//button[@data-testid='stBaseButton-secondary' and .//p[contains(translate(normalize-space(.),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'download manifest')]]",
    )

    DOWNLOAD_IMPUTED_DATASET_BUTTON = (
        By.XPATH,
        "//button[@data-testid='stBaseButton-secondary' and .//p[contains(translate(normalize-space(.),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'download imputed dataset csv')]]",
    )

    # ==========================================================
    # Audit
    # ==========================================================

    AUDIT_RADIO_BUTTON = (
        By.XPATH,
        "//label[.//p[normalize-space()='Audit']]",
    )

# ==========================================================
# Tables
# ==========================================================

    DATAFRAME = (
        By.CSS_SELECTOR,
        "div[data-testid='stDataFrame']",
    )

    DOWNLOAD_CSV_BUTTON = (
        By.XPATH,
        "//button[@aria-label='Download as CSV']",
    )