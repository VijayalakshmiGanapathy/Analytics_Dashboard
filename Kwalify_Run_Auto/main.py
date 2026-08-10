"""
Kwalify Validation Automation
"""

from pathlib import Path
import sys

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:

    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )

from core.api_client import APIClient
from core.auth import AuthManager
from core.logger import (
    success,
    info,
    error,
    separator,
    start_run,
    end_run,
)
from core.timer import StepTimer
from core.study_manager import StudyManager
from core.upload_manager import UploadManager
from core.validation_manager import ValidationManager
from core.report_downloader import ReportDownloader

from Metric_Logger.metric_logger import (
    PerformanceMonitor,
)


def main(
    run_mode=None,
    batch=None,
    log_id=None,
):

    execution_id = start_run()

    overall_timer = StepTimer()
    overall_timer.start()

    # owns_monitor = (log_id is None)

    monitor = PerformanceMonitor(
        log_id=log_id,
    )
    monitor.start()

    try:

        separator()
        info(f"Execution ID : {execution_id}")
        separator()

        client = APIClient()

        auth = AuthManager(client)
        auth.login()
        success("Login successful")

        study_manager = StudyManager(
            client,
            monitor=monitor,
            run_mode=run_mode,
            batch=batch,
        )

        upload_manager = UploadManager(
            client,
            monitor=monitor,
        )

        validation_manager = ValidationManager(
            client,
            monitor=monitor,
        )

        batches = study_manager.get_batches()

        info(f"Found {len(batches)} batch(es)")

        for batch in batches:

            separator()
            info(f"Study : {batch.name}")
            separator()

            study_timer = StepTimer()
            study_timer.start()

            if study_manager.study_exists(batch.name):

                info("Study already exists.")

            else:

                info("Creating study...")

                study_manager.create_study(batch.name)

                domains = study_manager.get_batch_domains(batch)

                study_manager.save_domains(
                    batch.name,
                    domains,
                )

                success(
                    f"Study created ({study_timer.stop():.2f}s)"
                )

            info("Uploading files...")
            upload_manager.upload_batch(
                batch.name,
                batch,
            )

            info("Running validation...")

            try:
                run_id = validation_manager.run_validation(
                    batch.name,
                )
            except Exception as exc:
                error(f"Kwalify validation failed for study {batch.name}: {exc}")
                raise

            success(f"Run ID : {run_id}")

            info("Downloading validation report...")
            report = ReportDownloader()
            report.login(
                batch_name=batch.name,
                run_id=run_id,
            )

            success(
                f"{batch.name} completed in {study_timer.stop():.2f}s"
            )

        separator()
        success(
            f"Automation completed in {overall_timer.stop():.2f}s"
        )
        separator()

        end_run()

    finally:

        monitor.stop()


if __name__ == "__main__":

    import argparse

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--run-mode",
        default=None,
    )

    parser.add_argument(
        "--batch",
        default=None,
    )

    parser.add_argument(
        "--log-id",
        default=None,
    )

    args = parser.parse_args()

    main(
        run_mode=args.run_mode,
        batch=args.batch,
        log_id=args.log_id,
    )
