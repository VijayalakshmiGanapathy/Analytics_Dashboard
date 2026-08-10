import config


def test_config_run_mode_default():
    assert config.RUN_MODE == "single"


def test_config_single_batch_pattern():
    assert config.SINGLE_BATCH.startswith("B")
    assert "_" in config.SINGLE_BATCH


def test_config_paths_are_path_objects():
    assert hasattr(config.DATA_FOLDER, "resolve")
    assert hasattr(config.STATIC_FOLDER, "resolve")
    assert hasattr(config.BATCH_WORKBOOK, "suffix")


def test_config_batch_workbook_filename():
    assert (
        config.BATCH_WORKBOOK.name
        == "VR3_Batches.xlsx"
    )


def test_config_timeout_values():
    assert config.PAGE_LOAD_TIMEOUT > 0
    assert config.ELEMENT_TIMEOUT > 0
    assert config.DOWNLOAD_TIMEOUT > 0


def test_config_retry_settings():
    assert config.MAX_RETRIES >= 0
    assert config.RETRY_WAIT_SECONDS >= 0


def test_config_logging_and_output_folders():
    assert config.LOG_FOLDER.name == "logs"
    assert config.DOWNLOAD_FOLDER.name == "downloads"
