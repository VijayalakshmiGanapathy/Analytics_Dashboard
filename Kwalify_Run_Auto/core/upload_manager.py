"""
Upload manager.
"""

import csv
from datetime import datetime

from config.constants import STUDY_BASE_URL
from core.logger import info, success, warning
from core.timer import StepTimer


class UploadManager:

    def __init__(
        self,
        client,
        monitor=None,
    ):

        self.client = client
        self.monitor = monitor

    def upload_file(self, study_name, file_path):
        """
        Upload a single CSV file.
        """

        domain = file_path.stem.upper()

        if domain.startswith("SUPP"):
            domain = "SUPPQUAL"
        else:
            domain = domain[:2]

        with open(file_path, "rb") as f:

            files = {
                "file": (
                    file_path.name,
                    f,
                    "text/csv",
                )
            }

            response = self.client.post(
                f"{STUDY_BASE_URL}/study/studies/{study_name}/files/upload",
                params={
                    "domain": domain,
                    "overwrite": False,
                    "retain_versions": True,
                },
                files=files,
            )

        return response.json()

    def get_record_count(self, file_path):
        """
        Returns number of records excluding header.
        """

        with open(file_path, newline="", encoding="utf-8-sig") as csvfile:
            return sum(1 for _ in csv.reader(csvfile)) - 1

    def upload_batch(self, study_name, batch_path):
        """
        Upload every CSV inside the dirty folder.
        """
        dirty_folder = batch_path / "imputed"

        total_timer = StepTimer()
        total_timer.start()

        start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        uploaded = 0
        skipped = 0
        total_records = 0
        capture_taken = False

        for file in sorted(dirty_folder.glob("*.csv")):

            timer = StepTimer()
            timer.start()

            records = self.get_record_count(file)
            total_records += records

            info(f"Uploading {file.name} ({records} records)")

            response = self.upload_file(
                study_name,
                file,
            )

            if (
                self.monitor
                and
                not capture_taken
            ):

                self.monitor.capture(
                    batch=study_name,
                    step="During Dataset Upload",
                )

                capture_taken = True

            elapsed = timer.stop()

            if response.get("status") == "exists":
                skipped += 1
                warning(
                    f"{file.name} already exists ({elapsed:.2f}s)"
                )

            else:

                uploaded += 1

                success(
                    f"{file.name} uploaded ({records} records, {elapsed:.2f}s)"
                )

        elapsed = total_timer.stop()

        end_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        success(
            f"Upload complete | Uploaded: {uploaded} | Skipped: {skipped} | Time: {elapsed:.2f}s"
        )

        if self.monitor:

            self.monitor.batch_info(

                batch=study_name,

                record_count=total_records,

                kwalify_upload=elapsed,

            )

            self.monitor.record_step_timeline(

                batch=study_name,

                step="Kwalify Upload",

                start_time=start_time,

                end_time=end_time,

                duration=elapsed,

            )