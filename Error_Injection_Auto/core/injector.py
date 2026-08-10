"""
injector.py

Handles the SDTM Error Injection Harness automation.
"""

import time
from pathlib import Path

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import (
    INJECTION_HARNESS_URL,
)

from core.logger import (
    info,
    success,
)

from locators.injection_locators import (
    InjectionLocators,
)


class Injector:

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

            EC.visibility_of_element_located(
                locator
            )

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

            EC.element_to_be_clickable(
                locator
            )

        )

    def present(
        self,
        locator,
        timeout=30,
    ):

        return WebDriverWait(
            self.driver,
            timeout,
        ).until(

            EC.presence_of_element_located(
                locator
            )

        )

    # ==========================================================
    # Open Harness
    # ==========================================================

    def open(self):

        info(
            "Opening SDTM Error Injection Harness..."
        )

        self.driver.get(
            INJECTION_HARNESS_URL
        )

        self.driver.maximize_window()

        success(
            "SDTM Error Injection Harness Opened"
        )

    # ==========================================================
    # Upload Page
    # ==========================================================

    def open_upload_page(self):

        info(
            "Opening Upload Page..."
        )

        button = self.clickable(
            InjectionLocators.UPLOAD_RADIO_BUTTON
        )

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            button,
        )

        self.driver.execute_script(
            "arguments[0].click();",
            button,
        )

        success(
            "Upload Page Opened"
        )

    # ==========================================================
    # Upload Dataset
    # ==========================================================

    def upload_original_data(
        self,
        original_data_folder: Path,
    ):

        info(
            "Uploading Original Dataset..."
        )

        csv_files = sorted(
            original_data_folder.glob(
                "*.csv"
            )
        )

        if not csv_files:

            raise FileNotFoundError(
                f"No CSV files found in {original_data_folder}"
            )

        file_paths = "\n".join(
            str(file.resolve())
            for file in csv_files
        )

        upload = self.present(
            InjectionLocators.FILE_UPLOAD_INPUT
        )

        upload.send_keys(file_paths)

        success(f"{len(csv_files)} CSV files uploaded.")

        WebDriverWait(
            self.driver,
            60
        ).until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "//button[@aria-label='Add files']"
                )
            )
        )

        success("Dataset upload completed.")

    # ==========================================================
    # Search Rule
    # ==========================================================

    def search_rule(
        self,
        rule_id,
    ):

        search_box = self.visible(
            InjectionLocators.RULE_SEARCH_BOX
        )

        search_box.send_keys(
            Keys.CONTROL,
            "a",
        )

        search_box.send_keys(
            Keys.DELETE,
        )

        search_box.send_keys(
            rule_id,
        )

        search_box.send_keys(
            Keys.ENTER,
        )

        success(
            f"Rule Searched : {rule_id}"
        )

    # ==========================================================
    # Select Filtered
    # ==========================================================

    def click_select_filtered(
        self,
    ):

        try:

            button = self.clickable(
                InjectionLocators.SELECT_FILTERED_BUTTON,
                timeout=5,
            )

            self.driver.execute_script(
                "arguments[0].scrollIntoView({block:'center'});",
                button,
            )

            self.driver.execute_script(
                "arguments[0].click();",
                button,
            )

            return True

        except Exception:

            return False

    # ==========================================================
    # Select Single Rule
    # ==========================================================

    def select_rule(
        self,
        rule_id,
    ):

        self.search_rule(
            rule_id,
        )

        selected = self.click_select_filtered()

        if selected:

            success(
                f"Rule Selected : {rule_id}"
            )

        return selected

    # ==========================================================
    # Select All Rules
    # ==========================================================

    def select_rules(
        self,
        rule_ids,
    ):

        info(
            f"Selecting {len(rule_ids)} Rule(s)..."
        )

        selected = 0

        missing = []

        for rule_id in rule_ids:

            if self.select_rule(
                rule_id,
            ):

                selected += 1

            else:

                missing.append(
                    rule_id,
                )

        success(
            f"Rules Selected : {selected}"
        )

        if missing:

            info(
                "Missing Rule IDs:"
            )

            for rule in missing:

                info(
                    f"    {rule}"
                )

        return {

            "selected": selected,

            "missing": missing,

        }

    # ==========================================================
    # Navigate
    # ==========================================================

    def navigate(
        self,
        page_name,
    ):

        info(
            f"Opening {page_name} Page..."
        )

        button = self.clickable(
            InjectionLocators.navigation_radio(
                page_name
            )
        )

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            button,
        )

        self.driver.execute_script(
            "arguments[0].click();",
            button,
        )

        success(
            f"{page_name} Page Opened"
        )

    # ==========================================================
    # Run Page
    # ==========================================================

    def open_run_page(self):

        self.navigate(
            "Run",
        )

    # ==========================================================
    # Run Injection
    # ==========================================================

    def run_injection(self):

        info("Running Error Injection...")

        button = WebDriverWait(
            self.driver,
            60,
        ).until(
            EC.element_to_be_clickable(
                InjectionLocators.RUN_INJECTION_BUTTON
            )
        )

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            button,
        )

        time.sleep(1)

        self.driver.execute_script(
            "arguments[0].click();",
            button,
        )

        success("Error Injection Started")
        
    # ==========================================================
    # Wait for Results
    # ==========================================================

    def wait_for_results(self):

        info(
            "Waiting for Injection to Complete..."
        )

        self.clickable(
            InjectionLocators.DOWNLOAD_IMPUTED_DATASET_BUTTON,
            timeout=300,
        )

        success(
            "Injection Completed"
        )

    # ==========================================================
    # Results Page
    # ==========================================================

    def open_audit_page(self):

        info(
            "Opening Audit Page..."
        )

        button = self.clickable(
            InjectionLocators.AUDIT_RADIO_BUTTON
        )

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            button,
        )

        self.driver.execute_script(
            "arguments[0].click();",
            button,
        )

        time.sleep(2)

        self.driver.execute_script(
            "window.scrollTo(0,0);"
        )

        time.sleep(1)

        success(
            "Audit Page Opened"
        )

    # ==========================================================
    # Hover Table
    # ==========================================================

    def hover_table(
        self,
        locator,
    ):

        table = self.visible(
            locator
        )

        ActionChains(
            self.driver
        ).move_to_element(
            table
        ).perform()

        time.sleep(1)

    # ==========================================================
    # Scroll, Hover and Download Visible Table
    # ==========================================================

    def download_visible_table_csv(self):

        table = self.visible(
            InjectionLocators.DATAFRAME,
            timeout=30,
        )

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            table,
        )

        time.sleep(1)

        ActionChains(
            self.driver
        ).move_to_element(
            table
        ).pause(
            1
        ).perform()

        button = WebDriverWait(
            self.driver,
            10,
        ).until(
            EC.element_to_be_clickable(
                InjectionLocators.DOWNLOAD_CSV_BUTTON
            )
        )

        self.driver.execute_script(
            "arguments[0].click();",
            button,
        )

        time.sleep(2)


    # ==========================================================
    # Download Manifest
    # ==========================================================

    def download_manifest(self):

        info(
            "Downloading manifest.json..."
        )

        button = self.clickable(
            InjectionLocators.DOWNLOAD_MANIFEST_BUTTON
        )

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            button,
        )

        self.driver.execute_script(
            "arguments[0].click();",
            button,
        )

        success(
            "Manifest Download Started"
        )

    # ==========================================================
    # Download Imputed Dataset
    # ==========================================================

    def download_imputed_dataset(self):

        info(
            "Downloading Imputed Dataset..."
        )

        button = self.clickable(
            InjectionLocators.DOWNLOAD_IMPUTED_DATASET_BUTTON
        )

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            button,
        )

        self.driver.execute_script(
            "arguments[0].click();",
            button,
        )

        success(
            "Imputed Dataset Download Started"
        )


    # ==========================================================
    # Download Summary Report
    # ==========================================================

    def download_summary_report(self):

        info(
            "Downloading Summary Report..."
        )

        self.download_visible_table_csv()

        success(
            "Summary Report Download Started"
        )

    # ==========================================================
    # Download Audit Report
    # ==========================================================

    def download_audit_report(self):

        info(
            "Downloading Audit Report..."
        )

        self.download_visible_table_csv()

        success(
            "Audit Report Download Started"
        )

    # ==========================================================
    # Complete Workflow
    # ==========================================================

    def run(
        self,
        batch_name,
        original_data_folder: Path,
        rule_ids,
        downloader,
        batch_info,
    ):
        

        # ------------------------------------------
        # Metric Logger
        # ------------------------------------------

        if self.monitor:

            self.monitor.capture(
                batch=batch_name,
                step="Before Error Injection",
            )

        # ------------------------------------------
        # Upload
        # ------------------------------------------

        self.open()

        self.open_upload_page()

        self.upload_original_data(
            original_data_folder,
        )

        # ------------------------------------------
        # Rule Selection
        # ------------------------------------------

        selection = self.select_rules(
            rule_ids,
        )

        # ------------------------------------------
        # Metric Logger
        # ------------------------------------------

        if self.monitor:

            self.monitor.capture(
                batch=batch_name,
                step="After Rule Selection",
            )

        # ------------------------------------------
        # Run Injection
        # ------------------------------------------

        self.open_run_page()

        self.run_injection()

        # ------------------------------------------
        # Metric Logger
        # ------------------------------------------    

        if self.monitor:

            self.monitor.capture(
                batch=batch_name,
                step="Run Injection Started",
            )

        self.wait_for_results()

        # ------------------------------------------
        # Manifest
        # ------------------------------------------

        self.download_manifest()

        downloader.process_manifest(
            batch_folder=batch_info["batch_folder"],
        )

        # ------------------------------------------
        # Imputed Dataset
        # ------------------------------------------

        self.download_imputed_dataset()

        downloader.process_imputed_dataset(
            batch_folder=batch_info["batch_folder"],
        )

        # ------------------------------------------
        # Summary Report
        # ------------------------------------------

        self.download_summary_report()

        downloader.process_summary_report(
            batch_folder=batch_info["batch_folder"],
        )

        # ------------------------------------------
        # Audit Report
        # ------------------------------------------

        self.open_audit_page()

        self.download_audit_report()

        downloader.process_audit_report(
            batch_folder=batch_info["batch_folder"],
        )

        # ------------------------------------------
        # Metric Logger
        # ------------------------------------------    

        if self.monitor:

            self.monitor.capture(
                batch=batch_name,
                step="After Downloads",
            )

        return {

            "selected_rules":
                selection["selected"],

            "missing_rules":
                selection["missing"],

        }