from unittest.mock import MagicMock, patch

from config import TRIALGEN_URL
from core.trialgen import TrialGen
from locators.trialgen_locators import TrialGenLocators
from unittest.mock import call


def test_visible_uses_webdriver_wait_and_returns_element(monkeypatch):
    """The visible helper should wait for and return the visible element."""
    mock_driver = MagicMock()
    mock_element = MagicMock()
    mock_wait = MagicMock()
    mock_wait.until.return_value = mock_element
    monkeypatch.setattr(
        "core.trialgen.WebDriverWait", lambda driver, timeout: mock_wait
    )

    tg = TrialGen(mock_driver)
    result = tg.visible(("by", "val"), timeout=5)

    assert result is mock_element
    mock_wait.until.assert_called_once()


def test_clickable_uses_webdriver_wait_and_returns_element(monkeypatch):
    """Wait for and return the clickable element using WebDriverWait."""
    mock_driver = MagicMock()
    mock_element = MagicMock()
    mock_wait = MagicMock()
    mock_wait.until.return_value = mock_element
    monkeypatch.setattr(
        "core.trialgen.WebDriverWait", lambda driver, timeout: mock_wait
    )

    tg = TrialGen(mock_driver)
    result = tg.clickable(("by", "val"), timeout=7)

    assert result is mock_element
    mock_wait.until.assert_called_once()


@patch("core.trialgen.info")
@patch("core.trialgen.success")
def test_open_calls_driver_get_and_logs(mock_success, mock_info):
    """Open should call driver.get and record actions in the log."""
    mock_driver = MagicMock()
    tg = TrialGen(mock_driver)

    tg.open()

    mock_driver.get.assert_called_once_with(TRIALGEN_URL)
    mock_info.assert_called_once()
    mock_success.assert_called_once()


@patch("core.trialgen.TrialGen.clickable")
@patch("core.trialgen.WebDriverWait")
@patch("core.trialgen.info")
@patch("core.trialgen.success")
def test_open_clinical_study_clicks_card_and_waits(
    mock_success, mock_info, mock_wait_class, mock_clickable
):
    """Click the clinical study card and wait for navigation.

    Verifies the clickable card is clicked and the wait completes.
    """
    mock_driver = MagicMock()
    mock_card = MagicMock()
    mock_clickable.return_value = mock_card
    mock_wait = MagicMock()
    mock_wait.until.return_value = True
    mock_wait_class.return_value = mock_wait

    tg = TrialGen(mock_driver)
    tg.open_clinical_study()

    mock_clickable.assert_called_once_with(
        TrialGenLocators.CLINICAL_STUDY_CARD
    )
    mock_driver.execute_script.assert_called_once()
    mock_card.click.assert_called_once()
    mock_wait.until.assert_called_once()
    mock_success.assert_called_once()


@patch("core.trialgen.TrialGen.visible")
@patch("core.trialgen.WebDriverWait")
@patch("core.trialgen.info")
@patch("core.trialgen.success")
def test_select_protocol_searches_for_protocol(
    mock_success, mock_info, mock_wait_class, mock_visible
):
    """Populate the search field and select the protocol option.

    Ensures the correct option is clicked after sending keys.
    """
    mock_driver = MagicMock()
    mock_search = MagicMock()
    mock_search.click = MagicMock()
    mock_search.send_keys = MagicMock()
    mock_visible.return_value = mock_search

    mock_option = MagicMock()
    mock_option.click = MagicMock()
    mock_wait = MagicMock()
    mock_wait.until.return_value = mock_option
    mock_wait_class.return_value = mock_wait

    tg = TrialGen(mock_driver)
    tg.select_protocol("oncology_nsclc")

    mock_visible.assert_called_once_with(TrialGenLocators.SEARCH_BOX)
    mock_search.send_keys.assert_any_call("oncology_nsclc")
    mock_option.click.assert_called_once()
    mock_success.assert_called_once()


@patch("core.trialgen.TrialGen.visible")
@patch("core.trialgen.info")
@patch("core.trialgen.success")
def test_set_subject_count_updates_input(
    mock_success, mock_info, mock_visible
):
    """Execute JavaScript to update the subject count input.

    Confirms that execute_script is called and success is logged.
    """
    mock_driver = MagicMock()
    mock_textbox = MagicMock()
    mock_visible.return_value = mock_textbox

    tg = TrialGen(mock_driver)
    tg.set_subject_count(42)

    mock_driver.execute_script.assert_called_once()
    mock_success.assert_called_once()


@patch("core.trialgen.TrialGen.clickable")
@patch("core.trialgen.info")
@patch("core.trialgen.success")
def test_generate_dataset_clicks_generate_button(
    mock_success, mock_info, mock_clickable
):
    """Generate dataset should click the generate button and log success."""
    mock_driver = MagicMock()
    mock_button = MagicMock()
    mock_clickable.return_value = mock_button

    tg = TrialGen(mock_driver)
    tg.generate_dataset()

    mock_clickable.assert_called_once_with(TrialGenLocators.GENERATE_BUTTON)
    mock_driver.execute_script.assert_called_once()
    mock_success.assert_called_once()


@patch("core.trialgen.TrialGen.clickable")
@patch("core.trialgen.info")
@patch("core.trialgen.success")
def test_open_results_clicks_results_button(
    mock_success, mock_info, mock_clickable
):
    """Opening results should click the view results button and log success."""
    mock_driver = MagicMock()
    mock_button = MagicMock()
    mock_clickable.return_value = mock_button

    tg = TrialGen(mock_driver)
    tg.open_results()

    mock_clickable.assert_called_once_with(
        TrialGenLocators.VIEW_RESULTS_BUTTON, timeout=300
    )
    mock_driver.execute_script.assert_called_once()
    mock_success.assert_called_once()


@patch("core.trialgen.TrialGen.clickable")
@patch("core.trialgen.info")
@patch("core.trialgen.success")
def test_download_dataset_clicks_download_button(
    mock_success, mock_info, mock_clickable
):
    """Click the download button and log progress during download."""
    mock_driver = MagicMock()
    mock_button = MagicMock()
    mock_clickable.return_value = mock_button

    tg = TrialGen(mock_driver)
    tg.download_dataset()

    mock_clickable.assert_called_once_with(
        TrialGenLocators.DOWNLOAD_COMPLETE_DATASET_BUTTON
    )
    mock_driver.execute_script.assert_called_once()
    mock_success.assert_called_once()


@patch("core.trialgen.time.sleep")
@patch("core.trialgen.TrialGen.download_dataset")
@patch("core.trialgen.TrialGen.open_results")
@patch("core.trialgen.TrialGen.generate_dataset")
@patch("core.trialgen.TrialGen.set_subject_count")
@patch("core.trialgen.TrialGen.select_protocol")
@patch("core.trialgen.TrialGen.open_clinical_study")
@patch("core.trialgen.TrialGen.open")
def test_run_executes_full_workflow(
    mock_open,
    mock_open_clinical,
    mock_select_protocol,
    mock_set_subject,
    mock_generate,
    mock_open_results,
    mock_download,
    mock_sleep,
):
    """Running the full workflow should sequence each automation step."""
    mock_driver = MagicMock()
    tg = TrialGen(mock_driver)

    tg.run(
        "B01_DM_dates",
        "oncology_nsclc",
        25,
    )
    mock_open.assert_called_once()
    mock_open_clinical.assert_called_once()
    mock_select_protocol.assert_called_once_with("oncology_nsclc")
    mock_set_subject.assert_called_once_with(25)
    mock_generate.assert_called_once()
    mock_open_results.assert_called_once()
    mock_download.assert_called_once()

    assert mock_sleep.call_count == 2
    mock_sleep.assert_has_calls([
        call(15),
        call(2),
    ])


@patch("core.trialgen.time.sleep")
@patch("core.trialgen.TrialGen.download_dataset")
@patch("core.trialgen.TrialGen.open_results")
@patch("core.trialgen.TrialGen.generate_dataset")
@patch("core.trialgen.TrialGen.set_subject_count")
@patch("core.trialgen.TrialGen.select_protocol")
@patch("core.trialgen.TrialGen.open_clinical_study")
@patch("core.trialgen.TrialGen.open")
def test_run_captures_monitor_metrics(
    mock_open,
    mock_open_clinical,
    mock_select_protocol,
    mock_set_subject,
    mock_generate,
    mock_open_results,
    mock_download,
    mock_sleep,
):
    """Verify monitor.capture() is called at all workflow checkpoints."""

    mock_driver = MagicMock()
    mock_monitor = MagicMock()

    tg = TrialGen(
        mock_driver,
        monitor=mock_monitor,
    )

    tg.run(
        batch_name="B01_DM_dates",
        protocol="oncology_nsclc",
        subject_count=25,
    )

    assert mock_monitor.capture.call_count == 3

    mock_monitor.capture.assert_has_calls(
        [
            call(
                batch="B01_DM_dates",
                step="Before TrialGen",
            ),
            call(
                batch="B01_DM_dates",
                step="During Study Generation",
            ),
            call(
                batch="B01_DM_dates",
                step="After ZIP Export",
            ),
        ]
    )