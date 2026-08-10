"""
test_comparison.py

Unit tests for comparison.py — aligned to the Unit Test Plan.
Test ID prefixes:
    CMP_  — normalization, helpers, build_comparison_model,
             generate_detailed_report, compare_reports (public API)
    SUM_  — generate_rule_summary, generate_batch_summary
    META_ — generate_metadata_report
"""

from collections import defaultdict
from unittest.mock import patch

import pandas as pd
import pytest

import comparison as sut


# ===========================================================
# Shared fixtures / builders
# ===========================================================

def _make_build_inputs(
    batch_rules=("CK0001",),
    master_rules=(("CK0001", "STUDYID", "Expected message"),),
    p21_rows=None,
    p21_detail_rows=None,
    k_rows=None,
    k_detail_rows=None,
):
    """Return the six DataFrames required by build_comparison_model."""
    batch_df = pd.DataFrame(
        {"Batch": ["B01"] * len(batch_rules), "Rule ID": list(batch_rules)}
    )
    rule_master_df = pd.DataFrame(
        {
            "Rule ID": [r[0] for r in master_rules],
            "Target Variables": [r[1] for r in master_rules],
            "Rule Message": [r[2] for r in master_rules],
        }
    )
    p21_summary = pd.DataFrame(
        p21_rows or [],
        columns=["Source", "Pinnacle 21 ID", "Message", "Severity", "Found"],
    )
    p21_details = pd.DataFrame(
        p21_detail_rows or [],
        columns=["Domain", "Pinnacle 21 ID", "Variables"],
    )
    k_summary = pd.DataFrame(
        k_rows or [],
        columns=[
            "Domain(s) Affected", "Rule ID", "Error Message",
            "Severity", "Affected Records", "Rule Name",
        ],
    )
    k_details = pd.DataFrame(
        k_detail_rows or [],
        columns=["Domain", "Rule ID", "Variable"],
    )
    return batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details


def _make_comparison_item(
    domain="AE",
    rule_id="CK0001",
    id_k="Y",
    id_p21="Y",
    p21_records=1,
    k_records=1,
    p21_sev="VIOLATION",
    k_sev="VIOLATION",
    exp_var="STUDYID",
    p21_var="STUDYID",
    k_var="STUDYID",
    exp_msg="MSG",
    p21_msg="MSG",
    k_msg="MSG",
):
    """Return a minimal comparison dict for generate_detailed_report."""
    return {
        (domain, rule_id): {
            "domain": domain,
            "rule_id": rule_id,
            "id_k": id_k,
            "id_p21": id_p21,
            "expected_variable": exp_var,
            "p21_variable": p21_var,
            "kwalify_variable": k_var,
            "expected_message": exp_msg,
            "p21_message": p21_msg,
            "kwalify_message": k_msg,
            "p21_severity": p21_sev,
            "kwalify_severity": k_sev,
            "p21_records": p21_records,
            "kwalify_records": k_records,
        }
    }


def _batch_df(rules):
    return pd.DataFrame({"Rule ID": list(rules)})


def _detailed_report_schema():
    """Empty detailed report DataFrame with the full column schema."""
    return pd.DataFrame(
        columns=[
            "Domain", "Rule ID", "ID in K", "ID in P21",
            "Expected Variable", "P21 Variable", "Kwalify Variable",
            "Expected Message", "P21 Message", "Kwalify Message",
            "P21 Severity", "Kwalify Severity",
            "P21 Affected Records", "Kwalify Affected Records",
            "Missing in P21", "Missing in Kwalify",
            "P21 Variable Mismatch", "Kwalify Variable Mismatch",
            "P21 Message Mismatch", "Kwalify Message Mismatch",
            "P21 Severity Mismatch", "Kwalify Severity Mismatch",
            "Affected Records Mismatch", "Status",
        ]
    )


# ===========================================================
# CMP-001 – CMP-005  normalize_text
# ===========================================================

class TestNormalizeText:

    def test_CMP_001_strips_leading_trailing_whitespace(self):
        assert sut.normalize_text("  hello  ") == "HELLO"

    def test_CMP_002_converts_to_uppercase(self):
        assert sut.normalize_text("lowercase") == "LOWERCASE"

    def test_CMP_003_returns_empty_string_for_float_nan(self):
        assert sut.normalize_text(float("nan")) == ""

    def test_CMP_004_returns_empty_string_for_pandas_na(self):
        assert sut.normalize_text(pd.NA) == ""

    def test_CMP_005_converts_numeric_to_string(self):
        assert sut.normalize_text(42) == "42"


# ===========================================================
# CMP-006 – CMP-008  normalize_domain
# ===========================================================

class TestNormalizeDomain:

    def test_CMP_006_maps_global_to_study(self):
        assert sut.normalize_domain("GLOBAL") == "STUDY"

    def test_CMP_007_maps_global_case_insensitive(self):
        assert sut.normalize_domain("global") == "STUDY"

    def test_CMP_008_returns_uppercased_value_for_unmapped_domain(self):
        assert sut.normalize_domain("ae") == "AE"


# ===========================================================
# CMP-009 – CMP-013  normalize_severity
# ===========================================================

class TestNormalizeSeverity:

    @pytest.mark.parametrize("raw,expected", [
        ("reject", "VIOLATION"),
        ("REJECT", "VIOLATION"),
        ("error",  "VIOLATION"),
        ("ERROR",  "VIOLATION"),
        ("warning", "WARNING"),
        ("notice",  "INFO"),
    ])
    def test_CMP_009_maps_known_severity_values(self, raw, expected):
        assert sut.normalize_severity(raw) == expected

    def test_CMP_010_returns_uppercased_value_for_unknown_severity(self):
        assert sut.normalize_severity("critical") == "CRITICAL"

    def test_CMP_011_returns_empty_string_for_nan(self):
        assert sut.normalize_severity(float("nan")) == ""


# ===========================================================
# CMP-014 – CMP-017  normalize_records
# ===========================================================

class TestNormalizeRecords:

    def test_CMP_014_returns_zero_for_nan(self):
        assert sut.normalize_records(float("nan")) == 0

    def test_CMP_015_converts_float_string_to_int(self):
        assert sut.normalize_records("3.0") == 3

    def test_CMP_016_returns_zero_for_non_numeric_string(self):
        assert sut.normalize_records("N/A") == 0

    def test_CMP_017_converts_integer_value(self):
        assert sut.normalize_records(5) == 5

    def test_CMP_017b_converts_float_value_to_int(self):
        assert sut.normalize_records(2.9) == 2


# ===========================================================
# CMP-018 – CMP-021  normalize_variable_list
# ===========================================================

class TestNormalizeVariableList:

    def test_CMP_018_returns_empty_for_nan(self):
        assert sut.normalize_variable_list(float("nan")) == ""

    def test_CMP_019_deduplicates_and_sorts(self):
        assert sut.normalize_variable_list("STUDYID, USUBJID, STUDYID") == "STUDYID, USUBJID"

    def test_CMP_020_uppercases_all_variables(self):
        assert sut.normalize_variable_list("age, sex") == "AGE, SEX"

    def test_CMP_021_strips_whitespace_around_each_variable(self):
        result = sut.normalize_variable_list("  AETERM  ,  AESTDTC  ")
        assert set(result.split(", ")) == {"AETERM", "AESTDTC"}


# ===========================================================
# CMP-022 – CMP-024  first_value
# ===========================================================

class TestFirstValue:

    def test_CMP_022_returns_first_non_nan_value(self):
        assert sut.first_value(pd.Series([float("nan"), "hello", "world"])) == "hello"

    def test_CMP_023_returns_empty_string_when_all_nan(self):
        assert sut.first_value(pd.Series([float("nan"), float("nan")])) == ""

    def test_CMP_024_strips_whitespace_from_result(self):
        assert sut.first_value(pd.Series(["  value  "])) == "value"


# ===========================================================
# CMP-025 – CMP-027  unique_join
# ===========================================================

class TestUniqueJoin:

    def test_CMP_025_deduplicates_values_across_rows(self):
        assert sut.unique_join(pd.Series(["STUDYID, USUBJID", "USUBJID"])) == "STUDYID, USUBJID"

    def test_CMP_026_returns_empty_string_when_all_nan(self):
        assert sut.unique_join(pd.Series([float("nan"), float("nan")])) == ""

    def test_CMP_027_uppercases_and_sorts_values(self):
        assert sut.unique_join(pd.Series(["sex, age"])) == "AGE, SEX"


# ===========================================================
# CMP-028 – CMP-030  build_key
# ===========================================================

class TestBuildKey:

    def test_CMP_028_normalizes_domain_and_rule_id(self):
        assert sut.build_key("global", "ck0001") == ("STUDY", "CK0001")

    def test_CMP_029_strips_whitespace_from_both_parts(self):
        assert sut.build_key("  AE  ", "  CK0002  ") == ("AE", "CK0002")

    def test_CMP_030_key_is_a_tuple(self):
        key = sut.build_key("AE", "CK0001")
        assert isinstance(key, tuple) and len(key) == 2


# ===========================================================
# CMP-031 – CMP-032  create_comparison_model
# ===========================================================

class TestCreateComparisonModel:

    def test_CMP_031_returns_defaultdict(self):
        assert isinstance(sut.create_comparison_model(), defaultdict)

    def test_CMP_032_auto_creates_empty_dict_for_new_key(self):
        model = sut.create_comparison_model()
        model[("AE", "CK0001")]["field"] = "value"
        assert model[("AE", "CK0001")]["field"] == "value"


# ===========================================================
# CMP-033  read_rule_master
# ===========================================================

class TestReadRuleMaster:

    def test_CMP_033_strips_column_names(self):
        mock_df = pd.DataFrame({" Rule ID ": ["CK0001"], " Rule Message ": ["msg"]})
        with patch("comparison.pd.read_excel", return_value=mock_df):
            result = sut.read_rule_master("fake.xlsx")
        assert "Rule ID" in result.columns
        assert "Rule Message" in result.columns

    def test_CMP_033b_reads_correct_sheet(self):
        mock_df = pd.DataFrame({"Rule ID": [], "Rule Message": []})
        with patch("comparison.pd.read_excel", return_value=mock_df) as mock_read:
            sut.read_rule_master("fake.xlsx")
        _, kwargs = mock_read.call_args
        from config import RULE_MASTER_SHEET_NAME
        assert kwargs.get("sheet_name") == RULE_MASTER_SHEET_NAME


# ===========================================================
# CMP-034 – CMP-035  read_batch_sheet
# ===========================================================

class TestReadBatchSheet:

    def test_CMP_034_filters_rows_matching_batch_name(self):
        mock_df = pd.DataFrame({"Batch": ["B01", "B02"], "Rule ID": ["CK0001", "CK0002"]})
        with patch("comparison.pd.read_excel", return_value=mock_df):
            result = sut.read_batch_sheet("fake.xlsx", "B01")
        assert list(result["Rule ID"]) == ["CK0001"]

    def test_CMP_035_returns_empty_dataframe_for_unknown_batch(self):
        mock_df = pd.DataFrame({"Batch": ["B01"], "Rule ID": ["CK0001"]})
        with patch("comparison.pd.read_excel", return_value=mock_df):
            result = sut.read_batch_sheet("fake.xlsx", "B99")
        assert result.empty

    def test_CMP_035b_strips_column_names(self):
        mock_df = pd.DataFrame({" Batch ": ["B01"], " Rule ID ": ["CK0001"]})
        with patch("comparison.pd.read_excel", return_value=mock_df):
            result = sut.read_batch_sheet("fake.xlsx", "B01")
        assert "Rule ID" in result.columns


# ===========================================================
# CMP-036  read_kwalify_report
# ===========================================================

class TestReadKwalifyReport:

    def test_CMP_036_returns_two_dataframes(self):
        summary = pd.DataFrame({" Rule ID ": [], " Error Message ": []})
        details = pd.DataFrame({" Domain ": [], " Variable ": []})
        with patch("comparison.pd.read_excel", side_effect=[summary, details]):
            s, d = sut.read_kwalify_report("fake.xlsx")
        assert "Rule ID" in s.columns
        assert "Domain" in d.columns

    def test_CMP_036b_reads_issue_summary_and_issue_detail_sheets(self):
        summary = pd.DataFrame({"Rule ID": []})
        details = pd.DataFrame({"Domain": []})
        with patch("comparison.pd.read_excel", side_effect=[summary, details]) as mock_read:
            sut.read_kwalify_report("fake.xlsx")
        sheet_names = [call.kwargs.get("sheet_name") for call in mock_read.call_args_list]
        assert "Issue Summary" in sheet_names
        assert "Issue Detail" in sheet_names


# ===========================================================
# CMP-037  read_p21_report
# ===========================================================

class TestReadP21Report:

    def test_CMP_037_forward_fills_source_column(self):
        summary = pd.DataFrame({
            "Source": ["AE", None],
            "Pinnacle 21 ID": ["CK0001", "CK0002"],
            "Message": ["m1", "m2"],
            "Severity": ["Error", "Error"],
            "Found": [1, 2],
        })
        details = pd.DataFrame({
            "Domain": ["AE", None],
            "Pinnacle 21 ID": ["CK0001", "CK0001"],
            "Variables": ["STUDYID", "USUBJID"],
        })
        with patch("comparison.pd.read_excel", side_effect=[summary, details]):
            s, _ = sut.read_p21_report("fake.xlsx")
        assert s["Source"].iloc[1] == "AE"

    def test_CMP_037b_forward_fills_domain_column_in_details(self):
        summary = pd.DataFrame({
            "Source": ["AE"],
            "Pinnacle 21 ID": ["CK0001"],
            "Message": ["m1"],
            "Severity": ["Error"],
            "Found": [1],
        })
        details = pd.DataFrame({
            "Domain": ["AE", None],
            "Pinnacle 21 ID": ["CK0001", "CK0001"],
            "Variables": ["STUDYID", "USUBJID"],
        })
        with patch("comparison.pd.read_excel", side_effect=[summary, details]):
            _, d = sut.read_p21_report("fake.xlsx")
        assert d["Domain"].iloc[1] == "AE"

    def test_CMP_037c_skips_first_three_rows_of_issue_summary(self):
        summary = pd.DataFrame({"Source": [], "Pinnacle 21 ID": []})
        details = pd.DataFrame({"Domain": [], "Pinnacle 21 ID": [], "Variables": []})
        with patch("comparison.pd.read_excel", side_effect=[summary, details]) as mock_read:
            sut.read_p21_report("fake.xlsx")
        summary_call = mock_read.call_args_list[0]
        assert summary_call.kwargs.get("skiprows") == 3


# ===========================================================
# CMP-038 – CMP-048  build_comparison_model
# ===========================================================

class TestBuildComparisonModel:

    def test_CMP_038_registers_p21_entry_with_id_p21_y(self):
        args = _make_build_inputs(p21_rows=[("AE", "CK0001", "msg", "Error", 2)])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["id_p21"] == "Y"

    def test_CMP_039_registers_kwalify_entry_with_id_k_y(self):
        args = _make_build_inputs(k_rows=[("AE", "CK0001", "msg", "Error", 2, "Rule Name")])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["id_k"] == "Y"

    def test_CMP_040_skips_p21_row_with_empty_rule_id(self):
        args = _make_build_inputs(p21_rows=[("AE", "", "msg", "Error", 1)])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert len(result) == 0

    def test_CMP_041_skips_kwalify_row_with_empty_rule_id(self):
        args = _make_build_inputs(k_rows=[("AE", "", "msg", "Error", 1, "Name")])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert len(result) == 0

    def test_CMP_042_populates_expected_variable_from_rule_master(self):
        args = _make_build_inputs(p21_rows=[("AE", "CK0001", "msg", "Error", 1)])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["expected_variable"] == "STUDYID"

    def test_CMP_043_populates_expected_message_from_rule_master(self):
        args = _make_build_inputs(p21_rows=[("AE", "CK0001", "msg", "Error", 1)])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["expected_message"] == "Expected message"

    def test_CMP_044_marks_target_true_when_rule_id_in_batch(self):
        args = _make_build_inputs(p21_rows=[("AE", "CK0001", "msg", "Error", 1)])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["target"] is True

    def test_CMP_045_marks_target_false_when_rule_id_not_in_batch(self):
        args = _make_build_inputs(
            batch_rules=("CK0099",),
            master_rules=(("CK0001", "STUDYID", "msg"), ("CK0099", "USUBJID", "msg2")),
            p21_rows=[("AE", "CK0001", "msg", "Error", 1)],
        )
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["target"] is False

    def test_CMP_046_maps_global_domain_to_study_for_p21(self):
        args = _make_build_inputs(p21_rows=[("GLOBAL", "CK0001", "msg", "Error", 1)])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert ("STUDY", "CK0001") in result

    def test_CMP_047_kwalify_multi_domain_creates_separate_keys(self):
        args = _make_build_inputs(k_rows=[("AE, DM", "CK0001", "msg", "Error", 1, "Name")])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert ("AE", "CK0001") in result
        assert ("DM", "CK0001") in result

    def test_CMP_048_aggregates_p21_variables_from_details(self):
        args = _make_build_inputs(
            p21_rows=[("AE", "CK0001", "msg", "Error", 1)],
            p21_detail_rows=[("AE", "CK0001", "STUDYID"), ("AE", "CK0001", "USUBJID")],
        )
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["p21_variable"] == "STUDYID, USUBJID"

    def test_CMP_048b_aggregates_kwalify_variables_from_details(self):
        args = _make_build_inputs(
            k_rows=[("AE", "CK0001", "msg", "Error", 1, "Name")],
            k_detail_rows=[("AE", "CK0001", "AETERM"), ("AE", "CK0001", "AESTDTC")],
        )
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        actual = set(result[("AE", "CK0001")]["kwalify_variable"].split(", "))
        assert actual == {"AETERM", "AESTDTC"}


    def test_CMP_048c_does_not_populate_expected_values_when_rule_not_in_master(self):
        """Rule present in P21 but absent from rule master — no expected_variable key."""
        args = _make_build_inputs(
            master_rules=(("CK0099", "STUDYID", "msg"),),
            p21_rows=[("AE", "CK0001", "msg", "Error", 1)],
        )
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert "expected_variable" not in result[("AE", "CK0001")]

    def test_CMP_048d_normalizes_p21_severity(self):
        args = _make_build_inputs(p21_rows=[("AE", "CK0001", "msg", "Error", 1)])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["p21_severity"] == "VIOLATION"

    def test_CMP_048e_normalizes_kwalify_severity(self):
        args = _make_build_inputs(k_rows=[("AE", "CK0001", "msg", "Reject", 1, "Name")])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["kwalify_severity"] == "VIOLATION"

    def test_CMP_048f_stores_p21_record_count(self):
        args = _make_build_inputs(p21_rows=[("AE", "CK0001", "msg", "Error", 7)])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["p21_records"] == 7

    def test_CMP_048g_stores_kwalify_record_count(self):
        args = _make_build_inputs(k_rows=[("AE", "CK0001", "msg", "Error", 4, "Name")])
        batch_df, rule_master_df, p21_summary, p21_details, k_summary, k_details = args
        result = sut.build_comparison_model(
            batch_df, rule_master_df, k_summary, k_details, p21_summary, p21_details
        )
        assert result[("AE", "CK0001")]["kwalify_records"] == 4


# ===========================================================
# CMP-049 – CMP-062  generate_detailed_report  (status & flags)
# ===========================================================

class TestGenerateDetailedReport:

    # --- Status ---

    def test_CMP_049_status_pass_when_both_present_and_no_mismatches(self):
        report = sut.generate_detailed_report(_make_comparison_item())
        assert report.iloc[0]["Status"] == "Pass"

    def test_CMP_050_status_fail_when_rule_missing_in_p21(self):
        report = sut.generate_detailed_report(_make_comparison_item(id_p21="N"))
        assert report.iloc[0]["Status"] == "Fail"

    def test_CMP_051_status_fail_when_rule_missing_in_kwalify(self):
        report = sut.generate_detailed_report(_make_comparison_item(id_k="N"))
        assert report.iloc[0]["Status"] == "Fail"

    def test_CMP_052_status_fail_when_record_counts_differ(self):
        report = sut.generate_detailed_report(_make_comparison_item(p21_records=3, k_records=1))
        assert report.iloc[0]["Status"] == "Fail"

    def test_CMP_053_status_pass_warning_when_p21_variable_differs_from_expected(self):
        report = sut.generate_detailed_report(_make_comparison_item(p21_var="AETERM"))
        assert report.iloc[0]["Status"] == "Pass (Warning)"

    def test_CMP_054_status_pass_warning_when_kwalify_variable_differs_from_expected(self):
        report = sut.generate_detailed_report(_make_comparison_item(k_var="AETERM"))
        assert report.iloc[0]["Status"] == "Pass (Warning)"

    def test_CMP_055_status_pass_warning_when_p21_message_differs_from_expected(self):
        report = sut.generate_detailed_report(_make_comparison_item(p21_msg="DIFFERENT"))
        assert report.iloc[0]["Status"] == "Pass (Warning)"

    def test_CMP_056_status_pass_warning_when_kwalify_message_differs_from_expected(self):
        report = sut.generate_detailed_report(_make_comparison_item(k_msg="DIFFERENT"))
        assert report.iloc[0]["Status"] == "Pass (Warning)"

    def test_CMP_057_status_pass_warning_when_severity_differs_between_tools(self):
        report = sut.generate_detailed_report(
            _make_comparison_item(p21_sev="WARNING", k_sev="VIOLATION")
        )
        assert report.iloc[0]["Status"] == "Pass (Warning)"

    def test_CMP_058_missing_in_p21_flag_is_yes_when_id_p21_is_n(self):
        report = sut.generate_detailed_report(_make_comparison_item(id_p21="N"))
        assert report.iloc[0]["Missing in P21"] == "Yes"

    def test_CMP_058b_missing_in_p21_flag_is_no_when_id_p21_is_y(self):
        report = sut.generate_detailed_report(_make_comparison_item())
        assert report.iloc[0]["Missing in P21"] == "No"

    def test_CMP_059_missing_in_kwalify_flag_is_yes_when_id_k_is_n(self):
        report = sut.generate_detailed_report(_make_comparison_item(id_k="N"))
        assert report.iloc[0]["Missing in Kwalify"] == "Yes"

    def test_CMP_059b_missing_in_kwalify_flag_is_no_when_id_k_is_y(self):
        report = sut.generate_detailed_report(_make_comparison_item())
        assert report.iloc[0]["Missing in Kwalify"] == "No"

    def test_CMP_060_p21_variable_mismatch_flag_is_yes_when_p21_var_differs(self):
        report = sut.generate_detailed_report(_make_comparison_item(p21_var="AETERM"))
        assert report.iloc[0]["P21 Variable Mismatch"] == "Yes"

    def test_CMP_060b_p21_variable_mismatch_flag_is_no_when_p21_var_matches(self):
        report = sut.generate_detailed_report(_make_comparison_item())
        assert report.iloc[0]["P21 Variable Mismatch"] == "No"

    def test_CMP_061_kwalify_variable_mismatch_flag_is_yes_when_k_var_differs(self):
        report = sut.generate_detailed_report(_make_comparison_item(k_var="AETERM"))
        assert report.iloc[0]["Kwalify Variable Mismatch"] == "Yes"

    def test_CMP_062_affected_records_mismatch_flag_is_yes_when_counts_differ(self):
        report = sut.generate_detailed_report(_make_comparison_item(p21_records=5, k_records=2))
        assert report.iloc[0]["Affected Records Mismatch"] == "Yes"

    def test_CMP_062b_affected_records_mismatch_flag_is_no_when_counts_match(self):
        report = sut.generate_detailed_report(_make_comparison_item())
        assert report.iloc[0]["Affected Records Mismatch"] == "No"

    # --- Severity mismatch flags mirror each other ---
    # NOTE: Production code sets severity_k = severity_p21 (same boolean).
    # Both "P21 Severity Mismatch" and "Kwalify Severity Mismatch" are therefore
    # always identical. Tests reflect the actual implementation.

    def test_CMP_063_p21_severity_mismatch_flag_is_yes_when_severities_differ(self):
        report = sut.generate_detailed_report(
            _make_comparison_item(p21_sev="WARNING", k_sev="VIOLATION")
        )
        assert report.iloc[0]["P21 Severity Mismatch"] == "Yes"

    def test_CMP_063b_kwalify_severity_mismatch_flag_mirrors_p21_severity_mismatch(self):
        report = sut.generate_detailed_report(
            _make_comparison_item(p21_sev="WARNING", k_sev="VIOLATION")
        )
        assert report.iloc[0]["Kwalify Severity Mismatch"] == report.iloc[0]["P21 Severity Mismatch"]

    def test_CMP_064_severity_mismatch_not_raised_when_either_severity_is_empty(self):
        report = sut.generate_detailed_report(
            _make_comparison_item(p21_sev="", k_sev="VIOLATION")
        )
        assert report.iloc[0]["P21 Severity Mismatch"] == "No"

    def test_CMP_065_variable_mismatch_not_raised_when_rule_missing_in_p21(self):
        # When id_p21 == "N", variable_p21 must be False regardless of variable values.
        report = sut.generate_detailed_report(
            _make_comparison_item(id_p21="N", p21_var="AETERM")
        )
        assert report.iloc[0]["P21 Variable Mismatch"] == "No"

    def test_CMP_066_variable_mismatch_not_raised_when_rule_missing_in_kwalify(self):
        report = sut.generate_detailed_report(
            _make_comparison_item(id_k="N", k_var="AETERM")
        )
        assert report.iloc[0]["Kwalify Variable Mismatch"] == "No"

    def test_CMP_067_message_mismatch_not_raised_when_rule_missing_in_p21(self):
        report = sut.generate_detailed_report(
            _make_comparison_item(id_p21="N", p21_msg="DIFFERENT")
        )
        assert report.iloc[0]["P21 Message Mismatch"] == "No"

    def test_CMP_068_affected_records_mismatch_not_raised_when_either_tool_missing(self):
        report = sut.generate_detailed_report(
            _make_comparison_item(id_p21="N", p21_records=5, k_records=2)
        )
        assert report.iloc[0]["Affected Records Mismatch"] == "No"

    # --- Output columns ---

    def test_CMP_069_report_contains_all_required_output_columns(self):
        report = sut.generate_detailed_report(_make_comparison_item())
        required = {
            "Domain", "Rule ID", "ID in K", "ID in P21",
            "Expected Variable", "P21 Variable", "Kwalify Variable",
            "Expected Message", "P21 Message", "Kwalify Message",
            "P21 Severity", "Kwalify Severity",
            "P21 Affected Records", "Kwalify Affected Records",
            "Missing in P21", "Missing in Kwalify",
            "P21 Variable Mismatch", "Kwalify Variable Mismatch",
            "P21 Message Mismatch", "Kwalify Message Mismatch",
            "P21 Severity Mismatch", "Kwalify Severity Mismatch",
            "Affected Records Mismatch", "Status",
        }
        assert required.issubset(set(report.columns))

    def test_CMP_070_report_produces_one_row_per_domain_rule_id_key(self):
        comparison = {
            **_make_comparison_item(domain="AE", rule_id="CK0001"),
            **_make_comparison_item(domain="DM", rule_id="CK0002"),
        }
        report = sut.generate_detailed_report(comparison)
        assert len(report) == 2

    def test_CMP_071_report_is_sorted_by_key(self):
        comparison = {
            **_make_comparison_item(domain="DM", rule_id="CK0002"),
            **_make_comparison_item(domain="AE", rule_id="CK0001"),
        }
        report = sut.generate_detailed_report(comparison)
        assert list(report["Domain"]) == ["AE", "DM"]

    def test_CMP_072_returns_empty_dataframe_for_empty_comparison(self):
        report = sut.generate_detailed_report({})
        assert isinstance(report, pd.DataFrame)
        assert report.empty

    def test_CMP_073_id_in_k_defaults_to_n_when_not_in_comparison_item(self):
        item = {
            ("AE", "CK0001"): {
                "domain": "AE", "rule_id": "CK0001",
                "id_p21": "Y",
                "p21_records": 1, "kwalify_records": 1,
                "p21_severity": "VIOLATION", "kwalify_severity": "VIOLATION",
            }
        }
        report = sut.generate_detailed_report(item)
        assert report.iloc[0]["ID in K"] == "N"

    def test_CMP_074_id_in_p21_defaults_to_n_when_not_in_comparison_item(self):
        item = {
            ("AE", "CK0001"): {
                "domain": "AE", "rule_id": "CK0001",
                "id_k": "Y",
                "p21_records": 1, "kwalify_records": 1,
                "p21_severity": "VIOLATION", "kwalify_severity": "VIOLATION",
            }
        }
        report = sut.generate_detailed_report(item)
        assert report.iloc[0]["ID in P21"] == "N"


# ===========================================================
# SUM-001 – SUM-006  generate_rule_summary
# ===========================================================

class TestGenerateRuleSummary:

    def test_SUM_001_contains_all_required_columns(self):
        detailed = sut.generate_detailed_report(_make_comparison_item())
        summary = sut.generate_rule_summary(detailed)
        required = {
            "Domain", "Rule ID", "Status",
            "Missing in P21", "Missing in Kwalify",
            "P21 Variable Mismatch", "Kwalify Variable Mismatch",
            "P21 Message Mismatch", "Kwalify Message Mismatch",
            "P21 Severity Mismatch", "Kwalify Severity Mismatch",
            "Affected Records Mismatch",
        }
        assert required == set(summary.columns)

    def test_SUM_002_excludes_record_count_columns(self):
        detailed = sut.generate_detailed_report(_make_comparison_item())
        summary = sut.generate_rule_summary(detailed)
        assert "P21 Affected Records" not in summary.columns
        assert "Kwalify Affected Records" not in summary.columns

    def test_SUM_003_excludes_message_and_variable_value_columns(self):
        detailed = sut.generate_detailed_report(_make_comparison_item())
        summary = sut.generate_rule_summary(detailed)
        for col in ("Expected Variable", "P21 Variable", "Kwalify Variable",
                    "Expected Message", "P21 Message", "Kwalify Message"):
            assert col not in summary.columns

    def test_SUM_004_row_count_matches_detailed_report(self):
        comparison = {
            **_make_comparison_item(domain="AE", rule_id="CK0001"),
            **_make_comparison_item(domain="DM", rule_id="CK0002"),
        }
        detailed = sut.generate_detailed_report(comparison)
        summary = sut.generate_rule_summary(detailed)
        assert len(summary) == len(detailed)

    def test_SUM_005_status_values_are_preserved_from_detailed_report(self):
        detailed = sut.generate_detailed_report(_make_comparison_item(id_p21="N"))
        summary = sut.generate_rule_summary(detailed)
        assert summary.iloc[0]["Status"] == "Fail"

    def test_SUM_006_returns_a_copy_not_a_view(self):
        detailed = sut.generate_detailed_report(_make_comparison_item())
        summary = sut.generate_rule_summary(detailed)
        summary.iloc[0, summary.columns.get_loc("Status")] = "MUTATED"
        assert detailed.iloc[0]["Status"] != "MUTATED"


# ===========================================================
# SUM-007 – SUM-020  generate_batch_summary
# ===========================================================

class TestGenerateBatchSummary:

    def test_SUM_007_target_rules_equals_batch_rule_count(self):
        detailed = sut.generate_detailed_report(_make_comparison_item())
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        assert _metric(summary, "Target Rules") == 1

    def test_SUM_008_missed_target_rules_counts_batch_rules_not_triggered(self):
        detailed = sut.generate_detailed_report(_make_comparison_item())
        summary = sut.generate_batch_summary(_batch_df(["CK0001", "CK0099"]), detailed)
        assert _metric(summary, "Missed Target Rules") == 1

    def test_SUM_009_additional_rules_counts_triggered_rules_not_in_batch(self):
        detailed = sut.generate_detailed_report(_make_comparison_item())
        summary = sut.generate_batch_summary(_batch_df(["CK0099"]), detailed)
        assert _metric(summary, "Additional Rules") == 1

    def test_SUM_010_total_rules_is_triggered_target_plus_additional(self):
        comparison = {
            **_make_comparison_item(domain="AE", rule_id="CK0001"),
            **_make_comparison_item(domain="DM", rule_id="CK0002"),
        }
        detailed = sut.generate_detailed_report(comparison)
        # CK0001 is target, CK0002 is additional
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        assert _metric(summary, "Total Rules") == 2

    def test_SUM_011_rule_pass_counts_rules_without_fail_status(self):
        detailed = sut.generate_detailed_report(_make_comparison_item())
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        assert _metric(summary, "Rule Pass") == 1

    def test_SUM_012_rule_pass_includes_pass_warning_status(self):
        detailed = sut.generate_detailed_report(_make_comparison_item(p21_var="AETERM"))
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        assert _metric(summary, "Rule Pass") == 1

    def test_SUM_013_rule_fail_counts_rules_with_fail_status(self):
        detailed = sut.generate_detailed_report(_make_comparison_item(id_p21="N"))
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        assert _metric(summary, "Rule Fail") == 1

    def test_SUM_014_rule_id_missing_in_p21_count(self):
        detailed = sut.generate_detailed_report(_make_comparison_item(id_p21="N"))
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        assert _metric(summary, "Rule ID Missing in P21") == 1

    def test_SUM_015_rule_id_missing_in_kwalify_count(self):
        detailed = sut.generate_detailed_report(_make_comparison_item(id_k="N"))
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        assert _metric(summary, "Rule ID Missing in Kwalify") == 1

    def test_SUM_016_multi_domain_rule_fail_escalates_to_fail_when_any_domain_fails(self):
        comparison = {
            ("AE", "CK0001"): {
                "domain": "AE", "rule_id": "CK0001",
                "id_k": "Y", "id_p21": "N",
                "p21_records": 0, "kwalify_records": 1,
                "p21_severity": "", "kwalify_severity": "VIOLATION",
            },
            ("DM", "CK0001"): {
                "domain": "DM", "rule_id": "CK0001",
                "id_k": "Y", "id_p21": "Y",
                "p21_records": 1, "kwalify_records": 1,
                "p21_severity": "VIOLATION", "kwalify_severity": "VIOLATION",
            },
        }
        detailed = sut.generate_detailed_report(comparison)
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        assert _metric(summary, "Rule Fail") == 1

    def test_SUM_017_multi_domain_rule_pass_warning_does_not_override_existing_fail(self):
        comparison = {
            ("AE", "CK0001"): {
                "domain": "AE", "rule_id": "CK0001",
                "id_k": "Y", "id_p21": "N",
                "p21_records": 0, "kwalify_records": 1,
                "p21_severity": "", "kwalify_severity": "VIOLATION",
            },
            ("DM", "CK0001"): {
                "domain": "DM", "rule_id": "CK0001",
                "id_k": "Y", "id_p21": "Y",
                "p21_records": 1, "kwalify_records": 1,
                "p21_severity": "WARNING", "kwalify_severity": "VIOLATION",
            },
        }
        detailed = sut.generate_detailed_report(comparison)
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        assert _metric(summary, "Rule Fail") == 1

    def test_SUM_018_summary_contains_exactly_eight_metric_rows(self):
        detailed = sut.generate_detailed_report(_make_comparison_item())
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        assert len(summary) == 8

    def test_SUM_019_all_metrics_zero_when_detailed_report_is_empty(self):
        detailed = _detailed_report_schema()
        summary = sut.generate_batch_summary(_batch_df([]), detailed)
        for metric in (
            "Missed Target Rules", "Additional Rules", "Total Rules",
            "Rule Pass", "Rule Fail",
            "Rule ID Missing in P21", "Rule ID Missing in Kwalify",
        ):
            assert _metric(summary, metric) == 0

    def test_SUM_020_missing_p21_flag_aggregated_across_domains_for_same_rule(self):
        comparison = {
            ("AE", "CK0001"): {
                "domain": "AE", "rule_id": "CK0001",
                "id_k": "Y", "id_p21": "N",
                "p21_records": 0, "kwalify_records": 1,
                "p21_severity": "", "kwalify_severity": "VIOLATION",
            },
            ("DM", "CK0001"): {
                "domain": "DM", "rule_id": "CK0001",
                "id_k": "Y", "id_p21": "Y",
                "p21_records": 1, "kwalify_records": 1,
                "p21_severity": "VIOLATION", "kwalify_severity": "VIOLATION",
            },
        }
        detailed = sut.generate_detailed_report(comparison)
        summary = sut.generate_batch_summary(_batch_df(["CK0001"]), detailed)
        # CK0001 is missing in P21 for at least one domain → count = 1
        assert _metric(summary, "Rule ID Missing in P21") == 1


# ===========================================================
# META-001 – META-010  generate_metadata_report
# ===========================================================

class TestGenerateMetadataReport:

    def test_META_001_returns_empty_dataframe_when_no_metadata_rows_in_kwalify(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["AE"],
            "Rule ID": ["CK0001"],
            "Rule Name": ["AE Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": [], "Source": []})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert result.empty

    def test_META_002_returns_one_row_per_metadata_rule(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA", "METADATA"],
            "Rule ID": ["CK0001", "CK0002"],
            "Rule Name": ["DM Rule", "AE Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": [], "Source": []})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert len(result) == 2

    def test_META_003_present_in_p21_is_yes_when_rule_found_in_p21_summary(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA"],
            "Rule ID": ["CK0001"],
            "Rule Name": ["AE Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": ["CK0001"], "Source": ["AE"]})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert result.iloc[0]["Present in P21"] == "Yes"

    def test_META_004_present_in_p21_is_no_when_rule_not_found_in_p21_summary(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA"],
            "Rule ID": ["CK0099"],
            "Rule Name": ["DM Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": ["CK0001"], "Source": ["AE"]})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert result.iloc[0]["Present in P21"] == "No"

    def test_META_005_domain_extracted_from_first_word_of_rule_name(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA"],
            "Rule ID": ["CK0001"],
            "Rule Name": ["DM Date Check"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": [], "Source": []})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert result.iloc[0]["Domain"] == "DM"

    def test_META_006_domain_is_uppercased(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA"],
            "Rule ID": ["CK0001"],
            "Rule Name": ["ae date check"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": [], "Source": []})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert result.iloc[0]["Domain"] == "AE"

    def test_META_007_p21_domain_is_empty_string_when_rule_not_in_p21(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA"],
            "Rule ID": ["CK0099"],
            "Rule Name": ["DM Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": ["CK0001"], "Source": ["AE"]})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert result.iloc[0]["P21 Domain"] == ""

    def test_META_008_p21_domain_contains_normalized_source_domain(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA"],
            "Rule ID": ["CK0001"],
            "Rule Name": ["AE Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": ["CK0001"], "Source": ["AE"]})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert result.iloc[0]["P21 Domain"] == "AE"

    def test_META_009_p21_domain_maps_global_to_study(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA"],
            "Rule ID": ["CK0001"],
            "Rule Name": ["AE Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": ["CK0001"], "Source": ["GLOBAL"]})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert result.iloc[0]["P21 Domain"] == "STUDY"

    def test_META_010_p21_domain_deduplicates_and_sorts_multiple_sources(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA"],
            "Rule ID": ["CK0001"],
            "Rule Name": ["AE Rule"],
        })
        p21_summary = pd.DataFrame({
            "Pinnacle 21 ID": ["CK0001", "CK0001", "CK0001"],
            "Source": ["DM", "AE", "AE"],
        })
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert result.iloc[0]["P21 Domain"] == "AE, DM"

    def test_META_011_output_contains_required_columns(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA"],
            "Rule ID": ["CK0001"],
            "Rule Name": ["AE Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": [], "Source": []})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert set(result.columns) == {"Rule ID", "Domain", "Present in P21", "P21 Domain"}

    def test_META_012_rule_id_is_normalized_to_uppercase(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["METADATA"],
            "Rule ID": ["ck0001"],
            "Rule Name": ["AE Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": [], "Source": []})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert result.iloc[0]["Rule ID"] == "CK0001"

    def test_META_013_metadata_detection_is_case_insensitive(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["metadata"],
            "Rule ID": ["CK0001"],
            "Rule Name": ["AE Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": [], "Source": []})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert not result.empty

    def test_META_014_non_metadata_rows_are_excluded_from_output(self):
        k_summary = pd.DataFrame({
            "Domain(s) Affected": ["AE", "METADATA"],
            "Rule ID": ["CK0001", "CK0002"],
            "Rule Name": ["AE Rule", "DM Rule"],
        })
        p21_summary = pd.DataFrame({"Pinnacle 21 ID": [], "Source": []})
        result = sut.generate_metadata_report(k_summary, p21_summary)
        assert len(result) == 1
        assert result.iloc[0]["Rule ID"] == "CK0002"


# ===========================================================
# CMP-075  compare_reports — public API integration
# ===========================================================

class TestCompareReports:

    def test_CMP_075_returns_all_five_expected_keys(self):
        k_summary = pd.DataFrame(columns=[
            "Domain(s) Affected", "Rule ID", "Error Message",
            "Severity", "Affected Records", "Rule Name",
        ])
        k_details = pd.DataFrame(columns=["Domain", "Rule ID", "Variable"])
        p21_summary = pd.DataFrame(columns=[
            "Source", "Pinnacle 21 ID", "Message", "Severity", "Found",
        ])
        p21_details = pd.DataFrame(columns=["Domain", "Pinnacle 21 ID", "Variables"])
        detailed_report = _detailed_report_schema()

        with patch("comparison.read_batch_sheet", return_value=pd.DataFrame({"Rule ID": []})), \
             patch("comparison.read_kwalify_report", return_value=(k_summary, k_details)), \
             patch("comparison.read_p21_report", return_value=(p21_summary, p21_details)), \
             patch("comparison.read_rule_master", return_value=pd.DataFrame({
                 "Rule ID": [], "Target Variables": [], "Rule Message": [],
             })), \
             patch("comparison.generate_detailed_report", return_value=detailed_report):
            result = sut.compare_reports("batch.xlsx", "B01", "k.xlsx", "p21.xlsx")

        assert set(result.keys()) == {
            "interpretation", "batch_summary", "rule_summary",
            "detailed_report", "metadata_report",
        }

    def test_CMP_076_delegates_to_read_batch_sheet_with_correct_args(self):
        k_summary = pd.DataFrame(columns=[
            "Domain(s) Affected", "Rule ID", "Error Message",
            "Severity", "Affected Records", "Rule Name",
        ])
        k_details = pd.DataFrame(columns=["Domain", "Rule ID", "Variable"])
        p21_summary = pd.DataFrame(columns=[
            "Source", "Pinnacle 21 ID", "Message", "Severity", "Found",
        ])
        p21_details = pd.DataFrame(columns=["Domain", "Pinnacle 21 ID", "Variables"])
        detailed_report = _detailed_report_schema()

        with patch("comparison.read_batch_sheet", return_value=pd.DataFrame({"Rule ID": []})) as mock_rbs, \
             patch("comparison.read_kwalify_report", return_value=(k_summary, k_details)), \
             patch("comparison.read_p21_report", return_value=(p21_summary, p21_details)), \
             patch("comparison.read_rule_master", return_value=pd.DataFrame({
                 "Rule ID": [], "Target Variables": [], "Rule Message": [],
             })), \
             patch("comparison.generate_detailed_report", return_value=detailed_report):
            sut.compare_reports("batch.xlsx", "B01", "k.xlsx", "p21.xlsx")

        mock_rbs.assert_called_once_with("batch.xlsx", "B01")

    def test_CMP_077_delegates_to_read_kwalify_report_with_correct_args(self):
        k_summary = pd.DataFrame(columns=[
            "Domain(s) Affected", "Rule ID", "Error Message",
            "Severity", "Affected Records", "Rule Name",
        ])
        k_details = pd.DataFrame(columns=["Domain", "Rule ID", "Variable"])
        p21_summary = pd.DataFrame(columns=[
            "Source", "Pinnacle 21 ID", "Message", "Severity", "Found",
        ])
        p21_details = pd.DataFrame(columns=["Domain", "Pinnacle 21 ID", "Variables"])
        detailed_report = _detailed_report_schema()

        with patch("comparison.read_batch_sheet", return_value=pd.DataFrame({"Rule ID": []})), \
             patch("comparison.read_kwalify_report", return_value=(k_summary, k_details)) as mock_rkr, \
             patch("comparison.read_p21_report", return_value=(p21_summary, p21_details)), \
             patch("comparison.read_rule_master", return_value=pd.DataFrame({
                 "Rule ID": [], "Target Variables": [], "Rule Message": [],
             })), \
             patch("comparison.generate_detailed_report", return_value=detailed_report):
            sut.compare_reports("batch.xlsx", "B01", "k.xlsx", "p21.xlsx")

        mock_rkr.assert_called_once_with("k.xlsx")

    def test_CMP_078_delegates_to_read_p21_report_with_correct_args(self):
        k_summary = pd.DataFrame(columns=[
            "Domain(s) Affected", "Rule ID", "Error Message",
            "Severity", "Affected Records", "Rule Name",
        ])
        k_details = pd.DataFrame(columns=["Domain", "Rule ID", "Variable"])
        p21_summary = pd.DataFrame(columns=[
            "Source", "Pinnacle 21 ID", "Message", "Severity", "Found",
        ])
        p21_details = pd.DataFrame(columns=["Domain", "Pinnacle 21 ID", "Variables"])
        detailed_report = _detailed_report_schema()

        with patch("comparison.read_batch_sheet", return_value=pd.DataFrame({"Rule ID": []})), \
             patch("comparison.read_kwalify_report", return_value=(k_summary, k_details)), \
             patch("comparison.read_p21_report", return_value=(p21_summary, p21_details)) as mock_rpr, \
             patch("comparison.read_rule_master", return_value=pd.DataFrame({
                 "Rule ID": [], "Target Variables": [], "Rule Message": [],
             })), \
             patch("comparison.generate_detailed_report", return_value=detailed_report):
            sut.compare_reports("batch.xlsx", "B01", "k.xlsx", "p21.xlsx")

        mock_rpr.assert_called_once_with("p21.xlsx")

    def test_CMP_079_delegates_to_read_rule_master_with_batch_excel(self):
        k_summary = pd.DataFrame(columns=[
            "Domain(s) Affected", "Rule ID", "Error Message",
            "Severity", "Affected Records", "Rule Name",
        ])
        k_details = pd.DataFrame(columns=["Domain", "Rule ID", "Variable"])
        p21_summary = pd.DataFrame(columns=[
            "Source", "Pinnacle 21 ID", "Message", "Severity", "Found",
        ])
        p21_details = pd.DataFrame(columns=["Domain", "Pinnacle 21 ID", "Variables"])
        detailed_report = _detailed_report_schema()

        with patch("comparison.read_batch_sheet", return_value=pd.DataFrame({"Rule ID": []})), \
             patch("comparison.read_kwalify_report", return_value=(k_summary, k_details)), \
             patch("comparison.read_p21_report", return_value=(p21_summary, p21_details)), \
             patch("comparison.read_rule_master", return_value=pd.DataFrame({
                 "Rule ID": [], "Target Variables": [], "Rule Message": [],
             })) as mock_rrm, \
             patch("comparison.generate_detailed_report", return_value=detailed_report):
            sut.compare_reports("batch.xlsx", "B01", "k.xlsx", "p21.xlsx")

        mock_rrm.assert_called_once_with("batch.xlsx")

    def test_CMP_080_interpretation_key_contains_a_dataframe(self):
        k_summary = pd.DataFrame(columns=[
            "Domain(s) Affected", "Rule ID", "Error Message",
            "Severity", "Affected Records", "Rule Name",
        ])
        k_details = pd.DataFrame(columns=["Domain", "Rule ID", "Variable"])
        p21_summary = pd.DataFrame(columns=[
            "Source", "Pinnacle 21 ID", "Message", "Severity", "Found",
        ])
        p21_details = pd.DataFrame(columns=["Domain", "Pinnacle 21 ID", "Variables"])
        detailed_report = _detailed_report_schema()

        with patch("comparison.read_batch_sheet", return_value=pd.DataFrame({"Rule ID": []})), \
             patch("comparison.read_kwalify_report", return_value=(k_summary, k_details)), \
             patch("comparison.read_p21_report", return_value=(p21_summary, p21_details)), \
             patch("comparison.read_rule_master", return_value=pd.DataFrame({
                 "Rule ID": [], "Target Variables": [], "Rule Message": [],
             })), \
             patch("comparison.generate_detailed_report", return_value=detailed_report):
            result = sut.compare_reports("batch.xlsx", "B01", "k.xlsx", "p21.xlsx")

        assert isinstance(result["interpretation"], pd.DataFrame)
        assert not result["interpretation"].empty


# ===========================================================
# Helper used by generate_batch_summary tests
# ===========================================================

def _metric(summary_df, metric_name):
    """Return the Value for a named metric row."""
    return summary_df[summary_df["Metric"] == metric_name].iloc[0]["Value"]
