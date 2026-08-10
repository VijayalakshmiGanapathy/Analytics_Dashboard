"""Single-pass Excel extraction."""
from pathlib import Path
import pandas as pd


def read_report(path: Path, sheet_name: str) -> pd.DataFrame:
    """Read one report sheet without combining independent source sections."""
    return pd.read_excel(path, sheet_name=sheet_name, engine="openpyxl")
