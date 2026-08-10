"""
Application configuration.

This file contains settings that may be changed frequently without
modifying the application logic.
"""

from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv(override=True)
print("Frontend Username:", os.getenv("USERNAME"))
print("Frontend Password:", os.getenv("PASSWORD"))
# ==========================================================
# Project Paths
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_ROOT = Path(r"D:\Test Automation\Data")
BATCHES_FOLDER = DATA_ROOT / "Batches"

DOWNLOAD_FOLDER = PROJECT_ROOT / "downloads"
LOG_FOLDER = PROJECT_ROOT / "logs"
REPORT_FOLDER = PROJECT_ROOT / "reports"
SCREENSHOT_FOLDER = PROJECT_ROOT / "screenshots"
CACHE_FOLDER = PROJECT_ROOT / "cache"

# ==========================================================
# Execution
# ==========================================================

RUN_MODE = "single"          # "single" or "all"

SINGLE_BATCH = "B04"

HEADLESS = True

KEEP_BROWSER_OPEN = False

# ==========================================================
# Authentication
# ==========================================================

LOGIN_REFRESH_INTERVAL = 60      # minutes

# ==========================================================
# Retry
# ==========================================================

MAX_RETRIES = 3

RETRY_DELAY = 5                  # seconds

# ==========================================================
# Validation
# ==========================================================

VALIDATION_DELAY = 10            # seconds between Convert and Validate

DOWNLOAD_TIMEOUT = 300           # seconds

# ----------------------------------------------------------
# Validate-step timeout / polling fallback.
#
# Single source of truth for ValidationManager.validate()
# (core/validation_manager.py) — change values here, not there.
#
# The backend sometimes finishes a validation run but never returns
# the HTTP response for POST /validate/ (connection stays open with
# no data). When the initial POST exceeds VALIDATE_INITIAL_TIMEOUT,
# validate() falls back to polling GET /runs/ every
# VALIDATE_POLL_INTERVAL seconds, for up to VALIDATE_POLL_MAX_WAIT
# seconds, until the completed run appears.
# ----------------------------------------------------------

VALIDATE_INITIAL_TIMEOUT = 30 * 60   # seconds to wait on the blocking POST /validate/ call

VALIDATE_POLL_INTERVAL = 60          # seconds between GET /runs/ polls during fallback

VALIDATE_POLL_MAX_WAIT = 45 * 60     # seconds total to keep polling before giving up

# ----------------------------------------------------------
# Artifact-based completion check (polling fallback only).
#
# A run_id appears in GET /runs/ as soon as validation STARTS, not when it
# finishes -- confirmed by the backend developer and by a live SSH check on
# 2026-07-24 (Kwalify_Run_Auto/PLAN.md, Gap 1). So once the polling fallback
# above finds a new run_id, we don't trust it yet: we wait for GraphDB's own
# validation output file to appear on the Test server and stop growing
# before treating the run as complete and safe to consolidate.
# ----------------------------------------------------------

KWALIFY_RESULT_PATH = "/opt/kwalify/app/PoC/PoC_1/Dev/Backend/Validation/data/result"

VALIDATION_ARTIFACT_SUFFIX = "_cleaned.ttl"    # GraphDB's validation output for the run

VALIDATION_ARTIFACT_STABILITY_WAIT = 15        # seconds between size checks; two equal reads in a row = done

VALIDATION_ARTIFACT_MAX_WAIT = 60 * 60         # seconds to wait for the artifact to appear + stabilize

# ==========================================================
# Report Downloader
# ==========================================================

DOWNLOAD_FOLDER = Path("downloads")
DOWNLOAD_FOLDER.mkdir(exist_ok=True)

FRONTEND_URL = "http://103.189.89.49:4300"

FRONTEND_USERNAME = os.getenv("USERNAME")
FRONTEND_PASSWORD = os.getenv("PASSWORD")