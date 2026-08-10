# tests/conftest.py
"""
Shared pytest fixtures for TrialGen Automation unit tests.
This file provides mock objects and temporary fixtures used
across all test modules.
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock

import pandas as pd
import pytest

# Ensure the project root is on sys.path for imports from tests
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


@pytest.fixture
def mock_driver():
    """Mock Selenium WebDriver for browser automation tests"""
    driver = MagicMock()
    driver.get = MagicMock()
    driver.execute_script = MagicMock(return_value=None)
    driver.quit = MagicMock()
    driver.set_page_load_timeout = MagicMock()
    driver.maximize_window = MagicMock()
    driver.find_element = MagicMock()
    driver.find_elements = MagicMock(return_value=[])
    driver.switch_to = MagicMock()
    driver.switch_to.alert = MagicMock()
    driver.switch_to.frame = MagicMock()
    return driver


@pytest.fixture
def mock_excel_data():
    """Sample Excel data for batch_manager tests.

    This fixture uses realistic batch and rule patterns based on
    Error_Injector_Working_Rule_Batches.xlsx data.
    """
    return pd.DataFrame(
        {
            "Batch": ["B01_DM_dates", "B17_Mixed", "B26_isolated"],
            "Host Generator Key": [
                "oncology_nsclc",
                "cardiovascular_hfpef",
                "infectious_disease_covid",
            ],
            "Rule ID": ["SD1001", "SD1002", "SD1003"],
        }
    )


@pytest.fixture
def temp_batch_folder(tmpdir):
    """Temporary batch folder with subdirectories for file operation tests"""
    batch_folder = Path(tmpdir) / "batch"
    batch_folder.mkdir(parents=True, exist_ok=True)
    (batch_folder / "Original_Data").mkdir(exist_ok=True)
    (batch_folder / "logs").mkdir(exist_ok=True)
    return batch_folder


@pytest.fixture
def mock_batch_info():
    """Sample batch info dictionary for batch processing tests"""
    return {
        "batch_name": "B01_DM_dates",
        "batch_folder": Path("test_batch"),
        "original_data": Path("test_batch/Original_Data"),
        "log_folder": Path("test_batch/logs"),
        "zip_file": Path("test_batch/trialgen_B01_DM_dates.zip"),
        "host_generator_key": "oncology_nsclc",
        "rule_ids": ["SD1001", "SD1002"],
        "rule_count": 2,
    }
