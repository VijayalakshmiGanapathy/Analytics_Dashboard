from pathlib import Path
from unittest.mock import MagicMock

from main import main


def test_main_runs_successfully_for_single_batch(monkeypatch, tmp_path):
    """Execute the main workflow for a single batch without errors."""
    batch_info = {
        "batch_name": "B01_DM_dates",
        "batch_folder": tmp_path / "B01_DM_dates",
        "original_data": tmp_path / "B01_DM_dates" / "Original_Data",
        "host_generator_key": "oncology_nsclc",
        "rule_count": 1,
    }

    mock_batch_manager = MagicMock()
    mock_batch_manager.get_batches.return_value = ["B01_DM_dates"]
    mock_batch_manager.get_batch_info.return_value = batch_info

    mock_driver = MagicMock()
    created_browser = {}

    class MockBrowser:
        def __init__(self, download_folder):
            self.download_folder = download_folder
            self.driver_called = False
            created_browser["instance"] = self

        def get_driver(self):
            self.driver_called = True
            return mock_driver

        @staticmethod
        def close_driver(driver):
            return None

    mock_downloader = MagicMock()
    mock_downloader.process.return_value = [Path("dataset.csv")]

    monkeypatch.setattr(
        "main.BatchManager",
        lambda run_mode=None, batch=None: mock_batch_manager,
    )
    monkeypatch.setattr("main.Browser", MockBrowser)
    monkeypatch.setattr(
        "main.TrialGen",
        lambda driver, monitor=None: MagicMock(
            run=MagicMock()
        ),
    )
    monkeypatch.setattr("main.Downloader", lambda: mock_downloader)
    monkeypatch.setattr("main.CONTINUE_ON_BATCH_FAILURE", True)
    monkeypatch.setattr("main.separator", lambda: None)
    monkeypatch.setattr("main.info", lambda *args, **kwargs: None)
    monkeypatch.setattr("main.success", lambda *args, **kwargs: None)
    monkeypatch.setattr("main.section", lambda *args, **kwargs: None)
    monkeypatch.setattr("main.error", lambda *args, **kwargs: None)

    main(run_mode="single", batch="B01_DM_dates")

    mock_batch_manager.get_batches.assert_called_once()
    mock_batch_manager.get_batch_info.assert_called_once_with("B01_DM_dates")
    assert created_browser["instance"].driver_called is True
    mock_downloader.process.assert_called_once()


def test_main_continues_on_failure_when_configured(monkeypatch):
    """Continue processing when a batch fails and configuration allows it."""
    mock_batch_manager = MagicMock()
    mock_batch_manager.get_batches.return_value = ["B01_DM_dates"]
    mock_batch_manager.get_batch_info.side_effect = ValueError("Missing batch")

    monkeypatch.setattr(
        "main.BatchManager",
        lambda run_mode=None, batch=None: mock_batch_manager,
    )
    monkeypatch.setattr("main.Browser", lambda download_folder: MagicMock())
    monkeypatch.setattr(
        "main.TrialGen", lambda driver: MagicMock(run=MagicMock())
    )
    monkeypatch.setattr("main.Downloader", lambda: MagicMock())
    monkeypatch.setattr("main.CONTINUE_ON_BATCH_FAILURE", True)
    monkeypatch.setattr("main.separator", lambda: None)
    monkeypatch.setattr("main.info", lambda *args, **kwargs: None)
    monkeypatch.setattr("main.success", lambda *args, **kwargs: None)
    monkeypatch.setattr("main.section", lambda *args, **kwargs: None)
    monkeypatch.setattr("main.error", lambda *args, **kwargs: None)

    main(run_mode="single", batch="B01_DM_dates")

    mock_batch_manager.get_batches.assert_called_once()
    mock_batch_manager.get_batch_info.assert_called_once_with("B01_DM_dates")
