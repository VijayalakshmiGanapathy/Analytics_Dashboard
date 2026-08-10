"""Analytics engine tests."""
from src.batch_analyzer import analyze_batches
from src.domain_analyzer import analyze_domains, domain_batch
from src.resolution_analyzer import analyze_resolution
from src.rule_analyzer import analyze_rules, rule_batch_matrix
from src.status_analyzer import category_counts, outcome_percentages, status_counts
from src.transformer import transform_report


def test_all_analytics(sample_frame):
    first = transform_report(sample_frame, "B01", "Run1", "one.xlsx")
    second = transform_report(sample_frame, "B02", "Run1", "two.xlsx")
    frame = __import__("pandas").concat([first, second], ignore_index=True)
    assert analyze_batches(frame)["Total_Records"].sum() == 24
    assert analyze_rules(frame)["Batches_Evaluated"].eq(2).all()
    assert analyze_domains(frame)["Total_Records"].sum() == 24
    assert domain_batch(frame).to_numpy().sum() == 24
    assert rule_batch_matrix(frame).shape == (12, 2)
    assert status_counts(frame)["Count"].sum() == 24
    assert category_counts(frame)["Count"].sum() == 24
    resolution = analyze_resolution(frame)
    assert resolution["issues_identified"] == 4
    assert resolution["resolution_rate"] == 50.0


def test_exact_status_counts_include_legacy(sample_frame):
    frame = transform_report(sample_frame, "B01", "Run1", "one.xlsx")
    frame.loc[0, "Status"] = "Legacy Status"
    result = status_counts(frame)
    assert result.set_index("Status").loc["Legacy Status", "Count"] == 1


def test_confirmed_outcome_classification_preserves_status(sample_frame):
    original = sample_frame["Status"].tolist()
    frame = transform_report(sample_frame, "B01", "Run1", "one.xlsx")
    assert frame["Status"].tolist() == original
    assert frame["Outcome"].tolist() == ["Pass"] * 7 + ["Fail"] * 3 + ["Unclassified"] * 2
    assert set(frame["Status Category"]) == {
        "Successful Comparison", "Failed Comparison", "Unclassified"}


def test_interpretation_statuses_are_successful_and_preserved():
    import pandas as pd
    statuses = ["Pass - Interpretation in mail",
                "Pass - Interpretation difference issue covered in mail",
                "Pass - Interpretation Difference"]
    source = pd.DataFrame({"Domain": ["DM"] * 3,
                           "Rule ID": ["SD1", "SD2", "SD3"],
                           "Status": statuses})
    frame = transform_report(source, "B01", "Run1", "one.xlsx")
    assert frame["Status"].tolist() == statuses
    assert frame["Outcome"].eq("Pass").all()
    assert frame["Status Category"].eq("Successful Comparison").all()


def test_outcome_percentages_exclude_unclassified_and_handle_zero(sample_frame):
    frame = transform_report(sample_frame, "B01", "Run1", "one.xlsx")
    metrics = outcome_percentages(frame)
    assert metrics == {
        "Successful Comparison": 7, "Failed Comparison": 3, "Unclassified": 2,
        "Pass %": 70.0, "Fail %": 30.0}
    only_unclassified = frame.loc[frame["Outcome"].eq("Unclassified")]
    zero = outcome_percentages(only_unclassified)
    assert zero["Pass %"] == zero["Fail %"] == 0.0


def test_group_percentages_exclude_unclassified(sample_frame):
    frame = transform_report(sample_frame, "B01", "Run1", "one.xlsx")
    for result, key in ((analyze_batches(frame), "Batch"),
                        (analyze_rules(frame), "Rule ID"),
                        (analyze_domains(frame), "Domain")):
        classified = result["Successful Comparison"] + result["Failed Comparison"]
        rows = result.loc[classified.gt(0)]
        assert (rows["Pass %"] + rows["Fail %"]).round(10).eq(100).all(), key
        assert result[["Pass %", "Fail %"]].notna().all().all(), key


def test_only_three_high_level_categories(sample_frame):
    frame = transform_report(sample_frame, "B01", "Run1", "one.xlsx")
    assert category_counts(frame)["Category"].tolist() == [
        "Successful Comparison", "Failed Comparison", "Unclassified"]
