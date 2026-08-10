"""
test_downloader.py

Unit tests for core.downloader.Downloader
"""

from unittest.mock import MagicMock, patch

import pytest

from core.downloader import Downloader


# ==========================================================
# get_batch_prefix()
# ==========================================================

def test_get_batch_prefix(temp_batch_folder):

    downloader = Downloader()

    assert downloader.get_batch_prefix(temp_batch_folder) == "B01"


# ==========================================================
# wait_for_file()
# ==========================================================

def test_wait_for_file_success(temp_batch_folder):

    downloader = Downloader()

    file = temp_batch_folder / "manifest.json"

    file.write_text("{}")

    result = downloader.wait_for_file(
        temp_batch_folder,
        "*.json",
        timeout=2,
    )

    assert result == file


def test_wait_for_file_timeout(temp_batch_folder):

    downloader = Downloader()

    with pytest.raises(TimeoutError):

        downloader.wait_for_file(
            temp_batch_folder,
            "*.json",
            timeout=1,
        )


def test_wait_for_file_ignores_crdownload(temp_batch_folder):

    downloader = Downloader()

    partial = temp_batch_folder / "download.crdownload"

    partial.write_text("temp")

    with pytest.raises(TimeoutError):

        downloader.wait_for_file(
            temp_batch_folder,
            "*.json",
            timeout=1,
        )


# ==========================================================
# process_manifest()
# ==========================================================

@patch("core.downloader.shutil.move")
@patch.object(Downloader, "wait_for_file")
def test_process_manifest(
    mock_wait,
    mock_move,
    temp_batch_folder,
):

    downloader = Downloader()

    manifest = temp_batch_folder / "manifest.json"

    manifest.write_text("{}")

    mock_wait.return_value = manifest

    downloader.process_manifest(temp_batch_folder)

    mock_move.assert_called_once_with(
        manifest,
        temp_batch_folder / "manifest_B01.json",
    )


# ==========================================================
# process_imputed_dataset()
# ==========================================================

@patch("pathlib.Path.unlink")
@patch("core.downloader.zipfile.ZipFile")
@patch("core.downloader.shutil.move")
@patch.object(Downloader, "wait_for_file")
def test_process_imputed_dataset(
    mock_wait,
    mock_move,
    mock_zip,
    mock_unlink,
    temp_batch_folder,
):

    downloader = Downloader()

    zip_file = temp_batch_folder / "dirty.zip"

    zip_file.write_text("dummy")

    mock_wait.return_value = zip_file

    archive = MagicMock()

    mock_zip.return_value.__enter__.return_value = archive

    downloader.process_imputed_dataset(
        temp_batch_folder
    )

    mock_move.assert_called_once()

    archive.extractall.assert_called_once_with(
        temp_batch_folder
    )

    assert mock_unlink.called


# ==========================================================
# process_summary_report()
# ==========================================================

@patch("core.downloader.shutil.move")
@patch.object(Downloader, "wait_for_file")
def test_process_summary_report(
    mock_wait,
    mock_move,
    temp_batch_folder,
):

    downloader = Downloader()

    report = temp_batch_folder / "export.csv"

    report.write_text("sample")

    mock_wait.return_value = report

    downloader.process_summary_report(
        temp_batch_folder
    )

    mock_move.assert_called_once_with(
        report,
        temp_batch_folder / "export_summary_B01.csv",
    )


# ==========================================================
# process_audit_report()
# ==========================================================

@patch("core.downloader.shutil.move")
@patch.object(Downloader, "wait_for_file")
def test_process_audit_report(
    mock_wait,
    mock_move,
    temp_batch_folder,
):

    downloader = Downloader()

    report = temp_batch_folder / "export.csv"

    report.write_text("sample")

    mock_wait.return_value = report

    downloader.process_audit_report(
        temp_batch_folder
    )

    mock_move.assert_called_once_with(
        report,
        temp_batch_folder / "export_audit_report_B01.csv",
    )


# ==========================================================
# Existing destination
# ==========================================================

@patch("core.downloader.shutil.move")
@patch.object(Downloader, "wait_for_file")
def test_manifest_existing_destination(
    mock_wait,
    mock_move,
    temp_batch_folder,
):

    downloader = Downloader()

    manifest = temp_batch_folder / "manifest.json"

    manifest.write_text("{}")

    destination = (
        temp_batch_folder /
        "manifest_B01.json"
    )

    destination.write_text("old")

    mock_wait.return_value = manifest

    downloader.process_manifest(
        temp_batch_folder
    )

    mock_move.assert_called_once()


# ==========================================================
# Multiple files
# ==========================================================

def test_wait_for_file_returns_latest(
    temp_batch_folder,
):

    downloader = Downloader()

    first = temp_batch_folder / "a.json"
    second = temp_batch_folder / "b.json"

    first.write_text("{}")
    second.write_text("{}")

    result = downloader.wait_for_file(
        temp_batch_folder,
        "*.json",
        timeout=2,
    )

    assert result.exists()