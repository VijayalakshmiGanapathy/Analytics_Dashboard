"""
VR3 Batch Manager
"""

from pathlib import Path

import pandas as pd

from config import (
    APPROACH,
    BATCHES_FOLDER,
    WORKING_RULE_BATCHES,
    RUN_MODE,
    SINGLE_BATCH,
    BATCH_SHEET,
    MANUAL_BATCH_SHEET,
    IMPUTED_BATCH_SHEET,
)

class BatchManager:

    # ==========================================================
    # Constructor
    # ==========================================================

    def __init__(self):

        self.batch_folder = Path(
            BATCHES_FOLDER
        )

        self.workbook = Path(
            WORKING_RULE_BATCHES
        )

        self.run_mode = RUN_MODE.lower()

        self.single_batch = SINGLE_BATCH

    # ==========================================================
    # Get Sheet Name
    # ==========================================================

    def get_sheet_name(self):

        if APPROACH == 1:

            return BATCH_SHEET

        if APPROACH == 2:

            return MANUAL_BATCH_SHEET

        if APPROACH == 3:

            return IMPUTED_BATCH_SHEET

        raise ValueError(
            f"Invalid APPROACH : {APPROACH}"
        )

    # ==========================================================
    # Get Batches
    # ==========================================================

    def get_batches(self):

        if not self.workbook.exists():

            raise FileNotFoundError(
                f"Workbook not found:\n"
                f"{self.workbook}"
            )

        df = pd.read_excel(
            self.workbook,
            sheet_name=self.get_sheet_name(),
        )

        batches = sorted(

            df["Batch"].dropna().unique().tolist()

        )

        if self.run_mode == "single":

            self.validate_single_batch(
                batches
            )

            batches = [
                self.single_batch
            ]

        elif self.run_mode != "all":

            raise ValueError(
                f"Invalid RUN_MODE : {self.run_mode}"
            )

        if APPROACH in [2, 3]:

            self.validate_batch_folders(
                batches
            )

        return batches

    # ==========================================================
    # Validate Single Batch
    # ==========================================================

    def validate_single_batch(
        self,
        batches,
    ):

        if self.single_batch not in batches:

            raise ValueError(
                f"Batch '{self.single_batch}' not found in Excel."
            )

    # ==========================================================
    # Validate Batch Folders
    # ==========================================================

    def validate_batch_folders(
        self,
        batches,
    ):

        for batch in batches:

            folder = (
                self.batch_folder /
                batch
            )

            if not folder.exists():

                raise FileNotFoundError(
                    f"Batch folder not found:\n{folder}"
                )

    # ==========================================================
    # Get Batch Names
    # ==========================================================

    def get_batch_names(self):

        return self.get_batches()

    # ==========================================================
    # Get Batch Count
    # ==========================================================

    def get_batch_count(self):

        return len(
            self.get_batches()
        )

    # ==========================================================
    # Get Batch Folder
    # ==========================================================

    def get_batch_folder(
        self,
        batch,
    ):

        return (
            self.batch_folder /
            batch
        )