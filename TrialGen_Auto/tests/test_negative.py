from unittest.mock import MagicMock, patch

import pytest

from core.browser import Browser
from core.downloader import Downloader
from core.trialgen import TrialGen
from main import main


def test_main_raises_when_continue_on_batch_failure_false(monkeypatch):
    mock_batch_manager = MagicMock()
    mock_batch_manager.get_batches.return_value = ["B01_DM_dates"]
    mock_batch_manager.get_batch_info.side_effect = ValueError("Missing batch")

    class MockBrowser:
        def __init__(self, download_folder):
            pass

        def get_driver(self):
            return MagicMock()

        @staticmethod
        def close_driver(driver):
            pass

    monkeypatch.setattr(
        "main.BatchManager",
        lambda run_mode=None, batch=None: mock_batch_manager,
    )
    monkeypatch.setattr("main.Browser", MockBrowser)
    monkeypatch.setattr(
        "main.TrialGen", lambda driver: MagicMock(run=MagicMock())
    )
    monkeypatch.setattr("main.Downloader", lambda: MagicMock())
    monkeypatch.setattr("main.CONTINUE_ON_BATCH_FAILURE", False)
    monkeypatch.setattr("main.separator", lambda: None)
    monkeypatch.setattr("main.info", lambda *args, **kwargs: None)
    monkeypatch.setattr("main.success", lambda *args, **kwargs: None)
    monkeypatch.setattr("main.section", lambda *args, **kwargs: None)
    monkeypatch.setattr("main.error", lambda *args, **kwargs: None)

    with pytest.raises(ValueError):
        main(run_mode="single", batch="B01_DM_dates")


def test_trialgen_visible_propagates_exception(monkeypatch):
    mock_driver = MagicMock()
    mock_wait = MagicMock()
    mock_wait.until.side_effect = RuntimeError("Timeout")
    monkeypatch.setattr(
        "core.trialgen.WebDriverWait", lambda driver, timeout: mock_wait
    )

    tg = TrialGen(mock_driver)

    with pytest.raises(RuntimeError):
        tg.visible(("by", "val"))


def test_trialgen_clickable_propagates_exception(monkeypatch):
    mock_driver = MagicMock()
    mock_wait = MagicMock()
    mock_wait.until.side_effect = RuntimeError("Not clickable")
    monkeypatch.setattr(
        "core.trialgen.WebDriverWait", lambda driver, timeout: mock_wait
    )

    tg = TrialGen(mock_driver)

    with pytest.raises(RuntimeError):
        tg.clickable(("by", "val"))


@patch("core.browser.webdriver.Chrome")
def test_browser_get_driver_propagates_chrome_error(mock_chrome, tmp_path):
    mock_chrome.side_effect = RuntimeError("Chrome failed")
    browser = Browser(tmp_path)

    with pytest.raises(RuntimeError):
        browser.get_driver()


def test_downloader_rename_download_overwrites_existing_destination(tmp_path):
    downloader = Downloader()
    source = tmp_path / "dataset.zip"
    source.write_text("content")
    destination = tmp_path / "trialgen_B01_DM_dates.zip"
    destination.write_text("old")

    renamed = downloader.rename_download(source, "B01_DM_dates")

    assert renamed.exists()
    assert renamed.name == "trialgen_B01_DM_dates.zip"
    assert not source.exists()
