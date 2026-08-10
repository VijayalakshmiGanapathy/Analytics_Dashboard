"""Central application configuration."""
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TEST_AUTOMATION_DATA_DIR = ROOT_DIR.parent / "Data"
BATCHES_DIR = TEST_AUTOMATION_DATA_DIR / "Batches"
STATIC_DIR = TEST_AUTOMATION_DATA_DIR / "Static"
REFERENCE_FILE = STATIC_DIR / "VR3_Batches.xlsx"
REFERENCE_SHEET = "Batches"
OUTPUT_DIR = TEST_AUTOMATION_DATA_DIR / "output"
LOG_DIR = ROOT_DIR / "logs"
FILE_PATTERN = "Comparison_*.xlsx"
REQUIRED_SHEETS = ("Rule Summary", "Detailed Report")
REQUIRED_COLUMNS = frozenset({"Domain", "Rule ID", "Status"})
REFERENCE_REQUIRED_COLUMNS = frozenset({"Batch", "Rule ID"})
OUTPUT_FILENAME = "analytics_dashboard.html"
CONSOLIDATED_FILENAME = "consolidated_data.xlsx"

STATUSES = (
    "Pass", "Pass (Warning)", "Cross Check With Dictionary for Results",
    "Pass Record Count Higher", "Pass Present in Metadata",
    "Pass Present in Domain", "Updated", "Pass - Interpretation in mail",
    "Pass - Interpretation difference issue covered in mail",
    "Pass - Interpretation Difference", "Fail", "Not Rule Level",
    "Update Noted", "Not in Scope", "Define.xml",
)
STATUS_OUTCOMES = {
    "Pass": "Pass",
    "Pass (Warning)": "Pass",
    "Cross Check With Dictionary for Results": "Pass",
    "Pass Record Count Higher": "Pass",
    "Pass Present in Metadata": "Pass",
    "Pass Present in Domain": "Pass",
    "Updated": "Pass",
    "Pass - Interpretation in mail": "Pass",
    "Pass - Interpretation difference issue covered in mail": "Pass",
    "Pass - Interpretation Difference": "Pass",
    "Fail": "Fail",
    "Not Rule Level": "Fail",
    "Update Noted": "Fail",
}
OUTCOME_CATEGORIES = {
    "Pass": "Successful Comparison",
    "Fail": "Failed Comparison",
    "Unclassified": "Unclassified",
}
