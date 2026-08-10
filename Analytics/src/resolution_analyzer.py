"""Issue-resolution analytics."""
from typing import Any
import pandas as pd


def analyze_resolution(frame: pd.DataFrame) -> dict[str, Any]:
    """Calculate issue totals, resolution rate, and pending breakdowns."""
    updated = int(frame["Status"].eq("Updated").sum())
    pending = int(frame["Status"].eq("Update Noted").sum())
    identified = updated + pending
    pending_rows = frame.loc[frame["Status"].eq("Update Noted")]
    return {
        "issues_identified": identified,
        "updated": updated,
        "update_noted": pending,
        "resolution_rate": (updated / identified * 100) if identified else 0.0,
        "pending_by_batch": pending_rows["Batch"].value_counts().sort_index().to_dict(),
        "pending_by_rule": pending_rows["Rule ID"].value_counts().to_dict(),
    }

