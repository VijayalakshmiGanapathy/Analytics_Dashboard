"""
config.py

SDTM Error Injection Automation Configuration
"""

from pathlib import Path

# ==========================================================
# Execution Mode
# ==========================================================

# "single" -> Process only SINGLE_BATCH
# "all"    -> Process every batch under DATA_FOLDER

RUN_MODE = "all"

SINGLE_BATCH = "B00_Demo"

# ==========================================================
# SDTM Error Injection Harness
# ==========================================================

INJECTION_HARNESS_URL = "http://103.189.89.119:8089/"

# ==========================================================
# Browser
# ==========================================================

HEADLESS = False

PAGE_LOAD_TIMEOUT = 60

ELEMENT_TIMEOUT = 30

DOWNLOAD_TIMEOUT = 180

# ==========================================================
# Folder Structure
# ==========================================================

DATA_FOLDER = Path(r"D:\Test Automation\Data\Batches")

STATIC_FOLDER = Path(r"D:\Test Automation\Data\Static")

# ==========================================================
# Batch Workbook
# ==========================================================

BATCH_WORKBOOK = (
    STATIC_FOLDER /
    "VR3_Batches.xlsx"
)

# Temporary until full workbook is ready
BATCH_SHEET_NAME = "Batches"

# ==========================================================
# Batch Folder Names
# ==========================================================

ORIGINAL_DATA_FOLDER = "Original_Data"

IMPUTED_DATA_FOLDER = "imputed"

# ==========================================================
# Browser Downloads
# ==========================================================

# Downloads happen directly inside each Batch folder


IMPUTED_ZIP_NAME = "imputed_dataset.zip"

# ==========================================================
# Logging
# ==========================================================

LOG_FOLDER = Path("logs")

LOG_FOLDER.mkdir(
    exist_ok=True
)

LOG_MAX_SIZE_MB = 10

# ==========================================================
# Batch Failure
# ==========================================================

CONTINUE_ON_BATCH_FAILURE = True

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
# Future Authentication
# ==========================================================

USERNAME = ""

PASSWORD = ""

# ==========================================================
# Future Notifications
# ==========================================================

ENABLE_EMAIL_NOTIFICATION = False