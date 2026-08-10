"""
test_browser.py

Unit tests for core.browser.Browser
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

from core.browser import Browser


# ==========================================================
# Browser Initialization
# ==========================================================

def test_browser_init_creates_download_folder(tmp_path):
    """
    Verify download folder is created during initialization.
    """

    download_folder = tmp_path / "downloads"

    assert not download_folder.exists()

    browser = Browser(download_folder)

    assert browser.download_folder == download_folder
    assert download_folder.exists()


# ==========================================================
# get_driver()
# ==========================================================

@patch("core.browser.webdriver.Chrome")
def test_get_driver_returns_driver(mock_chrome, tmp_path):
    """
    Verify Chrome driver object is returned.
    """

    mock_driver = MagicMock()
    mock_chrome.return_value = mock_driver

    browser = Browser(tmp_path)

    driver = browser.get_driver()

    assert driver == mock_driver
    mock_chrome.assert_called_once()


@patch("core.browser.webdriver.Chrome")
def test_get_driver_sets_page_load_timeout(mock_chrome, tmp_path):
    """
    Verify page load timeout is configured.
    """

    mock_driver = MagicMock()
    mock_chrome.return_value = mock_driver

    browser = Browser(tmp_path)

    browser.get_driver()

    mock_driver.set_page_load_timeout.assert_called_once()


@patch("core.browser.webdriver.Chrome")
def test_get_driver_maximizes_window(mock_chrome, tmp_path):
    """
    Verify browser window is maximized.
    """

    mock_driver = MagicMock()
    mock_chrome.return_value = mock_driver

    browser = Browser(tmp_path)

    browser.get_driver()

    mock_driver.maximize_window.assert_called_once()


@patch("core.browser.webdriver.Chrome")
def test_get_driver_sets_download_behavior(mock_chrome, tmp_path):
    """
    Verify Chrome DevTools download behavior is configured.
    """

    mock_driver = MagicMock()
    mock_chrome.return_value = mock_driver

    browser = Browser(tmp_path)

    browser.get_driver()

    assert mock_driver.execute_cdp_cmd.call_count == 2

    mock_driver.execute_cdp_cmd.assert_any_call(
        "Page.setDownloadBehavior",
        {
            "behavior": "allow",
            "downloadPath": str(tmp_path.resolve()),
        },
    )

    mock_driver.execute_cdp_cmd.assert_any_call(
        "Browser.setDownloadBehavior",
        {
            "behavior": "allow",
            "downloadPath": str(tmp_path.resolve()),
            "eventsEnabled": True,
        },
    )


@patch("core.browser.webdriver.Chrome")
def test_get_driver_chrome_called_with_options(mock_chrome, tmp_path):
    """
    Verify webdriver.Chrome is created with Chrome options.
    """

    mock_driver = MagicMock()
    mock_chrome.return_value = mock_driver

    browser = Browser(tmp_path)

    browser.get_driver()

    args, kwargs = mock_chrome.call_args

    assert "options" in kwargs
    assert kwargs["options"] is not None


# ==========================================================
# close_driver()
# ==========================================================

def test_close_driver_calls_quit():
    """
    Verify driver.quit() is called.
    """

    driver = MagicMock()

    Browser.close_driver(driver)

    driver.quit.assert_called_once()


def test_close_driver_none():
    """
    Verify None can be passed safely.
    """

    Browser.close_driver(None)


def test_close_driver_false():
    """
    Verify False value does not raise exception.
    """

    Browser.close_driver(False)