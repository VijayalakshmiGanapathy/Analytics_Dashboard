"""
test_injector.py

Unit tests for core.injector.Injector
"""

from unittest.mock import MagicMock, patch

import pytest

from core.injector import Injector
from locators.injection_locators import InjectionLocators


# ==========================================================
# Constructor
# ==========================================================

def test_constructor(mock_driver):

    injector = Injector(mock_driver)

    assert injector.driver == mock_driver
    assert injector.monitor is None


def test_constructor_with_monitor(mock_driver):

    monitor = MagicMock()

    injector = Injector(
        mock_driver,
        monitor,
    )

    assert injector.monitor == monitor


# ==========================================================
# visible()
# ==========================================================

@patch("core.injector.WebDriverWait")
def test_visible(mock_wait, mock_driver):

    element = MagicMock()

    mock_wait.return_value.until.return_value = element

    injector = Injector(mock_driver)

    result = injector.visible(
        InjectionLocators.FILE_UPLOAD_INPUT
    )

    assert result == element


# ==========================================================
# clickable()
# ==========================================================

@patch("core.injector.WebDriverWait")
def test_clickable(mock_wait, mock_driver):

    element = MagicMock()

    mock_wait.return_value.until.return_value = element

    injector = Injector(mock_driver)

    result = injector.clickable(
        InjectionLocators.UPLOAD_RADIO_BUTTON
    )

    assert result == element


# ==========================================================
# present()
# ==========================================================

@patch("core.injector.WebDriverWait")
def test_present(mock_wait, mock_driver):

    element = MagicMock()

    mock_wait.return_value.until.return_value = element

    injector = Injector(mock_driver)

    result = injector.present(
        InjectionLocators.FILE_UPLOAD_INPUT
    )

    assert result == element


# ==========================================================
# open()
# ==========================================================

def test_open(mock_driver):

    injector = Injector(mock_driver)

    injector.open()

    mock_driver.get.assert_called_once()

    mock_driver.maximize_window.assert_called_once()


# ==========================================================
# open_upload_page()
# ==========================================================

@patch.object(
    Injector,
    "clickable",
)
def test_open_upload_page(
    mock_clickable,
    mock_driver,
):

    button = MagicMock()

    mock_clickable.return_value = button

    injector = Injector(mock_driver)

    injector.open_upload_page()

    mock_clickable.assert_called_once_with(
        InjectionLocators.UPLOAD_RADIO_BUTTON
    )

    assert mock_driver.execute_script.call_count == 2


# ==========================================================
# upload_original_data()
# ==========================================================

@patch("core.injector.WebDriverWait")
@patch.object(
    Injector,
    "present",
)
def test_upload_original_data(
    mock_present,
    mock_wait,
    mock_driver,
    temp_batch_folder,
):

    upload = MagicMock()

    mock_present.return_value = upload

    original = (
        temp_batch_folder /
        "Original_data"
    )

    (original / "DM.csv").write_text("A")

    (original / "AE.csv").write_text("B")

    injector = Injector(mock_driver)

    injector.upload_original_data(
        original,
    )

    upload.send_keys.assert_called_once()

    args = upload.send_keys.call_args[0][0]

    assert "DM.csv" in args
    assert "AE.csv" in args


# ==========================================================
# upload_original_data()
# No CSV
# ==========================================================

def test_upload_original_data_no_csv(
    mock_driver,
    temp_batch_folder,
):

    injector = Injector(mock_driver)

    original = (
        temp_batch_folder /
        "Original_data"
    )

    with pytest.raises(FileNotFoundError):

        injector.upload_original_data(
            original,
        )

# ==========================================================
# search_rule()
# ==========================================================

@patch.object(
    Injector,
    "visible",
)
def test_search_rule(
    mock_visible,
    mock_driver,
):

    search_box = MagicMock()

    mock_visible.return_value = search_box

    injector = Injector(mock_driver)

    injector.search_rule("CG0001")

    assert search_box.send_keys.call_count == 4


# ==========================================================
# click_select_filtered()
# Success
# ==========================================================

@patch.object(
    Injector,
    "clickable",
)
def test_click_select_filtered_success(
    mock_clickable,
    mock_driver,
):

    button = MagicMock()

    mock_clickable.return_value = button

    injector = Injector(mock_driver)

    result = injector.click_select_filtered()

    assert result is True

    assert mock_driver.execute_script.call_count == 2


# ==========================================================
# click_select_filtered()
# Failure
# ==========================================================

@patch.object(
    Injector,
    "clickable",
    side_effect=Exception,
)
def test_click_select_filtered_failure(
    mock_clickable,
    mock_driver,
):

    injector = Injector(mock_driver)

    result = injector.click_select_filtered()

    assert result is False


# ==========================================================
# select_rule()
# Success
# ==========================================================

@patch.object(
    Injector,
    "click_select_filtered",
)
@patch.object(
    Injector,
    "search_rule",
)
def test_select_rule_success(
    mock_search,
    mock_click,
    mock_driver,
):

    mock_click.return_value = True

    injector = Injector(mock_driver)

    result = injector.select_rule(
        "CG0001"
    )

    mock_search.assert_called_once_with(
        "CG0001"
    )

    assert result is True


# ==========================================================
# select_rule()
# Missing
# ==========================================================

@patch.object(
    Injector,
    "click_select_filtered",
)
@patch.object(
    Injector,
    "search_rule",
)
def test_select_rule_missing(
    mock_search,
    mock_click,
    mock_driver,
):

    mock_click.return_value = False

    injector = Injector(mock_driver)

    result = injector.select_rule(
        "CG0001"
    )

    assert result is False


# ==========================================================
# select_rules()
# All Selected
# ==========================================================

@patch.object(
    Injector,
    "select_rule",
)
def test_select_rules_all_selected(
    mock_select,
    mock_driver,
):

    mock_select.return_value = True

    injector = Injector(mock_driver)

    result = injector.select_rules(
        [
            "CG0001",
            "CG0002",
            "CG0003",
        ]
    )

    assert result["selected"] == 3

    assert result["missing"] == []

    assert mock_select.call_count == 3


# ==========================================================
# select_rules()
# Some Missing
# ==========================================================

@patch.object(
    Injector,
    "select_rule",
)
def test_select_rules_missing(
    mock_select,
    mock_driver,
):

    mock_select.side_effect = [
        True,
        False,
        True,
    ]

    injector = Injector(mock_driver)

    result = injector.select_rules(
        [
            "CG0001",
            "CG0002",
            "CG0003",
        ]
    )

    assert result["selected"] == 2

    assert result["missing"] == [
        "CG0002",
    ]


# ==========================================================
# select_rules()
# Empty List
# ==========================================================

def test_select_rules_empty(
    mock_driver,
):

    injector = Injector(mock_driver)

    result = injector.select_rules([])

    assert result["selected"] == 0

    assert result["missing"] == []

# ==========================================================
# navigate()
# ==========================================================

@patch.object(
    Injector,
    "clickable",
)
def test_navigate(
    mock_clickable,
    mock_driver,
):

    button = MagicMock()

    mock_clickable.return_value = button

    injector = Injector(mock_driver)

    injector.navigate("Run")

    assert mock_driver.execute_script.call_count == 2


# ==========================================================
# open_run_page()
# ==========================================================

@patch.object(
    Injector,
    "navigate",
)
def test_open_run_page(
    mock_navigate,
    mock_driver,
):

    injector = Injector(mock_driver)

    injector.open_run_page()

    mock_navigate.assert_called_once_with("Run")


# ==========================================================
# run_injection()
# ==========================================================

@patch("core.injector.WebDriverWait")
@patch("core.injector.time.sleep")
def test_run_injection(
    mock_sleep,
    mock_wait,
    mock_driver,
):

    button = MagicMock()

    mock_wait.return_value.until.return_value = button

    injector = Injector(mock_driver)

    injector.run_injection()

    mock_driver.execute_script.assert_any_call(
        "arguments[0].scrollIntoView({block:'center'});",
        button,
    )

    mock_driver.execute_script.assert_any_call(
        "arguments[0].click();",
        button,
    )


# ==========================================================
# wait_for_results()
# ==========================================================

@patch.object(
    Injector,
    "clickable",
)
def test_wait_for_results(
    mock_clickable,
    mock_driver,
):

    mock_clickable.return_value = MagicMock()

    injector = Injector(mock_driver)

    injector.wait_for_results()

    mock_clickable.assert_called_once_with(
        InjectionLocators.DOWNLOAD_IMPUTED_DATASET_BUTTON,
        timeout=300,
    )


# ==========================================================
# open_audit_page()
# ==========================================================

@patch.object(
    Injector,
    "clickable",
)
@patch("core.injector.time.sleep")
def test_open_audit_page(
    mock_sleep,
    mock_clickable,
    mock_driver,
):

    button = MagicMock()

    mock_clickable.return_value = button

    injector = Injector(mock_driver)

    injector.open_audit_page()

    assert mock_driver.execute_script.call_count == 3


# ==========================================================
# hover_table()
# ==========================================================

@patch("core.injector.ActionChains")
@patch.object(
    Injector,
    "visible",
)
@patch("core.injector.time.sleep")
def test_hover_table(
    mock_sleep,
    mock_visible,
    mock_action,
    mock_driver,
):

    table = MagicMock()

    mock_visible.return_value = table

    injector = Injector(mock_driver)

    injector.hover_table(
        InjectionLocators.DATAFRAME
    )

    mock_action.assert_called_once_with(
        mock_driver
    )


# ==========================================================
# download_visible_table_csv()
# ==========================================================

@patch("core.injector.ActionChains")
@patch("core.injector.WebDriverWait")
@patch.object(
    Injector,
    "visible",
)
@patch("core.injector.time.sleep")
def test_download_visible_table_csv(
    mock_sleep,
    mock_visible,
    mock_wait,
    mock_action,
    mock_driver,
):

    table = MagicMock()

    button = MagicMock()

    mock_visible.return_value = table

    mock_wait.return_value.until.return_value = button

    injector = Injector(mock_driver)

    injector.download_visible_table_csv()

    assert mock_driver.execute_script.call_count == 2


# ==========================================================
# download_manifest()
# ==========================================================

@patch.object(
    Injector,
    "clickable",
)
def test_download_manifest(
    mock_clickable,
    mock_driver,
):

    button = MagicMock()

    mock_clickable.return_value = button

    injector = Injector(mock_driver)

    injector.download_manifest()

    assert mock_driver.execute_script.call_count == 2


# ==========================================================
# download_imputed_dataset()
# ==========================================================

@patch.object(
    Injector,
    "clickable",
)
def test_download_imputed_dataset(
    mock_clickable,
    mock_driver,
):

    button = MagicMock()

    mock_clickable.return_value = button

    injector = Injector(mock_driver)

    injector.download_imputed_dataset()

    assert mock_driver.execute_script.call_count == 2


# ==========================================================
# download_summary_report()
# ==========================================================

@patch.object(
    Injector,
    "download_visible_table_csv",
)
def test_download_summary_report(
    mock_download,
    mock_driver,
):

    injector = Injector(mock_driver)

    injector.download_summary_report()

    mock_download.assert_called_once()


# ==========================================================
# download_audit_report()
# ==========================================================

@patch.object(
    Injector,
    "download_visible_table_csv",
)
def test_download_audit_report(
    mock_download,
    mock_driver,
):

    injector = Injector(mock_driver)

    injector.download_audit_report()

    mock_download.assert_called_once()


# ==========================================================
# run()
# Complete Workflow
# ==========================================================

@patch.object(Injector, "open")
@patch.object(Injector, "open_upload_page")
@patch.object(Injector, "upload_original_data")
@patch.object(Injector, "select_rules")
@patch.object(Injector, "open_run_page")
@patch.object(Injector, "run_injection")
@patch.object(Injector, "wait_for_results")
@patch.object(Injector, "download_manifest")
@patch.object(Injector, "download_imputed_dataset")
@patch.object(Injector, "download_summary_report")
@patch.object(Injector, "open_audit_page")
@patch.object(Injector, "download_audit_report")
def test_run_workflow(
    mock_download_audit,
    mock_open_audit,
    mock_download_summary,
    mock_download_imputed,
    mock_download_manifest,
    mock_wait_results,
    mock_run_injection,
    mock_open_run,
    mock_select_rules,
    mock_upload,
    mock_upload_page,
    mock_open,
    mock_driver,
    temp_batch_folder,
):

    monitor = MagicMock()

    downloader = MagicMock()

    mock_select_rules.return_value = {
        "selected": 2,
        "missing": [],
    }

    injector = Injector(
        mock_driver,
        monitor=monitor,
    )

    batch_info = {
        "batch_folder": temp_batch_folder,
    }

    result = injector.run(
        batch_name="B01_DM_dates",
        original_data_folder=temp_batch_folder / "Original_data",
        rule_ids=[
            "CG0001",
            "CG0002",
        ],
        downloader=downloader,
        batch_info=batch_info,
    )

    mock_open.assert_called_once()

    mock_upload_page.assert_called_once()

    mock_upload.assert_called_once()

    mock_select_rules.assert_called_once()

    mock_open_run.assert_called_once()

    mock_run_injection.assert_called_once()

    mock_wait_results.assert_called_once()

    mock_download_manifest.assert_called_once()

    mock_download_imputed.assert_called_once()

    mock_download_summary.assert_called_once()

    mock_open_audit.assert_called_once()

    mock_download_audit.assert_called_once()

    downloader.process_manifest.assert_called_once_with(
        batch_folder=temp_batch_folder,
    )

    downloader.process_imputed_dataset.assert_called_once_with(
        batch_folder=temp_batch_folder,
    )

    downloader.process_summary_report.assert_called_once_with(
        batch_folder=temp_batch_folder,
    )

    downloader.process_audit_report.assert_called_once_with(
        batch_folder=temp_batch_folder,
    )

    assert monitor.capture.call_count == 4

    assert result == {
        "selected_rules": 2,
        "missing_rules": [],
    }


# ==========================================================
# run()
# Without Monitor
# ==========================================================

@patch.object(Injector, "open")
@patch.object(Injector, "open_upload_page")
@patch.object(Injector, "upload_original_data")
@patch.object(Injector, "select_rules")
@patch.object(Injector, "open_run_page")
@patch.object(Injector, "run_injection")
@patch.object(Injector, "wait_for_results")
@patch.object(Injector, "download_manifest")
@patch.object(Injector, "download_imputed_dataset")
@patch.object(Injector, "download_summary_report")
@patch.object(Injector, "open_audit_page")
@patch.object(Injector, "download_audit_report")
def test_run_without_monitor(
    mock_download_audit,
    mock_open_audit,
    mock_download_summary,
    mock_download_imputed,
    mock_download_manifest,
    mock_wait_results,
    mock_run_injection,
    mock_open_run,
    mock_select_rules,
    mock_upload,
    mock_upload_page,
    mock_open,
    mock_driver,
    temp_batch_folder,
):

    downloader = MagicMock()

    mock_select_rules.return_value = {
        "selected": 1,
        "missing": [
            "CG9999",
        ],
    }

    injector = Injector(mock_driver)

    batch_info = {
        "batch_folder": temp_batch_folder,
    }

    result = injector.run(
        batch_name="B01_DM_dates",
        original_data_folder=temp_batch_folder / "Original_data",
        rule_ids=["CG0001"],
        downloader=downloader,
        batch_info=batch_info,
    )

    assert result == {
        "selected_rules": 1,
        "missing_rules": [
            "CG9999",
        ],
    }