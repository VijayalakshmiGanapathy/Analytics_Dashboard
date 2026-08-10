"""Exact-status and category analytics."""
import pandas as pd
from .config import STATUSES


def status_counts(frame: pd.DataFrame) -> pd.DataFrame:
    """Count every exact source status, including zero-valued defined statuses."""
    observed = list(frame["Status"].value_counts().index)
    ordered = list(STATUSES) + [status for status in observed if status not in STATUSES]
    counts = frame["Status"].value_counts().reindex(ordered, fill_value=0)
    result = counts.rename_axis("Status").reset_index(name="Count")
    total = int(result["Count"].sum())
    result["Percentage"] = result["Count"].div(total).mul(100) if total else 0.0
    return result


def category_counts(frame: pd.DataFrame) -> pd.DataFrame:
    """Count high-level analytical categories."""
    categories = ["Successful Comparison", "Failed Comparison", "Unclassified"]
    counts = frame["Status Category"].value_counts().reindex(categories, fill_value=0)
    return counts.rename_axis("Category").reset_index(name="Count")


def outcome_percentages(frame: pd.DataFrame) -> dict[str, float | int]:
    """Count outcomes and calculate Pass/Fail shares excluding Unclassified."""
    passed = int(frame["Outcome"].eq("Pass").sum())
    failed = int(frame["Outcome"].eq("Fail").sum())
    unclassified = int(frame["Outcome"].eq("Unclassified").sum())
    classified = passed + failed
    return {
        "Successful Comparison": passed,
        "Failed Comparison": failed,
        "Unclassified": unclassified,
        "Pass %": passed / classified * 100 if classified else 0.0,
        "Fail %": failed / classified * 100 if classified else 0.0,
    }
