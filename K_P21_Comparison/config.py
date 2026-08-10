from pathlib import Path

# ==========================================================
# Execution Mode
# ==========================================================

# "single" -> Process only SINGLE_BATCH
# "all"    -> Process every batch under DATA_FOLDER
RUN_MODE = "single"

SINGLE_BATCH = "B01_DM_dates_p1"

# ==========================================================
# Folder Structure
# ==========================================================

DATA_FOLDER = Path(r"D:\Test Automation\Data\Batches")

# ==========================================================
# Batch Configuration
# ==========================================================

ERROR_INJECTOR_BATCH_FILE = Path(r"D:\Test Automation\Data\Static\VR3_Batches.xlsx")

# ==========================================================
# Report Folder Names
# ==========================================================

KWALIFY_REPORT_FOLDER = "Kwalify Report"

P21_REPORT_FOLDER = "P21 Report"

COMPARISON_RESULT_FOLDER = "Comparison Result"

# ==========================================================
# File Naming
# ==========================================================

KWALIFY_PREFIX = "K_"

P21_PREFIX = "P21_"

COMPARISON_PREFIX = "Comparison_"

# ==========================================================
# Logging
# ==========================================================

LOG_FOLDER = Path("logs")
LOG_FOLDER.mkdir(exist_ok=True)

LOG_FILE = LOG_FOLDER / "benchmark.log"

# ==========================================================
# Legacy Compatibility
# ==========================================================

# Kept for backward compatibility.
# benchmark.py no longer uses these, but other modules may.
KWALIFY_FILE = "reports/Kwalify_Report.xlsx"
P21_FILE = "reports/P21_Report.xlsx"

OUTPUT_EXCEL = "output/Comparison_Report.xlsx"

# ==========================================================
# Comparison Settings
# ==========================================================

# Batch Excel Sheet
# Current:
#   Batches_Demo
# Future:
#   Batches
BATCH_SHEET_NAME = "B01_DM_dates_p1"

# Rule metadata sheet
RULE_MASTER_SHEET_NAME = "Rule Master (all)"

# Metadata Domain Name
METADATA_DOMAIN = "METADATA"

# P21 uses GLOBAL whereas Kwalify uses STUDY
DOMAIN_MAPPING = {
    "GLOBAL": "STUDY"
}

# Message similarity threshold
MESSAGE_MATCH_THRESHOLD = 80

# Severity Mapping
SEVERITY_MAPPING = {
    "REJECT": "VIOLATION",
    "ERROR": "VIOLATION",
    "WARNING": "WARNING",
    "NOTICE": "INFO",
}

# Detailed Report Status
STATUS_PASS = "Pass"
STATUS_FAIL = "Fail"

# Detailed Report Reasons
REASON_NO_MISMATCH = "No Mismatches"

REASON_RULE_MISSING_P21 = "Rule ID not present in P21"

REASON_RULE_MISSING_K = "Rule ID not present in Kwalify"

REASON_VARIABLE_K = "Target Variable doesn't match in Kwalify"

REASON_VARIABLE_P21 = "Target Variable doesn't match in P21"

REASON_VARIABLE_BOTH = "Target Variable doesn't match in both"

REASON_MESSAGE_K = "Rule Message doesn't match in Kwalify"

REASON_MESSAGE_P21 = "Rule Message doesn't match in P21"

REASON_MESSAGE_BOTH = "Rule Message doesn't match in both"

REASON_SEVERITY_K = "Severity doesn't match in Kwalify"

REASON_SEVERITY_P21 = "Severity doesn't match in P21"

REASON_SEVERITY_BOTH = "Severity doesn't match in both"

REASON_RECORDS = "Affected Records don't match"