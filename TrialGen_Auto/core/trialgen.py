"""
trialgen.py

Handles Trial Generator automation.
"""

import time

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import (
    TRIALGEN_URL,
)

from core.logger import (
    info,
    success,
)

from locators.trialgen_locators import TrialGenLocators


class TrialGen:

    def __init__(
        self,
        driver,
        monitor=None,
    ):

        self.driver = driver

        self.monitor = monitor

    # ==========================================================
    # Wait Helpers
    # ==========================================================

    def visible(
        self,
        locator,
        timeout=30,
    ):

        return WebDriverWait(
            self.driver,
            timeout,
        ).until(
            EC.visibility_of_element_located(locator)
        )

    def clickable(
        self,
        locator,
        timeout=30,
    ):

        return WebDriverWait(
            self.driver,
            timeout,
        ).until(
            EC.element_to_be_clickable(locator)
        )

    # ==========================================================
    # Home
    # ==========================================================

    def open(self):

        info("Opening Trial Generator...")

        self.driver.get(
            TRIALGEN_URL
        )

        success("Trial Generator Opened")

    # ==========================================================
    # Clinical Study Page
    # ==========================================================

    def open_clinical_study(self):

        info("Opening Clinical Study Data...")

        card = self.clickable(
            TrialGenLocators.CLINICAL_STUDY_CARD
        )

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            card,
        )

        card.click()

        WebDriverWait(
            self.driver,
            30,
        ).until(
            EC.url_contains(
                "/generate/sdtm"
            )
        )

        success("Clinical Study Opened")

    # ==========================================================
    # Protocol
    # ==========================================================

    def select_protocol(
        self,
        protocol,
    ):

        info(
            f"Selecting Protocol : {protocol}"
        )

        search = self.visible(
            TrialGenLocators.SEARCH_BOX
        )

        search.click()

        search.send_keys(
            Keys.CONTROL,
            "a",
        )

        search.send_keys(
            Keys.DELETE,
        )

        search.send_keys(
            protocol
        )

        option = WebDriverWait(
            self.driver,
            30,
        ).until(

            EC.element_to_be_clickable(

                (
                    By.XPATH,
                    f"//span[contains(text(),'{protocol}')]",
                )

            )

        )

        option.click()

        success(
            "Protocol Selected"
        )

    # ==========================================================
    # Subject Count
    # ==========================================================

    def set_subject_count(
        self,
        count,
    ):

        info(
            f"Subject Count : {count}"
        )

        textbox = self.visible(
            TrialGenLocators.SUBJECT_COUNT
        )

        self.driver.execute_script(
            """
            const input = arguments[0];
            const value = arguments[1];

            const setter =
                Object.getOwnPropertyDescriptor(
                    window.HTMLInputElement.prototype,
                    'value'
                ).set;

            setter.call(
                input,
                value,
            );

            input.dispatchEvent(
                new Event(
                    'input',
                    {bubbles:true}
                )
            );

            input.dispatchEvent(
                new Event(
                    'change',
                    {bubbles:true}
                )
            );
            """,
            textbox,
            str(count),
        )

        success(
            "Subject Count Updated"
        )

    # ==========================================================
    # Generate Dataset
    # ==========================================================

    def generate_dataset(self):

        info(
            "Generating Dataset..."
        )

        button = self.clickable(
            TrialGenLocators.GENERATE_BUTTON
        )

        self.driver.execute_script(
            "arguments[0].click();",
            button,
        )

        success(
            "Generation Started"
        )

    # ==========================================================
    # Results
    # ==========================================================

    def open_results(self):

        info(
            "Opening Results..."
        )

        button = self.clickable(
            TrialGenLocators.VIEW_RESULTS_BUTTON,
            timeout=300,
        )

        self.driver.execute_script(
            "arguments[0].click();",
            button,
        )

        success(
            "Results Opened"
        )

    # ==========================================================
    # Download
    # ==========================================================

    def download_dataset(self):

        info(
            "Downloading Dataset..."
        )

        button = self.clickable(
            TrialGenLocators.DOWNLOAD_COMPLETE_DATASET_BUTTON
        )

        self.driver.execute_script(
            "arguments[0].click();",
            button,
        )

        success(
            "Download Started"
        )

    # ==========================================================
    # Complete Workflow
    # ==========================================================

    def run(
        self,
        batch_name,
        protocol,
        subject_count,
    ):
        
        if self.monitor:

            self.monitor.capture(
                batch=batch_name,
                step="Before TrialGen",
            )

        self.open()

        self.open_clinical_study()

        self.select_protocol(
            protocol,
        )

        self.set_subject_count(
            subject_count,
        )

        self.generate_dataset()

        time.sleep(15)

        if self.monitor:

            self.monitor.capture(
                batch=batch_name,
                step="During Study Generation",
            )

        self.open_results()
        
        self.download_dataset()

        time.sleep(2)

        if self.monitor:

            self.monitor.capture(
                batch=batch_name,
                step="After ZIP Export",
            )