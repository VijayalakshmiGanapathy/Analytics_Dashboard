"""
downloader.py

Handles all downloaded files from the SDTM Error Injection Harness.
"""

import shutil
import time
import zipfile
from pathlib import Path

from config import (
    IMPUTED_ZIP_NAME,
)

from core.logger import (
    info,
    success,
)


class Downloader:

    # ==========================================================
    # Batch Prefix
    # ==========================================================

    def get_batch_prefix(
        self,
        batch_folder: Path,
    ):

        return batch_folder.name[:3]

    # ==========================================================
    # Wait for Download
    # ==========================================================

    def wait_for_file(
        self,
        folder: Path,
        pattern: str,
        timeout=180,
    ):

        start = time.time()

        while time.time() - start < timeout:

            # Ignore Chrome partial downloads
            if list(folder.glob("*.crdownload")):
                time.sleep(1)
                continue

            files = list(folder.glob(pattern))

            if files:

                # Return newest matching file
                files.sort(
                    key=lambda f: f.stat().st_mtime,
                    reverse=True,
                )

                # Ensure download has finished writing
                try:
                    size1 = files[0].stat().st_size
                    time.sleep(1)
                    size2 = files[0].stat().st_size

                    if size1 == size2:
                        return files[0]

                except FileNotFoundError:
                    pass

            time.sleep(1)

        raise TimeoutError(
            f"Timed out waiting for {pattern} in {folder}"
    )

    # ==========================================================
    # Manifest
    # ==========================================================

    def process_manifest(
        self,
        batch_folder: Path,
    ):

        info(
            "Saving Manifest..."
        )

        prefix = self.get_batch_prefix(
            batch_folder
        )

        manifest = self.wait_for_file(
            batch_folder,
            "*.json",
        )

        destination = (
            batch_folder /
            f"manifest_{prefix}.json"
        )

        if manifest.resolve() != destination.resolve():

            if destination.exists():

                destination.unlink()

            shutil.move(
                manifest,
                destination,
            )

        success(
            "Manifest Saved"
        )

    # ==========================================================
    # Imputed Dataset
    # ==========================================================

    def process_imputed_dataset(
        self,
        batch_folder: Path,
    ):

        info(
            "Processing Imputed Dataset..."
        )

        zip_file = self.wait_for_file(
            batch_folder,
            "*.zip",
        )

        renamed = (
            batch_folder /
            IMPUTED_ZIP_NAME
        )

        if renamed.exists():

            renamed.unlink()

        shutil.move(
            zip_file,
            renamed,
        )

        with zipfile.ZipFile(
            renamed,
            "r",
        ) as archive:

            archive.extractall(
                batch_folder
            )

        renamed.unlink()

        success(
            "Imputed datasets extracted."
        )

    # ==========================================================
    # Summary Report
    # ==========================================================

    def process_summary_report(
        self,
        batch_folder: Path,
    ):

        info(
            "Saving Summary Report..."
        )

        report = self.wait_for_file(
            batch_folder,
            "*export.csv",
        )

        prefix = self.get_batch_prefix(
            batch_folder
        )

        destination = (
            batch_folder /
            f"export_summary_{prefix}.csv"
        )

        if destination.exists():

            destination.unlink()

        shutil.move(
            report,
            destination,
        )

        success(
            "Summary Report Saved"
        )

    # ==========================================================
    # Audit Report
    # ==========================================================

    def process_audit_report(
        self,
        batch_folder: Path,
    ):

        info(
            "Saving Audit Report..."
        )

        report = self.wait_for_file(
            batch_folder,
            "*export.csv",
        )

        prefix = self.get_batch_prefix(
            batch_folder
        )

        destination = (
            batch_folder /
            f"export_audit_report_{prefix}.csv"
        )

        if destination.exists():

            destination.unlink()

        shutil.move(
            report,
            destination,
        )

        success(
            "Audit Report Saved"
        )