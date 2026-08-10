"""Discovery, reader, validation, and transformation tests."""
from pathlib import Path
import pandas as pd
from src.excel_reader import read_report
from src.file_discovery import discover_files, parse_filename, select_latest_files
from src.transformer import build_detailed_view, consolidate, transform_report
from src.validator import validate_dataframe, validate_workbook


def test_parse_and_discover(workbook_factory, tmp_path):
    comparison_dir = tmp_path / "B36_future" / "Comparison Result"
    comparison_dir.mkdir(parents=True)
    path = workbook_factory("Comparison_B36_Run2.xlsx", directory=comparison_dir)
    (tmp_path / "unrelated.xlsx").touch()
    parsed = parse_filename(path)
    assert parsed and (parsed.batch, parsed.run) == ("B36", "Run2")
    assert len(discover_files(tmp_path, "Comparison_*.xlsx")) == 1
    assert parse_filename(Path("bad.xlsx")) is None
    assert discover_files(tmp_path / "missing", "*.xlsx") == []


def test_discovery_handles_batches_runs_and_missing_folders(workbook_factory, tmp_path):
    for batch, runs in (("B01_first", (1, 2)), ("B02_second", (1,))):
        folder = tmp_path / batch / "Comparison Result"
        folder.mkdir(parents=True)
        code = batch.split("_")[0]
        for run in runs:
            workbook_factory(f"Comparison_{code}_Run{run}.xlsx", directory=folder)
    (tmp_path / "B03_empty" / "Comparison Result").mkdir(parents=True)
    (tmp_path / "B04_missing").mkdir()
    unrelated = tmp_path / "B01_first" / "Comparison Result" / "notes.xlsx"
    unrelated.touch()
    mismatched = tmp_path / "B02_second" / "Comparison Result" / "Comparison_B99_Run1.xlsx"
    mismatched.touch()
    reports = discover_files(tmp_path, "Comparison_*.xlsx")
    assert [(item.batch, item.run) for item in reports] == [
        ("B01", "Run1"), ("B01", "Run2"), ("B02", "Run1")]
    latest, excluded = select_latest_files(reports)
    assert [(item.batch, item.run) for item in latest] == [
        ("B01", "Run2"), ("B02", "Run1")]
    assert [(item.batch, item.run) for item in excluded] == [("B01", "Run1")]


def test_latest_selection_uses_numeric_run_order():
    from src.file_discovery import InputFile
    reports = [InputFile(Path(f"Comparison_B01_Run{run}.xlsx"), "B01", f"Run{run}")
               for run in (2, 10, 9)]
    selected, excluded = select_latest_files(reports)
    assert selected[0].run == "Run10"
    assert {item.run for item in excluded} == {"Run2", "Run9"}


def test_workbook_reader_and_validation(workbook_factory):
    path = workbook_factory()
    assert validate_workbook(path, "Detailed Report").valid
    frame = read_report(path, "Detailed Report")
    assert list(frame.columns) == ["Domain", "Rule ID", "Status"]
    assert not validate_workbook(path, "Missing").valid
    assert not validate_workbook(path.parent / "none.xlsx", "Detailed Report").valid


def test_dataframe_validation_paths(sample_frame):
    valid = set(sample_frame.Status)
    assert validate_dataframe(sample_frame, {"Domain", "Rule ID", "Status"}, valid).valid
    assert not validate_dataframe(pd.DataFrame(), {"Status"}, valid).valid
    assert not validate_dataframe(sample_frame.drop(columns="Status"), {"Status"}, valid).valid
    unknown = sample_frame.copy(); unknown.loc[0, "Status"] = "Legacy"
    assert validate_dataframe(unknown, {"Domain", "Rule ID", "Status"}, valid).warnings
    missing = sample_frame.copy(); missing.loc[0, "Rule ID"] = None
    assert not validate_dataframe(missing, {"Domain", "Rule ID", "Status"}, valid).valid


def test_transform_and_consolidate(sample_frame):
    result = transform_report(sample_frame, "B01", "Run1", "source.xlsx")
    assert result.loc[0, "Status Category"] == "Successful Comparison"
    assert result.loc[0, "Source File"] == "source.xlsx"
    assert len(consolidate([result, result])) == 24
    assert consolidate([]).empty


def test_status_is_preserved_exactly_and_identified(sample_frame):
    source = sample_frame.iloc[:2].copy()
    source["Status"] = ["Pass - Records Count Higher", " Pass "]
    result = transform_report(source, "B99", "Run12", "future.xlsx")
    assert result["Status"].tolist() == ["Pass - Records Count Higher", " Pass "]
    assert result["Status Category"].eq("Unclassified").all()
    assert result["Outcome"].eq("Unclassified").all()
    assert "Status Type" not in result.columns


def test_detailed_view_uses_rule_summary_status_and_preserves_detail(sample_frame):
    summary_source = sample_frame.iloc[:2].copy()
    detail_source = summary_source.copy()
    detail_source["Status"] = ["Fail", "Fail"]
    detail_source["Detail"] = ["one", "two"]
    summary = transform_report(summary_source, "B01", "Run4", "latest.xlsx")
    detail = transform_report(detail_source, "B01", "Run4", "latest.xlsx")
    result = build_detailed_view(summary, detail)
    assert result["Status"].tolist() == summary_source["Status"].tolist()
    assert result["Outcome"].tolist() == summary["Outcome"].tolist()
    assert result["Comparison Status"].tolist() == ["Fail", "Fail"]
    assert result["Detail"].tolist() == ["one", "two"]
