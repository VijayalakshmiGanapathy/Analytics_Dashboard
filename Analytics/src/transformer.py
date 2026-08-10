"""Data cleaning and master-dataset construction."""
import pandas as pd
from .config import OUTCOME_CATEGORIES, STATUS_OUTCOMES


def transform_report(frame: pd.DataFrame, batch: str, run: str,
                     source_file: str) -> pd.DataFrame:
    """Standardize values and enrich a valid report with traceability fields."""
    result = frame.copy()
    result.columns = [str(column).strip() for column in result.columns]
    # Status is intentionally excluded: it is business-owned source data and
    # must remain exactly as supplied, including legacy labels and whitespace.
    text_columns = result.select_dtypes(include=["object", "string"]).columns
    for column in (item for item in text_columns if item != "Status"):
        result[column] = result[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )
    result.insert(0, "Source File", source_file)
    result.insert(1, "Batch", batch)
    result.insert(2, "Run", run)
    outcome = result["Status"].map(STATUS_OUTCOMES).fillna("Unclassified")
    result.insert(5, "Outcome", outcome)
    result.insert(6, "Status Category", outcome.map(OUTCOME_CATEGORIES))
    return result


def consolidate(frames: list[pd.DataFrame]) -> pd.DataFrame:
    """Combine reports without dropping source records or detail columns."""
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True, sort=False)


def build_detailed_view(summary: pd.DataFrame, detail: pd.DataFrame) -> pd.DataFrame:
    """Attach Rule Summary business outcomes to aligned detailed comparison rows."""
    keys = ["Source File", "Batch", "Run", "Domain", "Rule ID"]
    summary_rows = summary[keys + ["Status", "Outcome", "Status Category"]].copy()
    detail_rows = detail.drop(columns=["Outcome", "Status Category"]).copy().rename(
        columns={"Status": "Comparison Status"})
    summary_rows["_occurrence"] = summary_rows.groupby(keys, dropna=False).cumcount()
    detail_rows["_occurrence"] = detail_rows.groupby(keys, dropna=False).cumcount()
    result = detail_rows.merge(summary_rows, on=keys + ["_occurrence"], how="left", validate="one_to_one")
    if result["Status"].isna().any():
        raise ValueError("Detailed Report rows do not align with Rule Summary")
    return result.drop(columns="_occurrence")
