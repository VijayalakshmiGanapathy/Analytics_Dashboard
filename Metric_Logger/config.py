"""
Metric Logger Configuration
"""

from pathlib import Path


# ==========================================================
# Project Paths
# ==========================================================

ROOT_FOLDER = Path(
    r"D:\Test Automation"
)

DATA_FOLDER = (
    ROOT_FOLDER /
    "Data"
)

STATIC_FOLDER = (
    DATA_FOLDER /
    "Static"
)

REPORT_FILE = (
    STATIC_FOLDER /
    "Metric_Report.xlsx"
)


# ==========================================================
# Report
# ==========================================================

LOG_PREFIX = "VR3"


# ==========================================================
# Dev Server
# ==========================================================

DEV_SERVER = {

    "host": "103.189.89.119",

    "port": 22,

    "username": "deployment_user",

    "password": "Kwalify@mvp1",

}


DEV_COMMAND = (
    "top -b -n 1"
)


# ==========================================================
# Test Server
# ==========================================================

TEST_SERVER = {

    "host": "103.189.89.49",

    "port": 22,

    "username": "deployment_user",

    "password": "Kwalify@mvp1",

}


TEST_COMMAND = (
    "top -b -n 1"
)


GRAPHDB_COMMAND = (
    "curl -s http://103.189.89.49:7201/rest/monitor/infrastructure"
)

# Repository ID matches Kwalify_Run_Auto/config/constants.py's SDTM_VERSION
# ("3.4") — confirmed by live probe (2026-07-17) to be the repository that
# actually holds validation data on Test GraphDB, not the other two repos
# found there (Rules_Test_1, Test_Custom).

GRAPHDB_REPOSITORY_ID = "SDTMIG_v3-4_DATA"

GRAPHDB_REPOSITORY_COMMAND = (
    "curl -s http://103.189.89.49:7201/rest/monitor/repository/"
    f"{GRAPHDB_REPOSITORY_ID}"
)


# ==========================================================
# Disk / Network I/O
# ==========================================================
# Primary block device and NIC confirmed by live probe (2026-07-17) on both
# Dev (103.189.89.119) and Test (103.189.89.49): root is on vda1, parent
# whole-disk device vda; eth0 is the only non-loopback, non-Docker-virtual
# interface with real traffic (docker0/veth*/br-* are container-internal).

DISKSTATS_COMMAND = (
    "cat /proc/diskstats"
)

NET_DEV_COMMAND = (
    "cat /proc/net/dev"
)

PRIMARY_DISK_DEVICE = "vda"

PRIMARY_NET_INTERFACE = "eth0"


# ==========================================================
# Validation Monitoring
# ==========================================================

FIRST_CAPTURE_SECONDS = 10

CAPTURE_INTERVAL_SECONDS = 60


# ==========================================================
# Excel Sheets
# ==========================================================

INTERPRETATION_SHEET = "Interpretation"

DEV_PERFORMANCE_SHEET = "Dev Performance"

TEST_PERFORMANCE_SHEET = "Test Performance"

GRAPHDB_PERFORMANCE_SHEET = "GraphDB Performance"

BATCH_INFO_SHEET = "Batch Info"

STEP_TIMELINE_SHEET = "Step Timeline"

SUMMARY_SHEET = "Summary"

SAMPLING_CONFIG_SHEET = "Sampling Config"

THRESHOLDS_SHEET = "Thresholds"

# ==========================================================
# Report Version
# ==========================================================

METRIC_REPORT_VERSION = "1.0"