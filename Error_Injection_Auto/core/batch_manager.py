"""
batch_manager.py

Reads batch information from the working rules workbook and
prepares the folder structure for Error Injection automation.
"""

from pathlib import Path

import pandas as pd

from config import (
    DATA_FOLDER,
    BATCH_WORKBOOK,
    BATCH_SHEET_NAME,
    RUN_MODE,
    SINGLE_BATCH,
    ORIGINAL_DATA_FOLDER,
    IMPUTED_DATA_FOLDER,
    # SUMMARY_REPORT_FOLDER,
    # AUDIT_REPORT_FOLDER,
    # LOG_FOLDER_NAME,
)


class BatchManager:

    def __init__(
        self,
        run_mode=None,
        batch=None,
    ):

        self.df = pd.read_excel(
            BATCH_WORKBOOK,
            sheet_name=BATCH_SHEET_NAME,
        )

        self.df.columns = (
            self.df.columns
            .str.strip()
        )

        self.run_mode = (
            run_mode
            or RUN_MODE
        )

        self.single_batch = (
            batch
            or SINGLE_BATCH
        )

    # ==========================================================
    # Get Batch List
    # ==========================================================

    def get_batches(self):

        batches = (

            self.df["Batch"]

            .dropna()

            .astype(str)

            .str.strip()

            .unique()

            .tolist()

        )

        if self.run_mode.lower() == "single":

            if self.single_batch not in batches:

                raise ValueError(
                    f"Batch '{self.single_batch}' not found."
                )

            return [self.single_batch]

        return sorted(batches)

    # ==========================================================
    # Get Batch Information
    # ==========================================================

    def get_batch_info(
        self,
        batch_name,
    ):

        batch_df = self.df[

            self.df["Batch"]

            .astype(str)

            .str.strip()

            == batch_name

        ]

        if batch_df.empty:

            raise ValueError(
                f"Batch '{batch_name}' not found."
            )

        host_generator_key = (

            batch_df[
                "Host Generator Key"
            ]

            .iloc[0]

        )

        rule_ids = (

            batch_df["Rule ID"]

            .dropna()

            .astype(str)

            .str.strip()

            .str.upper()

            .unique()

            .tolist()

        )

        batch_folder = (
            DATA_FOLDER /
            batch_name
        )

        original_data = (
            batch_folder /
            ORIGINAL_DATA_FOLDER
        )

        imputed_data = (
            batch_folder /
            IMPUTED_DATA_FOLDER
        )

        # summary_report = (
        #     batch_folder /
        #     SUMMARY_REPORT_FOLDER
        # )

        # audit_report = (
        #     batch_folder /
        #     AUDIT_REPORT_FOLDER
        # )

        # log_folder = (
        #     batch_folder /
        #     LOG_FOLDER_NAME
        # )

        # ------------------------------------------------------
        # Create Folder Structure
        # ------------------------------------------------------

        for folder in [

            batch_folder,

            original_data,

            imputed_data,

            # summary_report,

            # audit_report,

            # log_folder,

        ]:

            folder.mkdir(
                parents=True,
                exist_ok=True,
            )

        return {

            "batch_name": batch_name,

            "batch_folder": batch_folder,

            "original_data": original_data,

            "imputed_data": imputed_data,

            # "summary_report": summary_report,

            # "audit_report": audit_report,

            # "log_folder": log_folder,

            "host_generator_key": host_generator_key,

            "rule_ids": rule_ids,

            "rule_count": len(rule_ids),

            "csv_files": sorted(
                original_data.glob("*.csv")
            ),

        }