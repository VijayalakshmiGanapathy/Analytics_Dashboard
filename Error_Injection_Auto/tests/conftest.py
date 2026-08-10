"""
conftest.py

Shared pytest fixtures for the SDTM Error Injection Automation project.
"""

from pathlib import Path
from unittest.mock import MagicMock

import pandas as pd
import pytest


# ==========================================================
# Temporary Batch Folder
# ==========================================================

@pytest.fixture
def temp_batch_folder(tmp_path):
    """
    Creates the same folder structure as the application.

    data/
        batches/
            B01_DM_dates/
                Original_data/
                Imputed_data/
                P21_reports/
    """

    batch = (
        tmp_path /
        "data" /
        "batches" /
        "B01_DM_dates"
    )

    batch.mkdir(parents=True)

    (batch / "Original_data").mkdir()
    (batch / "Imputed_data").mkdir()
    (batch / "P21_reports").mkdir()

    return batch


# ==========================================================
# Sample Batch DataFrame
# ==========================================================

@pytest.fixture
def sample_batch_dataframe():

    return pd.DataFrame(
        {
            "Batch": [
                "B01_DM_dates",
                "B01_DM_dates",
                "B02_AE",
            ],
            "Host Generator Key": [
                "dm_key",
                "dm_key",
                "ae_key",
            ],
            "Rule ID": [
                "CG0001",
                "CG0002",
                "CG0003",
            ],
        }
    )


# ==========================================================
# Empty DataFrame
# ==========================================================

@pytest.fixture
def empty_dataframe():

    return pd.DataFrame(
        columns=[
            "Batch",
            "Host Generator Key",
            "Rule ID",
        ]
    )


# ==========================================================
# Mock Selenium Driver
# ==========================================================

@pytest.fixture
def mock_driver():

    driver = MagicMock()

    driver.get = MagicMock()
    driver.quit = MagicMock()
    driver.execute_script = MagicMock()
    driver.execute_cdp_cmd = MagicMock()
    driver.maximize_window = MagicMock()
    driver.set_page_load_timeout = MagicMock()

    return driver


# ==========================================================
# Mock Selenium Element
# ==========================================================

@pytest.fixture
def mock_element():

    element = MagicMock()

    element.click = MagicMock()
    element.send_keys = MagicMock()
    element.clear = MagicMock()

    element.text = "Sample"

    return element


# ==========================================================
# Sample Batch Information
# ==========================================================

@pytest.fixture
def sample_batch_info(temp_batch_folder):

    return {

        "batch_name": "B01_DM_dates",

        "batch_folder": temp_batch_folder,

        "original_data":
            temp_batch_folder / "Original_data",

        "imputed_data":
            temp_batch_folder / "Imputed_data",

        "p21_reports":
            temp_batch_folder / "P21_reports",

        "host_generator_key":
            "dm_key",

        "rule_ids": [
            "CG0001",
            "CG0002",
        ],

        "rule_count": 2,

        "csv_files": [],
    }


# ==========================================================
# Sample CSV Files
# ==========================================================

@pytest.fixture
def sample_csv_files(temp_batch_folder):

    original = temp_batch_folder / "Original_data"

    file1 = original / "DM.csv"
    file2 = original / "SUPPDM.csv"

    file1.write_text("USUBJID")
    file2.write_text("USUBJID")

    return [file1, file2]


# ==========================================================
# Sample Manifest
# ==========================================================

@pytest.fixture
def sample_manifest(temp_batch_folder):

    manifest = temp_batch_folder / "manifest_B01.json"

    manifest.write_text(
        """
{
    "status": "SUCCESS"
}
"""
    )

    return manifest


# ==========================================================
# Fake Download Folder
# ==========================================================

@pytest.fixture
def download_folder(tmp_path):

    folder = tmp_path / "downloads"

    folder.mkdir()

    return folder


# ==========================================================
# Mock Logger
# ==========================================================

@pytest.fixture
def mock_logger(monkeypatch):

    monkeypatch.setattr(
        "core.logger.info",
        MagicMock(),
    )

    monkeypatch.setattr(
        "core.logger.success",
        MagicMock(),
    )

    monkeypatch.setattr(
        "core.logger.warning",
        MagicMock(),
    )

    monkeypatch.setattr(
        "core.logger.error",
        MagicMock(),
    )


# ==========================================================
# Fake Timer
# ==========================================================

@pytest.fixture
def fake_time(monkeypatch):

    counter = [100]

    def fake():

        counter[0] += 1

        return counter[0]

    monkeypatch.setattr(
        "time.time",
        fake,
    )