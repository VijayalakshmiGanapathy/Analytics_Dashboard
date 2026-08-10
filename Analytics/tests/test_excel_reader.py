"""Independent Rule Summary and Detailed Report extraction tests."""
from pathlib import Path
import pandas as pd
from src.excel_reader import read_report


def test_rule_summary_is_the_master_source(tmp_path: Path):
    path = tmp_path / "Comparison_B01_Run1.xlsx"
    keys = {"Domain": ["DM"], "Rule ID": ["SD0001"]}
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        pd.DataFrame({**keys, "Status": ["Updated"]}).to_excel(writer, sheet_name="Rule Summary", index=False)
        pd.DataFrame({**keys, "Detail": ["x"], "Status": ["Fail"]}).to_excel(writer, sheet_name="Detailed Report", index=False)
    summary = read_report(path, "Rule Summary")
    detail = read_report(path, "Detailed Report")
    assert summary.loc[0, "Status"] == "Updated"
    assert "Detail" not in summary.columns
    assert detail.loc[0, "Status"] == "Fail"


def test_detailed_report_can_have_independent_rows(tmp_path: Path):
    path = tmp_path / "independent.xlsx"
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        pd.DataFrame({"Domain": ["DM"], "Rule ID": ["A"], "Status": ["Pass"]}).to_excel(writer, sheet_name="Rule Summary", index=False)
        pd.DataFrame({"Domain": ["AE"], "Rule ID": ["B"], "Status": ["Fail"]}).to_excel(writer, sheet_name="Detailed Report", index=False)
    assert read_report(path, "Rule Summary").loc[0, "Rule ID"] == "A"
    assert read_report(path, "Detailed Report").loc[0, "Rule ID"] == "B"
