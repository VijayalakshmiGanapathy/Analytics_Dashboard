import pandas as pd

from core.batch_manager import BatchManager


def test_get_batches_single_mode_returns_only_requested_batch(
    monkeypatch, tmp_path
):
    """Return only the requested batch when run mode is single."""
    mock_df = pd.DataFrame(
        {
            "Batch": ["B01_DM_dates", "B17_Mixed"],
            "Host Generator Key": [
                "oncology_nsclc",
                "cardiovascular_hfpef",
            ],
            "Rule ID": ["SD1001", "SD1002"],
        }
    )
    monkeypatch.setattr(
        "core.batch_manager.pd.read_excel", lambda *args, **kwargs: mock_df
    )
    manager = BatchManager(run_mode="single", batch="B01_DM_dates")

    assert manager.get_batches() == ["B01_DM_dates"]


def test_get_batches_all_mode_returns_sorted_batches(monkeypatch):
    """Return all batch names sorted alphabetically in all mode."""
    mock_df = pd.DataFrame(
        {
            "Batch": ["B17_Mixed", "B01_DM_dates"],
            "Host Generator Key": [
                "cardiovascular_hfpef",
                "oncology_nsclc",
            ],
            "Rule ID": ["SD1002", "SD1001"],
        }
    )
    monkeypatch.setattr(
        "core.batch_manager.pd.read_excel", lambda *args, **kwargs: mock_df
    )
    manager = BatchManager(run_mode="all")

    assert manager.get_batches() == ["B01_DM_dates", "B17_Mixed"]


def test_get_batches_single_mode_raises_for_unknown_batch(monkeypatch):
    """Raise ValueError when a requested batch is not present."""
    """Raise ValueError when requested batch information is missing."""
    mock_df = pd.DataFrame(
        {
            "Batch": ["B01_DM_dates"],
            "Host Generator Key": ["oncology_nsclc"],
            "Rule ID": ["SD1001"],
        }
    )
    monkeypatch.setattr(
        "core.batch_manager.pd.read_excel", lambda *args, **kwargs: mock_df
    )
    manager = BatchManager(run_mode="single", batch="B99_Unknown")

    try:
        manager.get_batches()
        assert False, "Expected ValueError for missing batch"
    except ValueError as exc:
        assert "Batch" in str(exc)


def test_get_batch_info_creates_expected_folder_structure(
    monkeypatch, tmp_path
):
    """Create batch folders and return expected batch metadata."""
    mock_df = pd.DataFrame(
        {
            "Batch": ["B01_DM_dates", "B01_DM_dates"],
            "Host Generator Key": ["oncology_nsclc", "oncology_nsclc"],
            "Rule ID": ["SD1001", "SD1002"],
        }
    )
    monkeypatch.setattr(
        "core.batch_manager.pd.read_excel", lambda *args, **kwargs: mock_df
    )
    manager = BatchManager(run_mode="all")
    info = manager.get_batch_info("B01_DM_dates")

    assert info["batch_name"] == "B01_DM_dates"
    assert info["batch_folder"].name == "B01_DM_dates"
    assert info["host_generator_key"] == "oncology_nsclc"
    assert set(info["rule_ids"]) == {"SD1001", "SD1002"}
    assert info["rule_count"] == 2
    assert info["original_data"].exists()
    assert info["log_folder"].exists()


def test_get_batch_info_raises_for_missing_batch(monkeypatch):
    mock_df = pd.DataFrame(
        {
            "Batch": ["B01_DM_dates"],
            "Host Generator Key": ["HG1001"],
            "Rule ID": ["SD1001"],
        }
    )
    monkeypatch.setattr(
        "core.batch_manager.pd.read_excel", lambda *args, **kwargs: mock_df
    )
    manager = BatchManager(run_mode="all")

    try:
        manager.get_batch_info("B99_Unknown")
        assert False, "Expected ValueError for missing batch"
    except ValueError as exc:
        assert "Batch" in str(exc)


