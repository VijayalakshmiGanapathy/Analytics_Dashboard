"""
downloader.py

Handles Trial Generator dataset download, extraction
and cleanup.
"""

import shutil
import time
import zipfile
from pathlib import Path

from core.logger import (
    info,
    success,
)


class Downloader:

    # ==========================================================
    # Wait for ZIP Download
    # ==========================================================

    def wait_for_download(
        self,
        batch_folder: Path,
        timeout=180,
    ):

        info("Waiting for dataset download...")

        start = time.time()

        while time.time() - start < timeout:

            # Ignore partially downloaded files
            partial = list(batch_folder.glob("*.crdownload"))

            if partial:

                time.sleep(1)

                continue

            zip_files = list(
                batch_folder.glob("*.zip")
            )

            if zip_files:

                success(
                    f"Download Completed : {zip_files[0].name}"
                )

                return zip_files[0]

            time.sleep(1)

        raise TimeoutError(
            "Dataset download timed out."
        )

    # ==========================================================
    # Rename ZIP
    # ==========================================================

    def rename_download(
        self,
        zip_file: Path,
        batch_name: str,
    ):

        renamed = (
            zip_file.parent /
            f"trialgen_{batch_name}.zip"
        )

        if renamed.exists():

            renamed.unlink()

        shutil.move(
            zip_file,
            renamed,
        )

        success(
            f"ZIP Renamed : {renamed.name}"
        )

        return renamed

    # ==========================================================
    # Extract ZIP
    # ==========================================================

    def extract(
        self,
        zip_file: Path,
        output_folder: Path,
    ):

        info("Extracting Dataset...")

        # Clear old datasets

        for file in output_folder.glob("*"):

            if file.is_file():

                file.unlink()

            else:

                shutil.rmtree(file)

        with zipfile.ZipFile(
            zip_file,
            "r",
        ) as archive:

            archive.extractall(
                output_folder
            )

        success(
            "Dataset Extracted"
        )

    # ==========================================================
    # Verify Extraction
    # ==========================================================

    def verify(
        self,
        output_folder: Path,
    ):

        csv_files = list(
            output_folder.glob("*.csv")
        )

        if not csv_files:

            raise Exception(
                "No CSV files found after extraction."
            )

        success(
            f"{len(csv_files)} CSV files extracted."
        )

        return csv_files

    # ==========================================================
    # Delete ZIP
    # ==========================================================

    def cleanup(
        self,
        zip_file: Path,
    ):

        if zip_file.exists():

            zip_file.unlink()

            success(
                "ZIP Deleted"
            )

    # ==========================================================
    # Complete Workflow
    # ==========================================================

    def process(
        self,
        batch_folder: Path,
        original_data_folder: Path,
        batch_name: str,
    ):

        zip_file = self.wait_for_download(
            batch_folder,
        )

        zip_file = self.rename_download(
            zip_file,
            batch_name,
        )

        self.extract(
            zip_file,
            original_data_folder,
        )

        csv_files = self.verify(
            original_data_folder,
        )

        self.cleanup(
            zip_file,
        )

        return csv_files