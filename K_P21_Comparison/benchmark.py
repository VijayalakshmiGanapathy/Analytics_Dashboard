import logging
import time
from pathlib import Path

from config import (
    RUN_MODE,
    SINGLE_BATCH,
    DATA_FOLDER,
    KWALIFY_REPORT_FOLDER,
    P21_REPORT_FOLDER,
    COMPARISON_RESULT_FOLDER,
    COMPARISON_PREFIX,
    LOG_FOLDER,
    ERROR_INJECTOR_BATCH_FILE,
)

from comparison import (
    compare_reports as build_comparison,
)

from report_generator import export_reports


# ==========================================================
# Logging
# ==========================================================

LOG_FOLDER.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_FOLDER / "benchmark.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("Benchmark")


# ==========================================================
# Batch Discovery
# ==========================================================

def get_batches(
    run_mode=None,
    batch=None,
):

    if (run_mode or RUN_MODE).lower() == "single":

        batch = DATA_FOLDER / (batch or SINGLE_BATCH)

        if not batch.exists():
            raise FileNotFoundError(
                f"Batch not found : {batch}"
            )

        return [batch]

    batches = []

    for folder in sorted(DATA_FOLDER.iterdir()):

        if folder.is_dir():
            batches.append(folder)

    return batches


# ==========================================================
# Matching Reports
# ==========================================================

def get_matching_reports(batch_folder):

    kwalify_folder = (
        batch_folder /
        KWALIFY_REPORT_FOLDER
    )

    p21_folder = (
        batch_folder /
        P21_REPORT_FOLDER
    )

    if not kwalify_folder.exists():

        logger.warning(
            f"{batch_folder.name} : "
            "Kwalify Report folder not found."
        )

        return []

    if not p21_folder.exists():

        logger.warning(
            f"{batch_folder.name} : "
            "P21 Report folder not found."
        )

        return []

    p21_lookup = {}

    for file in p21_folder.glob("*.xlsx"):

        run = extract_run_id(file.name)

        if run:
            p21_lookup[run] = file

    matches = []

    for file in kwalify_folder.glob("*.xlsx"):

        run = extract_run_id(file.name)

        if run in p21_lookup:

            matches.append(
                (
                    run,
                    file,
                    p21_lookup[run]
                )
            )

    return sorted(matches)


# ==========================================================
# Helpers
# ==========================================================

def extract_run_id(filename):

    stem = Path(filename).stem

    for part in stem.split("_"):

        if part.upper().startswith("RUN"):

            return part

    return None


def comparison_output_file(
    batch_folder,
    run_id
):

    comparison_folder = (
        batch_folder /
        COMPARISON_RESULT_FOLDER
    )

    comparison_folder.mkdir(
        exist_ok=True
    )

    prefix = batch_folder.name[:3]

    return (
        comparison_folder /
        f"{COMPARISON_PREFIX}"
        f"{prefix}_{run_id}.xlsx"
    )


# ==========================================================
# Comparison
# ==========================================================

def compare_reports(
    batch_folder,
    run_id,
    kwalify_file,
    p21_file,
):

    logger.info("-" * 70)

    logger.info(f"Study : {batch_folder.name}")

    logger.info(f"Run   : {run_id}")

    logger.info("Running comparison...")

    start = time.perf_counter()

    batch_excel = ERROR_INJECTOR_BATCH_FILE

    results = build_comparison(

        batch_excel=batch_excel,

        batch_name=batch_folder.name,

        kwalify_file=kwalify_file,

        p21_file=p21_file,

    )

    logger.info(
        f"Comparison completed in "
        f"{time.perf_counter()-start:.2f}s"
    )

    output_file = comparison_output_file(
        batch_folder,
        run_id,
    )

    logger.info(
        "Generating comparison workbook..."
    )

    start = time.perf_counter()

    export_reports(

        interpretation=results["interpretation"],

        batch_summary=results["batch_summary"],

        rule_summary=results["rule_summary"],

        detailed_report=results["detailed_report"],

        metadata_report=results["metadata_report"],

        output_path=output_file,

    )

    elapsed = time.perf_counter() - start

    logger.info(
        f"Workbook generated in {elapsed:.2f}s"
    )

    logger.info(
        f"Saved : {output_file}"
    )

    logger.info("Summary")

    summary = results["batch_summary"]

    for _, row in summary.iterrows():

        logger.info(
            f"  {row['Metric']:<30} : {row['Value']}"
        )

    logger.info("-" * 70)


# ==========================================================
# Main
# ==========================================================

def main(
    run_mode=None,
    batch=None,
):

    overall_start = time.perf_counter()

    logger.info("")
    logger.info("=" * 80)
    logger.info("Kwalify vs Pinnacle21 Benchmark")
    logger.info("=" * 80)

    try:

        batches = get_batches(
            run_mode=run_mode,
            batch=batch,
        )

        logger.info(
            f"Found {len(batches)} batch(es)"
        )

        for batch in batches:

            logger.info("")
            logger.info(
                f"Processing Batch : {batch.name}"
            )

            matches = get_matching_reports(
                batch
            )

            if not matches:

                logger.warning(
                    "No matching reports found."
                )

                continue

            logger.info(
                f"Found {len(matches)} matching run(s)"
            )

            for (
                run_id,
                kwalify_file,
                p21_file,
            ) in matches:

                try:

                    compare_reports(
                        batch_folder=batch,
                        run_id=run_id,
                        kwalify_file=kwalify_file,
                        p21_file=p21_file,
                    )

                except Exception as error:

                    logger.exception(
                        f"{batch.name} "
                        f"{run_id} "
                        f"failed : {error}"
                    )

        logger.info("")
        logger.info("=" * 80)

        logger.info(
            f"Benchmark completed "
            f"in {time.perf_counter()-overall_start:.2f}s"
        )

        logger.info("=" * 80)

        print(
            "\nBenchmark completed successfully."
        )

    except Exception as error:

        logger.exception(error)

        print(
            f"\nApplication Failed : {error}"
        )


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