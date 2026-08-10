"""
Unit tests for batch_manager.py
"""

from pathlib import Path

import pytest

from core.batch_manager import BatchManager

from config import (
    DIRTY_FOLDER,
    P21_REPORT_FOLDER,
)


# ======================================================
# TC01
# Verify default configuration is loaded
# ======================================================

def test_batch_manager_default_config():
    manager = BatchManager()

    assert manager.data_folder is not None
    assert manager.run_mode is not None
    assert manager.single_batch is not None


# ======================================================
# TC02
# Verify custom run_mode overrides default
# ======================================================

def test_batch_manager_custom_run_mode():
    manager = BatchManager(run_mode="all")

    assert manager.run_mode == "all"


# ======================================================
# TC03
# Verify custom batch overrides SINGLE_BATCH
# ======================================================

def test_batch_manager_custom_batch():
    manager = BatchManager(batch="B01_DM")

    assert manager.single_batch == "B01_DM"


# ======================================================
# TC04
# Verify single mode returns selected batch
# ======================================================

def test_get_batches_single(tmp_path):
    batch = tmp_path / "B01_DM"
    batch.mkdir()

    manager = BatchManager(
        run_mode="single",
        batch="B01_DM",
    )

    # Override configured data folder
    manager.data_folder = tmp_path

    batches = manager.get_batches()

    assert len(batches) == 1
    assert batches[0] == batch


# ======================================================
# TC05
# Verify all mode returns every batch
# ======================================================

def test_get_batches_all(tmp_path):
    (tmp_path / "B01_DM").mkdir()
    (tmp_path / "B02_AE").mkdir()
    (tmp_path / "B03_LB").mkdir()

    manager = BatchManager(run_mode="all")

    manager.data_folder = tmp_path

    batches = manager.get_batches()

    assert len(batches) == 3

    expected = [
        tmp_path / "B01_DM",
        tmp_path / "B02_AE",
        tmp_path / "B03_LB",
    ]

    assert batches == expected

# ======================================================
# TC06
# Verify get_dirty_folder() returns dirty folder when CSV files exist
# ======================================================
def test_get_dirty_folder_success(tmp_path):
    batch = tmp_path / "B01_DM"
    dirty = batch / DIRTY_FOLDER

    dirty.mkdir(parents=True)

    (dirty / "DM.csv").write_text("test")

    manager = BatchManager()

    folder = manager.get_dirty_folder(batch)

    assert folder == dirty

# ======================================================
# TC07
# Verify get_dirty_folder() raises FileNotFoundError when dirty folder is missing
# ======================================================
def test_get_dirty_folder_missing(tmp_path):
    batch = tmp_path / "B01_DM"

    batch.mkdir()

    manager = BatchManager()

    with pytest.raises(FileNotFoundError):
        manager.get_dirty_folder(batch)


# ======================================================
# TC08
# Verify get_dirty_folder() raises FileNotFoundError when no CSV files exist
# ======================================================
def test_get_dirty_folder_no_csv(tmp_path):
    batch = tmp_path / "B01_DM"

    dirty = batch / DIRTY_FOLDER

    dirty.mkdir(parents=True)

    manager = BatchManager()

    with pytest.raises(FileNotFoundError):
        manager.get_dirty_folder(batch)


# ======================================================
# TC09
# Verify get_report_folder() creates report folder
# ======================================================
def test_get_report_folder(tmp_path):
    batch = tmp_path / "B01_DM"

    batch.mkdir()

    manager = BatchManager()

    report = manager.get_report_folder(batch)

    assert report.exists()
    assert report.is_dir()


# ======================================================
# TC10
# Verify get_next_run_id() returns Run1 when no reports exist
# ======================================================
def test_next_run_id_empty(tmp_path):
    manager = BatchManager()

    assert manager.get_next_run_id(tmp_path) == "Run1"


# ======================================================
# TC11
# Verify get_next_run_id() returns next available Run ID
# ======================================================
def test_next_run_id_existing(tmp_path):
    (tmp_path / "P21_B01_Run1.xlsx").touch()
    (tmp_path / "P21_B01_Run2.xlsx").touch()
    (tmp_path / "P21_B01_Run5.xlsx").touch()

    manager = BatchManager()

    assert manager.get_next_run_id(tmp_path) == "Run6"

# ======================================================
# TC12
# Verify get_next_run_id() ignores invalid report filenames
# ======================================================
def test_next_run_id_ignore_invalid(tmp_path):
    (tmp_path / "Report.xlsx").touch()
    (tmp_path / "Sample.xlsx").touch()

    manager = BatchManager()

    assert manager.get_next_run_id(tmp_path) == "Run1"


# ======================================================
# TC13
# Verify get_output_report_path() returns correct output path and Run ID
# ======================================================
def test_output_report_path(tmp_path):
    batch = tmp_path / "B01_DM"

    batch.mkdir()

    manager = BatchManager()

    output, run = manager.get_output_report_path(batch)

    assert run == "Run1"
    assert output.name.endswith(".xlsx")   

# ======================================================
# TC14
# Verify get_batch_info() returns complete batch information
# ======================================================
def test_get_batch_info(tmp_path):
    batch = tmp_path / "B01_DM"

    dirty = batch / DIRTY_FOLDER

    dirty.mkdir(parents=True)

    (dirty / "DM.csv").write_text("test")
    (dirty / "AE.csv").write_text("test")

    manager = BatchManager()

    info = manager.get_batch_info(batch)

    assert info["batch_name"] == "B01_DM"
    assert info["dataset_count"] == 2
    assert len(info["csv_files"]) == 2
    assert info["run_id"] == "Run1"


# ======================================================
# TC15
# Verify get_batch_info() returns correct dataset count
# ======================================================
def test_dataset_count(tmp_path):
    batch = tmp_path / "B01_DM"

    dirty = batch / DIRTY_FOLDER

    dirty.mkdir(parents=True)

    for i in range(5):
        (dirty / f"file{i}.csv").touch()

    manager = BatchManager()

    info = manager.get_batch_info(batch)

    assert info["dataset_count"] == 5


# ======================================================
# TC16
# Verify get_report_folder() returns existing report folder
# ======================================================
def test_report_folder_existing(tmp_path):
    batch = tmp_path / "B01_DM"

    report = batch / P21_REPORT_FOLDER

    report.mkdir(parents=True)

    manager = BatchManager()

    folder = manager.get_report_folder(batch)

    assert folder.exists()


# ======================================================
# TC17
# Verify get_dirty_folder() raises FileNotFoundError when batch folder does not exist
# ======================================================
def test_get_dirty_folder_batch_missing(tmp_path):
    batch = tmp_path / "INVALID_BATCH"

    manager = BatchManager()

    with pytest.raises(FileNotFoundError):
        manager.get_dirty_folder(batch)


# ======================================================
# TC18
# Verify get_report_folder() raises PermissionError when report folder cannot be created
# ======================================================
from unittest.mock import patch

@patch("pathlib.Path.mkdir")
def test_get_report_folder_permission_error(mock_mkdir, tmp_path):
    mock_mkdir.side_effect = PermissionError("Access denied")

    batch = tmp_path / "B01_DM"

    manager = BatchManager()

    with pytest.raises(PermissionError):
        manager.get_report_folder(batch)


# ======================================================
# TC19
# Verify get_dirty_folder() ignores non-CSV files
# ======================================================
def test_get_dirty_folder_non_csv_files(tmp_path):
    batch = tmp_path / "B01_DM"
    dirty = batch / DIRTY_FOLDER

    dirty.mkdir(parents=True)

    (dirty / "readme.txt").touch()
    (dirty / "notes.docx").touch()

    manager = BatchManager()

    with pytest.raises(FileNotFoundError):
        manager.get_dirty_folder(batch)


# ======================================================
# TC20
# Verify get_next_run_id() ignores invalid report names
# ======================================================
def test_next_run_invalid_report_names(tmp_path):
    (tmp_path / "Report.xlsx").touch()
    (tmp_path / "summary.xlsx").touch()
    (tmp_path / "sample.txt").touch()

    manager = BatchManager()

    assert manager.get_next_run_id(tmp_path) == "Run1"


# ======================================================
# TC21
# Verify get_next_run_id() ignores corrupted Run IDs
# ======================================================
def test_next_run_corrupted_run_numbers(tmp_path):
    (tmp_path / "P21_B01_RunA.xlsx").touch()
    (tmp_path / "P21_B01_RunXYZ.xlsx").touch()
    (tmp_path / "P21_B01_Run_.xlsx").touch()

    manager = BatchManager()

    assert manager.get_next_run_id(tmp_path) == "Run1"

# ======================================================
# TC22
# Verify get_batch_info() returns zero dataset count when no CSV files exist
# ======================================================
def test_get_batch_info_empty_dataset(tmp_path):
    batch = tmp_path / "B01_DM"

    dirty = batch / DIRTY_FOLDER

    dirty.mkdir(parents=True)

    manager = BatchManager()

    with pytest.raises(FileNotFoundError):
        manager.get_batch_info(batch)


# ======================================================
# TC23
# Verify get_output_report_path() returns Run2 when Run1 already exists
# ======================================================
def test_output_report_path_existing_run(tmp_path):
    batch = tmp_path / "B01_DM"

    report = batch / P21_REPORT_FOLDER

    report.mkdir(parents=True)

    (report / "P21_B01_Run1.xlsx").touch()

    manager = BatchManager()

    output_path, run_id = manager.get_output_report_path(batch)

    assert run_id == "Run2"



# ======================================================
# TC24
# Verify get_next_run_id() returns highest Run ID plus one
# ======================================================
def test_next_run_highest_number(tmp_path):
    for i in [1, 3, 5, 8]:
        (tmp_path / f"P21_B01_Run{i}.xlsx").touch()

    manager = BatchManager()

    assert manager.get_next_run_id(tmp_path) == "Run9"