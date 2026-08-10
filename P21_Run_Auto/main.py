"""
P21 Validation Automation

Author : Minaz Syed
"""

from core.batch_manager import BatchManager
from core.validator import P21Validator

from core.logger import (
    separator,
    section,
    subitem,
    info,
    success,
    error,
)

from core.timer import StepTimer

from config import (
    CLI_TIMEOUT,
    CONTINUE_ON_BATCH_FAILURE,
    JAVA_EXE,
    P21_JAR,
    CONFIG_XML,
    DATA_FOLDER,
)


def main(
    run_mode=None,
    batch=None,
):

    separator()

    info("Starting Pinnacle21 Validation Automation")

    info("Checking Configuration...")

    checks = [

        ("Java Executable", JAVA_EXE),

        ("P21 Client", P21_JAR),

        ("Configuration XML", CONFIG_XML),

        ("Data Folder", DATA_FOLDER),

    ]

    for name, path in checks:

        if path.exists():

            success(f"{name} Found")

        else:

            error(f"{name} Missing")

            return

    success("Configuration Validated")

    batch_manager = BatchManager(
        run_mode=run_mode,
        batch=batch,
    )

    validator = P21Validator()

    batches = batch_manager.get_batches()

    info(f"Found {len(batches)} batch(es).")

    successful = 0
    failed = 0
    total_datasets = 0
    reports_generated = 0

    overall_timer = StepTimer()
    overall_timer.start()

    for batch in batches:

        try:

            batch_info = batch_manager.get_batch_info(batch)

            section(f"Study : {batch_info['batch_name']}")

            info(f"Run ID : {batch_info['run_id']}")

            info("Dirty Folder :")
            info(f"    {batch_info['dirty_folder']}")

            info(f"Datasets ({batch_info['dataset_count']})")

            for dataset in batch_info["csv_files"]:
                subitem(dataset.name)

            info("Output Report")
            info(f"    {batch_info['output_file'].name}")

            timer = StepTimer()
            timer.start()

            info("Executing Pinnacle21 CLI...")

            result = validator.validate(

                source_folder=batch_info["dirty_folder"],

                output_file=batch_info["output_file"],

                timeout=CLI_TIMEOUT,

            )

            elapsed = timer.stop()

            if result["success"]:

                successful += 1

                reports_generated += 1

                total_datasets += batch_info["dataset_count"]

                success("Validation Completed Successfully.")

                size_mb = result["report_size"] / (1024 * 1024)

                info("Report Generated")

                info(f"    Name     : {batch_info['output_file'].name}")

                info(f"    Location : {batch_info['output_file'].parent}")

                info(f"    Size     : {size_mb:.2f} MB")

                info(f"Elapsed Time : {elapsed:.2f} sec")

            else:

                failed += 1

                error("Validation Failed.")

                if result["console_log"]:

                    info(f"CLI Output Saved : {result['console_log']}")

        except Exception as ex:

            failed += 1

            error(str(ex))

            if not CONTINUE_ON_BATCH_FAILURE:

                raise

    total = overall_timer.stop()

    separator()

    section("Automation Summary")

    success("Automation Completed")

    info(f"Studies Processed : {len(batches)}")

    info(f"Successful        : {successful}")

    info(f"Failed            : {failed}")

    info(f"Datasets          : {total_datasets}")

    info(f"Reports Generated : {reports_generated}")

    info(f"Execution Time    : {total:.2f} sec")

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

    args = parser.parse_args()

    main(
        run_mode=args.run_mode,
        batch=args.batch,
    )