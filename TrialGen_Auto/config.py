"""
config.py

Trial Generator Automation Configuration
"""

from pathlib import Path

# ==========================================================
# Execution Mode
# ==========================================================

# "single" -> Process only SINGLE_BATCH
# "all"    -> Process every batch under DATA_FOLDER
RUN_MODE = "single"

SINGLE_BATCH = "B09_Events_AE_DS_MH_DV_p1"

# ==========================================================
# Trial Generator
# ==========================================================

TRIALGEN_URL = "http://103.189.89.119:8081/"

# Browser
HEADLESS = False

PAGE_LOAD_TIMEOUT = 60

ELEMENT_TIMEOUT = 30

DOWNLOAD_TIMEOUT = 120

# ==========================================================
# Folder Structure
# ==========================================================

DATA_FOLDER = Path(r"D:\Test Automation\Data\Batches Manual")

STATIC_FOLDER = Path(r"D:\Test Automation\Data\Static")

# Batch Workbook
BATCH_WORKBOOK = (
    STATIC_FOLDER /
    "VR3_Batches.xlsx"
)

BATCH_SHEET_NAME = "Batches"

# ==========================================================
# Output Folder Names
# ==========================================================

ORIGINAL_DATA_FOLDER = "Original_Data"

# ==========================================================
# Browser Downloads
# ==========================================================

DOWNLOAD_FOLDER = Path("downloads")

DOWNLOAD_FOLDER.mkdir(
    exist_ok=True
)

# ==========================================================
# Logging
# ==========================================================

LOG_FOLDER = Path("logs")

LOG_FOLDER.mkdir(
    exist_ok=True
)

LOG_MAX_SIZE_MB = 10

# ==========================================================
# Retry Configuration
# ==========================================================

MAX_RETRIES = 2

RETRY_WAIT_SECONDS = 5

# ==========================================================
# Selenium Waits
# ==========================================================

SHORT_WAIT = 2

MEDIUM_WAIT = 5

LONG_WAIT = 10

# ==========================================================
# Future Configuration
# ==========================================================

# Later if authentication is added
USERNAME = ""

PASSWORD = ""

# Future email notification
ENABLE_EMAIL_NOTIFICATION = False

# ==========================================================
# Trial Generation
# ==========================================================

TRIALGEN_SUBJECT_COUNT = 100

# ==========================================================
# Batch Failure
# ==========================================================

CONTINUE_ON_BATCH_FAILURE = True