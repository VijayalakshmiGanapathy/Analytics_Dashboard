"""Command-line entry point for Comparison report analytics."""
from __future__ import annotations
import logging
import sys
import pandas as pd
from src.config import (BATCHES_DIR, CONSOLIDATED_FILENAME, FILE_PATTERN, LOG_DIR,
                        OUTPUT_DIR, OUTPUT_FILENAME, REQUIRED_COLUMNS,
                        REFERENCE_FILE, REFERENCE_REQUIRED_COLUMNS,
                        REFERENCE_SHEET, REQUIRED_SHEETS, STATUSES)
from src.dashboard_builder import build_dashboard
from src.excel_reader import read_report
from src.file_discovery import discover_files, select_latest_files
from src.logger import configure_logging
from src.reference_reader import batch_rule_mapping, load_batch_reference
from src.transformer import build_detailed_view, consolidate, transform_report
from src.batch_analyzer import analyze_batches
from src.status_analyzer import category_counts
from src.validator import validate_dataframe, validate_workbook


def run() -> int:
    """Execute discovery, validation, consolidation, export, and dashboard creation."""
    logger = configure_logging(LOG_DIR)
    try:
        reference_result = load_batch_reference(
            REFERENCE_FILE, REFERENCE_SHEET, REFERENCE_REQUIRED_COLUMNS)
    except (FileNotFoundError, OSError, ValueError, KeyError) as exc:
        logger.error("Static reference validation failed: %s", exc)
        return 1
    for warning in reference_result.warnings:
        logger.warning("%s - %s", REFERENCE_FILE.name, warning)
    reference = reference_result.frame
    logger.info("Loaded %d applicable Batch/Rule mappings across %d batches from %s",
                len(reference), reference["Batch Code"].nunique(), REFERENCE_FILE)
    batch_count = sum(1 for path in BATCHES_DIR.iterdir() if path.is_dir()) if BATCHES_DIR.is_dir() else 0
    logger.info("Discovered %d batch folders in %s", batch_count, BATCHES_DIR)
    discovered = discover_files(BATCHES_DIR, FILE_PATTERN)
    reports, excluded = select_latest_files(discovered)
    logger.info("Discovered %d files; selected %d latest files; excluded %d older runs",
                len(discovered), len(reports), len(excluded))
    for report in excluded:
        logger.info("Excluded older run: %s", report.path)
    if not reports:
        logger.error("No Comparison files found in %s", BATCHES_DIR)
        return 1
    frames: list[pd.DataFrame] = []
    detail_frames: list[pd.DataFrame] = []
    skipped = 0
    valid_statuses = set(STATUSES)
    for report in reports:
        workbook_result = validate_workbook(report.path, REQUIRED_SHEETS)
        if not workbook_result.valid:
            skipped += 1
            logger.warning("%s skipped - %s", report.path.name, "; ".join(workbook_result.errors))
            continue
        try:
            raw = read_report(report.path, "Rule Summary")
            detail = read_report(report.path, "Detailed Report")
        except (OSError, ValueError, KeyError, ImportError) as exc:
            skipped += 1
            logger.error("%s skipped - Excel read failure: %s", report.path.name, exc)
            continue
        validation = validate_dataframe(raw, REQUIRED_COLUMNS, valid_statuses)
        for warning in validation.warnings:
            logger.warning("%s - %s", report.path.name, warning)
        if not validation.valid:
            skipped += 1
            logger.warning("%s skipped - %s", report.path.name, "; ".join(validation.errors))
            continue
        summary_frame = transform_report(raw, report.batch, report.run, report.path.name)
        detail_frame = transform_report(detail, report.batch, report.run, report.path.name)
        frames.append(summary_frame)
        try:
            detail_frames.append(build_detailed_view(summary_frame, detail_frame))
        except ValueError as exc:
            skipped += 1
            frames.pop()
            logger.warning("%s skipped - %s", report.path.name, exc)
            continue
        logger.info("%s processed successfully (%d records)", report.path.name, len(raw))
    master = consolidate(frames)
    detailed = consolidate(detail_frames)
    if master.empty:
        logger.error("No valid records available; dashboard was not generated")
        return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    applicable_pairs = set(zip(reference["Batch Code"], reference["Rule ID"].astype(str)))
    master["Applicable"] = ["Yes" if (batch, str(rule)) in applicable_pairs else "No"
                            for batch, rule in zip(master["Batch"], master["Rule ID"])]
    detailed["Applicable"] = ["Yes" if (batch, str(rule)) in applicable_pairs else "No"
                              for batch, rule in zip(detailed["Batch"], detailed["Rule ID"])]
    batch_reconciliation = analyze_batches(master, reference).rename(columns={
        "Total_Applicable_Rules": "Applicable Rule Count",
        "Applicable_Rules_Without_Results": "Applicable but No Result",
        "Rules_With_Results": "Rules With Results",
        "Successful Comparison": "Pass Count",
        "Failed Comparison": "Fail Count", "Coverage": "Coverage %"})
    sources = master.groupby("Batch").agg(
        **{"Selected Source File": ("Source File", "first"), "Selected Run": ("Run", "first")})
    batch_reconciliation = batch_reconciliation.merge(sources, on="Batch", how="left")
    reconciliation_columns = ["Batch", "Selected Source File", "Selected Run",
                              "Applicable Rule Count", "Rules With Results",
                              "Applicable but No Result", "Pass Count", "Fail Count",
                              "Unclassified", "Pass %", "Fail %", "Coverage %"]
    batch_reconciliation = batch_reconciliation.reindex(columns=reconciliation_columns)
    status_reconciliation = master.groupby(
        ["Status", "Outcome", "Status Category"], dropna=False).size().reset_index(name="Count")
    if status_reconciliation["Count"].sum() != len(master):
        logger.error("Status reconciliation failed")
        return 1
    categories = category_counts(master).set_index("Category")["Count"]
    if int(categories.sum()) != len(master):
        logger.error("Outcome reconciliation failed")
        return 1
    with pd.ExcelWriter(OUTPUT_DIR / CONSOLIDATED_FILENAME, engine="openpyxl") as writer:
        master.to_excel(writer, sheet_name="Actual Comparison Results", index=False)
        detailed.to_excel(writer, sheet_name="Detailed Report", index=False)
        reference.to_excel(writer, sheet_name="Applicable Rules", index=False)
        batch_reconciliation.to_excel(writer, sheet_name="Batch Reconciliation", index=False)
        status_reconciliation.to_excel(writer, sheet_name="Status Reconciliation", index=False)
    build_dashboard(master, reference, OUTPUT_DIR / OUTPUT_FILENAME, len(frames), detailed)
    mappings = batch_rule_mapping(reference)
    comparison_batches = set(master["Batch"].unique())
    unmapped = sorted(comparison_batches.difference(mappings))
    if unmapped:
        logger.warning("Comparison batches without applicable-rule mappings: %s", ", ".join(unmapped))
    logger.info("Valid files: %d", len(frames))
    logger.warning("Skipped files: %d", skipped)
    logger.info("Records processed: %d", len(master))
    logger.info("Batches analyzed: %d", master["Batch"].nunique())
    logger.info("Dashboard generated successfully: %s", OUTPUT_DIR / OUTPUT_FILENAME)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run())
    except Exception:
        logging.getLogger("comparison_analytics").exception("Unexpected pipeline failure")
        sys.exit(1)
