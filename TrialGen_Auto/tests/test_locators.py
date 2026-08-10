from selenium.webdriver.common.by import By

from locators.trialgen_locators import TrialGenLocators


def test_locators_have_critical_attributes():
    locator_attrs = [
        "CLINICAL_STUDY_CARD",
        "SEARCH_BOX",
        "SUBJECT_COUNT",
        "GENERATE_BUTTON",
        "DOWNLOAD_BUTTON",
        "VIEW_RESULTS_BUTTON",
        "DOWNLOAD_COMPLETE_DATASET_BUTTON",
    ]
    for attr in locator_attrs:
        value = getattr(TrialGenLocators, attr, None)
        assert value is not None
        assert isinstance(value, tuple)
        assert value[0] == By.XPATH or value[0] == By.ID


def test_download_button_locator_is_xpath():
    assert TrialGenLocators.DOWNLOAD_BUTTON[0] == By.XPATH
    assert "Download" in TrialGenLocators.DOWNLOAD_BUTTON[1]
