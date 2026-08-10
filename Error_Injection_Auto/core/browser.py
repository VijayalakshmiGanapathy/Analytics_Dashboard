"""
browser.py

Creates and manages the Selenium Chrome browser.
"""

from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from config import (
    HEADLESS,
    PAGE_LOAD_TIMEOUT,
)


class Browser:

    def __init__(
        self,
        download_folder: Path,
    ):

        self.download_folder = Path(download_folder)

        self.download_folder.mkdir(
            parents=True,
            exist_ok=True,
        )

    # ==========================================================
    # Create Chrome Driver
    # ==========================================================

    def get_driver(self):

        options = Options()

        if HEADLESS:

            options.add_argument("--headless=new")

        options.add_argument("--start-maximized")

        options.add_argument("--disable-notifications")

        options.add_argument("--disable-popup-blocking")

        options.add_argument("--disable-infobars")

        options.add_argument("--disable-dev-shm-usage")

        options.add_argument("--no-sandbox")

        options.add_argument("--allow-running-insecure-content")

        options.add_argument(
            "--unsafely-treat-insecure-origin-as-secure=http://103.189.89.119:8089"
        )

        options.add_argument("--disable-web-security")

        prefs = {

            "download.default_directory":
                str(self.download_folder.resolve()),

            "download.prompt_for_download":
                False,

            "download.directory_upgrade":
                True,

            "profile.default_content_settings.popups":
                0,

            "safebrowsing.enabled":
                True,

            "safebrowsing.disable_download_protection":
                True,

            "download.extensions_to_open": "",

        }

        options.add_experimental_option(
            "prefs",
            prefs,
        )

        driver = webdriver.Chrome(
            options=options,
        )

        driver.execute_cdp_cmd(
            "Page.setDownloadBehavior",
            {
                "behavior": "allow",
                "downloadPath": str(
                    self.download_folder.resolve()
                ),
            },
        )

        driver.execute_cdp_cmd(
            "Browser.setDownloadBehavior",
            {
                "behavior": "allow",
                "downloadPath": str(
                    self.download_folder.resolve()
                ),
                "eventsEnabled": True,
            },
        )

        driver.set_page_load_timeout(
            PAGE_LOAD_TIMEOUT,
        )

        driver.maximize_window()

        return driver

    # ==========================================================
    # Close Driver
    # ==========================================================

    @staticmethod
    def close_driver(driver):

        if driver:

            driver.quit()