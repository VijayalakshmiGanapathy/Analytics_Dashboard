"""
P21_Run_Auto Configuration
"""

from pathlib import Path

# ==========================================================
# EXECUTION MODE
# ==========================================================

# Options:
#   "single" -> Process only SINGLE_BATCH
#   "all"    -> Process every batch under DATA_FOLDER
RUN_MODE = "all"

# Used only when RUN_MODE = "single"
SINGLE_BATCH = "B00_Demo"

# ==========================================================
# FOLDER STRUCTURE
# ==========================================================

DATA_FOLDER = Path(r"D:\Test Automation\Data\Batches")

DIRTY_FOLDER = "imputed"

P21_REPORT_FOLDER = "P21 Report"

LOG_FOLDER = Path("logs")

LOG_FOLDER.mkdir(exist_ok=True)

# ==========================================================
# REPORT NAMING
# ==========================================================

REPORT_PREFIX = "P21"

# Example:
# P21_B00_Run1.xlsx

# # ==========================================================
# # PINNACLE 21 CLI
# # ==========================================================

# JAVA_EXE = Path(
#     r"C:\Users\MinazSyed\AppData\Local\Programs\Pinnacle 21 Community"
#     r"\resources\app.asar.unpacked\components\java64\bin\java.exe"
# )

# P21_JAR = Path(
#     r"C:\Users\MinazSyed\AppData\Local\Programs\Pinnacle 21 Community"
#     r"\resources\app.asar.unpacked\components\lib\p21-client-1.0.8.jar"
# )

# ENGINE_VERSION = "2405.2"

# CONFIG_XML = Path(
#     r"C:\Users\MinazSyed\AppData\Local\Programs\Pinnacle 21 Community"
#     r"\resources\app.asar.unpacked\components\lib\configs"
#     r"\2405.2\SDTM-IG 3.4 (FDA).xml"
# )

# ==========================================================
# PINNACLE 21 CLI
# ==========================================================

JAVA_EXE = Path(
    r"D:\Program Files\Pinnacle 21 Community\resources\app.asar.unpacked\components\java64\bin\java.exe"
)

P21_JAR = Path(
    r"D:\Program Files\Pinnacle 21 Community"
    r"\resources\app.asar.unpacked\components\lib\p21-client-1.0.8.jar"
)

ENGINE_VERSION = "2405.2"

CONFIG_XML = Path(
    r"D:\Program Files\Pinnacle 21 Community"
    r"\resources\app.asar.unpacked\components\lib\configs"
    r"\2405.2\SDTM-IG 3.4 (FDA).xml"
)



STANDARD = "sdtm"

STANDARD_VERSION = "3.4"

# ==========================================================
# LOGGING
# ==========================================================

LOG_FILE = LOG_FOLDER / "automation.log"

MAX_LOG_SIZE_MB = 10

BACKUP_LOG_COUNT = 5

# ==========================================================
# RETRY SETTINGS (Future Enhancement)
# ==========================================================

ENABLE_RETRY = False

MAX_RETRIES = 3

RETRY_DELAY_SECONDS = 5

# ==========================================================
# CONTINUE ON FAILURE (Future Enhancement)
# ==========================================================

CONTINUE_ON_BATCH_FAILURE = True

# ==========================================================
# PERFORMANCE
# ==========================================================

CLI_TIMEOUT = None

# None = Wait indefinitely
# Example:
# CLI_TIMEOUT = 1800