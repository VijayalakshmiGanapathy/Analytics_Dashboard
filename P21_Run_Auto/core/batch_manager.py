"""
Batch Manager

Responsible for:
- Discovering batches
- Supporting Single / All execution
- Validating dirty folders
- Creating P21 Report folder
- Determining next Run ID
- Building output report path
"""

from pathlib import Path

from config import (
    RUN_MODE,
    SINGLE_BATCH,
    DATA_FOLDER,
    DIRTY_FOLDER,
    P21_REPORT_FOLDER,
    REPORT_PREFIX,
)


class BatchManager:

    def __init__(
        self,
        run_mode=None,
        batch=None,
    ):

        self.data_folder = DATA_FOLDER

        self.run_mode = (
            run_mode
            or RUN_MODE
        )

        self.single_batch = (
            batch
            or SINGLE_BATCH
        )

    # ======================================================
    # Batch Discovery
    # ======================================================

    def get_batches(self):

        if self.run_mode.lower() == "single":

            batch = self.data_folder / self.single_batch

            if not batch.exists():
                raise FileNotFoundError(
                    f"Batch not found : {batch}"
                )

            return [batch]

        batches = []

        for folder in sorted(self.data_folder.iterdir()):

            if folder.is_dir():
                batches.append(folder)

        return batches

    # ======================================================
    # Dirty Folder
    # ======================================================

    def get_dirty_folder(self, batch_folder: Path):

        dirty_folder = batch_folder / DIRTY_FOLDER

        if not dirty_folder.exists():

            raise FileNotFoundError(
                f"Dirty folder not found : {dirty_folder}"
            )

        csv_files = list(dirty_folder.glob("*.csv"))

        if not csv_files:

            raise FileNotFoundError(
                f"No CSV files found in {dirty_folder}"
            )

        return dirty_folder

    # ======================================================
    # P21 Report Folder
    # ======================================================

    def get_report_folder(self, batch_folder: Path):

        report_folder = batch_folder / P21_REPORT_FOLDER

        report_folder.mkdir(
            parents=True,
            exist_ok=True,
        )

        return report_folder

    # ======================================================
    # Next Run ID
    # ======================================================

    def get_next_run_id(self, report_folder: Path):

        run_numbers = []

        for file in report_folder.glob("*.xlsx"):

            stem = file.stem

            parts = stem.split("_")

            for part in parts:

                if part.upper().startswith("RUN"):

                    try:

                        number = int(
                            part[3:]
                        )

                        run_numbers.append(number)

                    except ValueError:
                        pass

        if not run_numbers:

            return "Run1"

        return f"Run{max(run_numbers)+1}"

    # ======================================================
    # Output Report Path
    # ======================================================

    def get_output_report_path(
        self,
        batch_folder: Path,
    ):

        report_folder = self.get_report_folder(
            batch_folder
        )

        run_id = self.get_next_run_id(
            report_folder
        )

        prefix = batch_folder.name[:3]

        filename = (
            f"{REPORT_PREFIX}_"
            f"{prefix}_"
            f"{run_id}.xlsx"
        )

        return (
            report_folder / filename,
            run_id,
        )

    # ======================================================
    # Batch Information
    # ======================================================

    def get_batch_info(self, batch_folder: Path):

        dirty_folder = self.get_dirty_folder(
            batch_folder
        )

        report_folder = self.get_report_folder(
            batch_folder
        )

        output_file, run_id = (
            self.get_output_report_path(
                batch_folder
            )
        )

        csv_files = sorted(
            dirty_folder.glob("*.csv")
        )

        return {

            "batch_name": batch_folder.name,

            "batch_folder": batch_folder,

            "dirty_folder": dirty_folder,

            "report_folder": report_folder,

            "output_file": output_file,

            "run_id": run_id,

            "csv_files": csv_files,

            "dataset_count": len(csv_files),
        }