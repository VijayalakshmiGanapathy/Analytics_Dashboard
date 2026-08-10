"""
Trial Generator Automation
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


from config import (
    TRIALGEN_SUBJECT_COUNT,
    CONTINUE_ON_BATCH_FAILURE,
)

from core.batch_manager import BatchManager
from core.browser import Browser
from core.downloader import Downloader
from core.logger import (
    separator,
    section,
    info,
    success,
    error,
)
from core.timer import StepTimer
from core.trialgen import TrialGen

from Metric_Logger.metric_logger import (
    PerformanceMonitor,
)


def main(
    run_mode=None,
    batch=None,
    log_id=None,
):

    separator()

    info("Starting Trial Generator Automation")

    batch_manager = BatchManager(
        run_mode=run_mode,
        batch=batch,
    )

    batches = batch_manager.get_batches()

    info(f"Found {len(batches)} batch(es).")

    # owns_monitor = (log_id is None)

    monitor = PerformanceMonitor(
        log_id=log_id,
    )

    monitor.start()

    successful = 0
    failed = 0

    overall_timer = StepTimer()

    overall_timer.start()

    for batch in batches:

        driver = None

        try:

            batch_info = batch_manager.get_batch_info(
                batch
            )

            section(
                f"Study : {batch_info['batch_name']}"
            )

            info(
                f"Host Generator Key : {batch_info['host_generator_key']}"
            )

            info(
                f"Target Rules       : {batch_info['rule_count']}"
            )

            info(
                f"Original Data      :"
            )

            info(
                f"    {batch_info['original_data']}"
            )

            timer = StepTimer()

            timer.start()

            browser = Browser(
                batch_info["batch_folder"]
            )

            driver = browser.get_driver()

            trialgen = TrialGen(
                driver,
                monitor=monitor,
            )

            trialgen.run(

                batch_name=batch_info[
                    "batch_name"
                ],

                protocol=batch_info[
                    "host_generator_key"
                ],

                subject_count=TRIALGEN_SUBJECT_COUNT,

            )

            downloader = Downloader()

            csv_files = downloader.process(

                batch_folder=batch_info[
                    "batch_folder"
                ],

                original_data_folder=batch_info[
                    "original_data"
                ],

                batch_name=batch_info[
                    "batch_name"
                ],

            )

            elapsed = timer.stop()

            monitor.batch_info(
                batch=batch_info["batch_name"],
                target_rule_count=batch_info["rule_count"],
                trialgen=elapsed,
            )

            success(
                "Original Dataset Generated Successfully."
            )

            info("Generated Datasets")

            for file in csv_files:

                info(
                    f"    {file.name}"
                )

            info(
                f"Total Datasets : {len(csv_files)}"
            )

            info(
                f"Elapsed Time   : {elapsed:.2f} sec"
            )

            successful += 1

        except Exception as ex:

            error(str(ex))

            failed += 1

            if not CONTINUE_ON_BATCH_FAILURE:

                raise

        finally:

            if driver:

                Browser.close_driver(
                    driver
                )


    total = overall_timer.stop()

    monitor.stop()

    separator()

    section("Automation Summary")

    success("Automation Completed")

    info(
        f"Studies Processed : {len(batches)}"
    )

    info(
        f"Successful        : {successful}"
    )

    info(
        f"Failed            : {failed}"
    )

    info(
        f"Execution Time    : {total:.2f} sec"
    )

    separator()
    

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