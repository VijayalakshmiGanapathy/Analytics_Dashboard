#test_downloder.py

import zipfile

import pytest

from core.downloader import Downloader
from pathlib import Path



def test_wait_for_download_returns_zip(tmp_path, monkeypatch):
    """wait_for_download should return the downloaded ZIP file when present."""
    batch_folder = tmp_path / "batch"
    batch_folder.mkdir()
    zip_file = batch_folder / "dataset.zip"
    zip_file.write_text("dummy")

    downloader = Downloader()
    result = downloader.wait_for_download(batch_folder, timeout=1)

    assert result == zip_file


def test_wait_for_download_raises_timeout(tmp_path):
    """Raise TimeoutError if no ZIP appears within the timeout period."""
    downloader = Downloader()
    with pytest.raises(TimeoutError):
        downloader.wait_for_download(tmp_path, timeout=0.1)


def test_rename_download_moves_file(tmp_path, monkeypatch):
    """rename_download should move the zip file to the expected target name."""
    source = tmp_path / "dataset.zip"
    source.write_text("content")
    downloader = Downloader()

    renamed = downloader.rename_download(source, "B01_DM_dates")

    assert renamed.exists()
    assert renamed.name == "trialgen_B01_DM_dates.zip"
    assert not source.exists()


def test_extract_creates_files_and_cleans_output(tmp_path):
    """Unpack the archive and place files into the output folder.

    Ensures files inside the ZIP are extracted correctly.
    """
    zip_path = tmp_path / "test.zip"
    output_folder = tmp_path / "output"
    output_folder.mkdir()
    file_inside = "data.csv"

    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr(file_inside, "a,b,c\n1,2,3")

    downloader = Downloader()
    downloader.extract(zip_path, output_folder)

    extracted_files = list(output_folder.glob("*"))
    assert any(f.name == file_inside for f in extracted_files)


def test_verify_returns_csv_files(tmp_path):
    """verify should return extracted CSV files when they exist."""
    output_folder = tmp_path / "output"
    output_folder.mkdir()
    csv_file = output_folder / "report.csv"
    csv_file.write_text("a,b,c\n1,2,3")

    downloader = Downloader()
    csv_files = downloader.verify(output_folder)

    assert csv_file in csv_files


def test_verify_raises_exception_when_no_csv(tmp_path):
    """verify should raise when no CSV files are present after extraction."""
    downloader = Downloader()
    with pytest.raises(Exception):
        downloader.verify(tmp_path)


def test_cleanup_removes_zip_file(tmp_path):
    """cleanup should delete the ZIP file if it exists."""
    zip_file = tmp_path / "dataset.zip"
    zip_file.write_text("content")

    downloader = Downloader()
    downloader.cleanup(zip_file)

    assert not zip_file.exists()

def test_wait_for_download_handles_partial_download(tmp_path, monkeypatch):
    batch = tmp_path / "batch"
    batch.mkdir()

    partial = batch / "dataset.crdownload"
    partial.write_text("downloading")

    downloader = Downloader()

    calls = {"count": 0}

    def fake_sleep(seconds):
        calls["count"] += 1

        partial.unlink()

        (batch / "dataset.zip").write_text("done")

    monkeypatch.setattr("core.downloader.time.sleep", fake_sleep)

    result = downloader.wait_for_download(batch, timeout=2)

    assert result.name == "dataset.zip"


def test_extract_removes_existing_files_and_folders(tmp_path):
    """extract should remove existing files/folders before extracting."""

    import zipfile

    output_folder = tmp_path / "output"
    output_folder.mkdir()

    # Existing file
    old_file = output_folder / "old.csv"
    old_file.write_text("old data")

    # Existing folder
    old_folder = output_folder / "temp"
    old_folder.mkdir()
    (old_folder / "dummy.txt").write_text("dummy")

    # ZIP containing new file
    zip_path = tmp_path / "dataset.zip"

    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new.csv", "a,b,c\n1,2,3")

    downloader = Downloader()
    downloader.extract(zip_path, output_folder)

    assert not old_file.exists()
    assert not old_folder.exists()
    assert (output_folder / "new.csv").exists()



def test_process_executes_complete_workflow(monkeypatch):
    """process should execute all download workflow steps."""

    downloader = Downloader()

    fake_zip = Path("dataset.zip")
    renamed_zip = Path("trialgen_B01.zip")
    expected_csv = [Path("DM.csv")]

    monkeypatch.setattr(
        downloader,
        "wait_for_download",
        lambda batch_folder: fake_zip,
    )

    monkeypatch.setattr(
        downloader,
        "rename_download",
        lambda zip_file, batch_name: renamed_zip,
    )

    monkeypatch.setattr(
        downloader,
        "extract",
        lambda zip_file, output_folder: None,
    )

    monkeypatch.setattr(
        downloader,
        "verify",
        lambda output_folder: expected_csv,
    )

    monkeypatch.setattr(
        downloader,
        "cleanup",
        lambda zip_file: None,
    )

    result = downloader.process(
        Path("batch"),
        Path("output"),
        "B01_DM_dates",
    )

    assert result == expected_csv
