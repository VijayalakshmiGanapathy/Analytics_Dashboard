"""Serializable chart datasets for the browser renderer."""
import pandas as pd


def records(frame: pd.DataFrame) -> list[dict[str, object]]:
    """Convert a dataframe to JSON-safe records."""
    clean = frame.astype(object).where(pd.notna(frame), None)
    return clean.to_dict(orient="records")

