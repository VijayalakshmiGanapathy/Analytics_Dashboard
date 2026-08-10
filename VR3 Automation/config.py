"""
VR3 Automation Configuration
"""

from pathlib import Path
import pandas as pd

# ==========================================================
# Project Paths
# ==========================================================

ROOT_FOLDER = Path(
    r"D:\Test Automation"
)

TRIALGEN_FOLDER = (
    ROOT_FOLDER /
    "TrialGen_Auto"
)

ERROR_INJECTION_FOLDER = (
    ROOT_FOLDER /
    "Error_Injection_Auto"
)

TD_VALIDATION_FOLDER = (
    ROOT_FOLDER /
    "TD_Val_Auto"
)

P21_FOLDER = (
    ROOT_FOLDER /
    "P21_Run_Auto"
)

KWALIFY_FOLDER = (
    ROOT_FOLDER /
    "Kwalify_Run_Auto"
)

COMPARISON_FOLDER = (
    ROOT_FOLDER /
    "K_P21_Comparison"
)

DATA_FOLDER = (
    ROOT_FOLDER /
    "Data"
)

BATCHES_FOLDER = (
    DATA_FOLDER /
    "Batches"
)

WORKING_RULE_BATCHES = (
    DATA_FOLDER /
    "Static" /
    "Error_Injector_Working_Rule_Batches.xlsx"
)

# ==========================================================
# Integration Approach
# ==========================================================

APPROACH = 1

# ----------------------------------------------------------
# 1
#
# TrialGen
# ↓
# Error Injection
# ↓
# P21 Validation
# ↓
# TD Validation (Future)
# ↓
# Kwalify Validation
# ↓
# Comparison
#
# Uses:
# Error_Injector_Working_Rule_Batches.xlsx
# -> Batches sheet
# ----------------------------------------------------------

# ----------------------------------------------------------
# 2
#
# Original_Data already exists.
#
# Skip TrialGen.
#
# Error Injection
# ↓
# P21 Validation
# ↓
# TD Validation (Future)
# ↓
# Kwalify Validation
# ↓
# Comparison
#
# Uses:
# Error_Injector_Working_Rule_Batches.xlsx
# -> Batches Manual sheet
# ----------------------------------------------------------

# ----------------------------------------------------------
# 3
#
# Imputed data already exists.
#
# Skip TrialGen
# Skip Error Injection
#
# P21 Validation
# ↓
# TD Validation (Future)
# ↓
# Kwalify Validation
# ↓
# Comparison
#
# Uses:
# Error_Injector_Working_Rule_Batches.xlsx
# -> Batches Imputed sheet
# ----------------------------------------------------------


# ==========================================================
# Execution Style
# ==========================================================

STYLE = 1

# ----------------------------------------------------------
# 1
#
# Process one batch completely before moving to the next.
#
# Example:
#
# B00
#   TrialGen
#   Error Injection
#   P21
#   Kwalify
#   Comparison
#
# B01
#   TrialGen
#   Error Injection
#   ...
# ----------------------------------------------------------

# ----------------------------------------------------------
# 2
#
# Complete one step for all batches before moving
# to the next step.
#
# Example:
#
# TrialGen
#   B00
#   B01
#   B02
#
# Error Injection
#   B00
#   B01
#   B02
#
# ...
# ----------------------------------------------------------


# ==========================================================
# Batch Selection
# ==========================================================

RUN_MODE = "single"

# "single"
# "all"

SINGLE_BATCH = "B00_Demo"


# ==========================================================
# Pipeline
# ==========================================================

ENABLE_TD_VALIDATION = False

CONTINUE_ON_BATCH_FAILURE = True


# ==========================================================
# Python Executable
# ==========================================================

PYTHON_COMMAND = "py"


# ==========================================================
# Programs
# ==========================================================

PROGRAMS = {

    "TrialGen_Auto": {

        "folder": TRIALGEN_FOLDER,

        "command": "main.py",

    },

    "Error_Injection_Auto": {

        "folder": ERROR_INJECTION_FOLDER,

        "command": "main.py",

    },

    "TD_Val_Auto": {

        "folder": TD_VALIDATION_FOLDER,

        "command": "main.py",

    },

    "P21_Run_Auto": {

        "folder": P21_FOLDER,

        "command": "main.py",

    },

    "Kwalify_Run_Auto": {

        "folder": KWALIFY_FOLDER,

        "command": "main.py",

    },

    "K_P21_Comparison": {

        "folder": COMPARISON_FOLDER,

        "command": "benchmark.py",

    },

}

# ==========================================================
# Pipeline Order
# ==========================================================

PIPELINE = [

    "TrialGen_Auto",

    "Error_Injection_Auto",

    # "TD_Val_Auto",

    "P21_Run_Auto",

    "Kwalify_Run_Auto",

    "K_P21_Comparison",

]

# ==========================================================
# Logging
# ==========================================================

LOG_FOLDER = Path("logs")

LOG_FOLDER.mkdir(
    exist_ok=True
)

LOG_MAX_SIZE_MB = 10

# ==========================================================
# Batch Sheets
# ==========================================================

BATCH_SHEET = "Batches"

MANUAL_BATCH_SHEET = "Batches Manual"

IMPUTED_BATCH_SHEET = "Batches Imputed"