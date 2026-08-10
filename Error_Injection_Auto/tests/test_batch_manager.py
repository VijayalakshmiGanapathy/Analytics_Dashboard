"""
test_batch_manager.py

Unit tests for core.batch_manager.BatchManager
"""

from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

from core.batch_manager import BatchManager


# ==========================================================
# get_batches()
# ==========================================================

@patch("core.batch_manager.pd.read_excel")
def test_get_batches_all_mode(mock_read_excel, sample_batch_dataframe):
    """
    Verify all unique batches are returned in sorted order.
    """

    mock_read_excel.return_value = sample_batch_dataframe

    manager = BatchManager(run_mode="all")

    batches = manager.get_batches()

    assert batches == [
        "B01_DM_dates",
        "B02_AE",
    ]


@patch("core.batch_manager.pd.read_excel")
def test_get_batches_single_mode(mock_read_excel, sample_batch_dataframe):
    """
    Verify single mode returns only requested batch.
    """

    mock_read_excel.return_value = sample_batch_dataframe

    manager = BatchManager(
        run_mode="single",
        batch="B01_DM_dates",
    )

    assert manager.get_batches() == [
        "B01_DM_dates"
    ]


@patch("core.batch_manager.pd.read_excel")
def test_get_batches_invalid_batch(mock_read_excel, sample_batch_dataframe):
    """
    Invalid batch should raise ValueError.
    """

    mock_read_excel.return_value = sample_batch_dataframe

    manager = BatchManager(
        run_mode="single",
        batch="INVALID_BATCH",
    )

    with pytest.raises(ValueError):
        manager.get_batches()


@patch("core.batch_manager.pd.read_excel")
def test_get_batches_empty_dataframe(
    mock_read_excel,
    empty_dataframe,
):
    """
    Empty workbook should return empty list.
    """

    mock_read_excel.return_value = empty_dataframe

    manager = BatchManager(
        run_mode="all",
    )

    assert manager.get_batches() == []


# ==========================================================
# get_batch_info()
# ==========================================================

@patch("core.batch_manager.pd.read_excel")
def test_get_batch_info_success(
    mock_read_excel,
    sample_batch_dataframe,
    temp_batch_folder,
    monkeypatch,
):
    """
    Verify batch information is returned correctly.
    """

    mock_read_excel.return_value = sample_batch_dataframe

    monkeypatch.setattr(
        "core.batch_manager.DATA_FOLDER",
        temp_batch_folder.parent,
    )

    manager = BatchManager()

    info = manager.get_batch_info(
        "B01_DM_dates"
    )

    assert info["batch_name"] == "B01_DM_dates"

    assert info["host_generator_key"] == "dm_key"

    assert info["rule_count"] == 2

    assert info["rule_ids"] == [
        "CG0001",
        "CG0002",
    ]

    assert info["batch_folder"].exists()

    assert info["original_data"].exists()

    assert info["imputed_data"].exists()


@patch("core.batch_manager.pd.read_excel")
def test_get_batch_info_invalid_batch(
    mock_read_excel,
    sample_batch_dataframe,
):
    """
    Unknown batch should raise ValueError.
    """

    mock_read_excel.return_value = sample_batch_dataframe

    manager = BatchManager()

    with pytest.raises(ValueError):
        manager.get_batch_info(
            "UNKNOWN"
        )


@patch("core.batch_manager.pd.read_excel")
def test_rule_ids_are_unique(
    mock_read_excel,
):
    """
    Duplicate Rule IDs should be removed.
    """

    df = pd.DataFrame(
        {
            "Batch": [
                "B01",
                "B01",
                "B01",
            ],
            "Host Generator Key": [
                "key",
                "key",
                "key",
            ],
            "Rule ID": [
                "CG0001",
                "CG0001",
                "CG0002",
            ],
        }
    )

    mock_read_excel.return_value = df

    manager = BatchManager()

    info = manager.get_batch_info("B01")

    assert info["rule_ids"] == [
        "CG0001",
        "CG0002",
    ]


@patch("core.batch_manager.pd.read_excel")
def test_rule_ids_are_uppercase(
    mock_read_excel,
):
    """
    Rule IDs should be converted to uppercase.
    """

    df = pd.DataFrame(
        {
            "Batch": ["B01"],
            "Host Generator Key": ["key"],
            "Rule ID": ["cg0001"],
        }
    )

    mock_read_excel.return_value = df

    manager = BatchManager()

    info = manager.get_batch_info("B01")

    assert info["rule_ids"] == [
        "CG0001"
    ]


@patch("core.batch_manager.pd.read_excel")
def test_csv_files_list(
    mock_read_excel,
    sample_batch_dataframe,
    temp_batch_folder,
    monkeypatch,
):
    """
    Existing CSV files should be returned.
    """

    original = (
        temp_batch_folder /
        "Original_Data"
    )

    (original / "DM.csv").write_text("test")

    (original / "AE.csv").write_text("test")

    monkeypatch.setattr(
        "core.batch_manager.DATA_FOLDER",
        temp_batch_folder.parent,
    )

    mock_read_excel.return_value = sample_batch_dataframe

    manager = BatchManager()

    info = manager.get_batch_info(
        "B01_DM_dates"
    )

    assert len(info["csv_files"]) == 2