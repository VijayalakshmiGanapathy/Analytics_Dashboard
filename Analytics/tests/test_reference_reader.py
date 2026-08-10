"""Static batch/rule reference and applicability tests."""
from pathlib import Path
import pandas as pd
import pytest
from src.batch_analyzer import analyze_batches
from src.config import REFERENCE_FILE
from src.reference_reader import batch_rule_mapping, load_batch_reference
from src.transformer import transform_report


def write_reference(path: Path, frame: pd.DataFrame, sheet: str = "Batches") -> None:
    """Write a reference fixture."""
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        frame.to_excel(writer, sheet_name=sheet, index=False)


def test_load_real_reference_and_known_mappings():
    result = load_batch_reference(
        REFERENCE_FILE, "Batches", {"Batch", "Rule ID"})
    mapping = batch_rule_mapping(result.frame)
    assert mapping["B01"] == {
        "SD0083", "SD0087", "SD0088", "SD1001", "SD1002",
        "SD1208", "SD1209", "SD1210", "SD1213",
    }
    assert mapping["B02"] == {
        "SD1334", "SD1335", "SD1342", "SD1343",
        "SD1349", "SD1366", "SD1373", "SD2005",
    }


def test_duplicate_and_invalid_mappings_are_handled(tmp_path: Path):
    path = tmp_path / "reference.xlsx"
    write_reference(path, pd.DataFrame({
        "Batch": ["B01_name", "B01_name", None, "invalid"],
        "Rule ID": ["SD1", "SD1", "SD2", "SD3"],
        "Other": [1, 2, 3, 4],
    }))
    result = load_batch_reference(path, "Batches", {"Batch", "Rule ID"})
    assert batch_rule_mapping(result.frame) == {"B01": {"SD1"}}
    assert any("missing" in warning for warning in result.warnings)
    assert any("invalid" in warning for warning in result.warnings)
    assert any("duplicate" in warning for warning in result.warnings)


def test_missing_file_sheet_and_columns(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_batch_reference(tmp_path / "missing.xlsx", "Batches", {"Batch", "Rule ID"})
    path = tmp_path / "reference.xlsx"
    write_reference(path, pd.DataFrame({"Wrong": [1]}), "Other")
    with pytest.raises(ValueError, match="worksheet"):
        load_batch_reference(path, "Batches", {"Batch", "Rule ID"})
    with pytest.raises(ValueError, match="columns"):
        load_batch_reference(path, "Other", {"Batch", "Rule ID"})


def test_applicability_coverage_and_no_result_not_pass(sample_frame):
    actual = transform_report(sample_frame.iloc[:2], "B01", "Run1", "one.xlsx")
    reference = pd.DataFrame({
        "Batch Code": ["B01", "B01", "B01"],
        "Rule ID": ["SD0000", "SD0001", "SD9999"],
    })
    result = analyze_batches(actual, reference).set_index("Batch").loc["B01"]
    assert result["Total_Applicable_Rules"] == 3
    assert result["Rules_With_Results"] == 2
    assert result["Applicable_Rules_Without_Results"] == 1
    assert result["Pass"] == 1
    assert result["Coverage"] == pytest.approx(200 / 3)
    assert result["Pass Percentage"] == pytest.approx(100 / 3)


def test_batch_mapping_drives_dependent_rule_population():
    reference = pd.DataFrame({
        "Batch Code": ["B01", "B01", "B02"],
        "Rule ID": ["SD1", "SD2", "SD3"],
    })
    mapping = batch_rule_mapping(reference)
    assert mapping["B01"] == {"SD1", "SD2"}
    assert mapping["B02"] == {"SD3"}
