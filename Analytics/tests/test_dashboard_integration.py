"""Dashboard and complete pipeline integration tests."""
from pathlib import Path
from src.dashboard_builder import build_dashboard
from src.transformer import transform_report


def test_dashboard_is_standalone_and_interactive(tmp_path: Path, sample_frame):
    output = tmp_path / "dashboard.html"
    reference = __import__("pandas").DataFrame(
        {"Batch Code": ["B01"], "Rule ID": ["SD0000"]})
    build_dashboard(transform_report(sample_frame, "B01", "Run1", "source.xlsx"),
                    reference, output, 1)
    text = output.read_text(encoding="utf-8")
    assert "Comparison Report Analytics" in text
    assert "Export filtered CSV" in text
    assert "Rule × Batch matrix" in text
    assert "http://" not in text and "https://" not in text
    assert "Applicable but No Result" in text
    assert "updateRuleOptions" in text
    assert "Pass %" in text and "Fail %" in text
    assert "Unclassified results are excluded from the denominator" in text
    assert "Run: latest only" in text
    assert "['Batch','Rule ID','Domain','Status']" in text
    assert "function filterRows(rows)" in text
    assert "rows=filterRows(DETAILS)" in text
    assert "Status Glossary / Business Interpretation" in text
    assert "No business definition is documented in the available project material" in text
    assert 'data-tab="resolution"' not in text
    assert 'id="resolution"' not in text
    assert "Issue Resolution" not in text
    assert "Issues identified" not in text
    assert "Resolution rate" not in text
    assert "Batch-wise pending updates" not in text
    assert "Rule-wise pending updates" not in text
    expected_tabs = ["Overview", "Batch Analytics", "Rule Analytics", "Domain Analytics",
                     "Status Analytics", "Detailed Report", "Status Glossary"]
    assert [part.split(">", 1)[1].split("<", 1)[0]
            for part in text.split('<button class="tab')[1:]] == expected_tabs
    assert "'Updated'" in text and "'Update Noted'" in text
    assert "<td>Updated</td>" in text and "<td>Update Noted</td>" in text
