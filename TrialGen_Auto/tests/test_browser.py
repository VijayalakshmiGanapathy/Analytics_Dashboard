from unittest.mock import MagicMock, patch

from core.browser import Browser


def test_browser_init_creates_download_folder(tmp_path):
    """Browser should create the download folder during initialization."""
    folder = tmp_path / "downloads"
    Browser(folder)
    assert folder.exists()
    assert folder.is_dir()


@patch("core.browser.webdriver.Chrome")
def test_get_driver_calls_chrome_with_options(mock_chrome, tmp_path):
    """Construct Chrome with expected download preferences.

    Verifies that the download behavior and timeouts are applied.
    """
    mock_driver = MagicMock()
    mock_driver.execute_cdp_cmd = MagicMock()
    mock_driver.set_page_load_timeout = MagicMock()
    mock_driver.maximize_window = MagicMock()
    mock_chrome.return_value = mock_driver

    browser = Browser(tmp_path)
    driver = browser.get_driver()

    mock_chrome.assert_called_once()
    assert driver is mock_driver
    mock_driver.execute_cdp_cmd.assert_any_call(
        "Page.setDownloadBehavior",
        {"behavior": "allow", "downloadPath": str(tmp_path.resolve())},
    )
    mock_driver.set_page_load_timeout.assert_called_once()
    mock_driver.maximize_window.assert_called_once()


@patch("core.browser.webdriver.Chrome")
def test_get_driver_uses_headless_flag(mock_chrome, tmp_path, monkeypatch):
    """When HEADLESS is enabled, the Chrome driver should still be created."""
    mock_driver = MagicMock()
    mock_driver.execute_cdp_cmd = MagicMock()
    mock_driver.set_page_load_timeout = MagicMock()
    mock_driver.maximize_window = MagicMock()
    mock_chrome.return_value = mock_driver

    monkeypatch.setattr("core.browser.HEADLESS", True)
    browser = Browser(tmp_path)
    browser.get_driver()

    assert mock_chrome.called


def test_close_driver_quits_driver():
    """close_driver should quit a valid driver instance."""
    driver = MagicMock()
    Browser.close_driver(driver)
    driver.quit.assert_called_once()


def test_close_driver_handles_none():
    """close_driver should safely handle None without raising errors."""
    Browser.close_driver(None)
