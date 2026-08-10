"""Shared test fixtures."""
from pathlib import Path
import pandas as pd
import pytest


@pytest.fixture
def sample_frame() -> pd.DataFrame:
    """Return records covering every defined status."""
    statuses = ["Pass", "Pass (Warning)", "Cross Check With Dictionary for Results",
                "Pass Record Count Higher", "Pass Present in Metadata",
                "Pass Present in Domain", "Updated", "Fail", "Not Rule Level",
                "Update Noted", "Not in Scope", "Define.xml"]
    return pd.DataFrame({"Domain": ["DM", "AE"] * 6,
                         "Rule ID": [f"SD{i:04d}" for i in range(12)],
                         "Status": statuses})


@pytest.fixture
def workbook_factory(tmp_path: Path):
    """Create small Comparison workbooks."""
    def create(name: str = "Comparison_B01_Run1.xlsx", sheet: str = "Detailed Report",
               frame: pd.DataFrame | None = None, directory: Path | None = None) -> Path:
        path = (directory or tmp_path) / name
        data = frame if frame is not None else pd.DataFrame(
            {"Domain": ["DM"], "Rule ID": ["SD0001"], "Status": ["Pass"]})
        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            data.to_excel(writer, sheet_name=sheet, index=False)
        return path
    return create
