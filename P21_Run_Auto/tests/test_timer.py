"""
Unit tests for timer.py
"""

from unittest.mock import patch

from core.timer import StepTimer, Timer


# --------------------------------------------------------------------
# TC25
# Verify StepTimer.start() and stop() calculate elapsed time correctly
# --------------------------------------------------------------------
@patch("core.timer.perf_counter")
def test_step_timer_start_stop(mock_perf_counter):
    mock_perf_counter.side_effect = [100.0, 105.0]

    timer = StepTimer()

    timer.start()
    elapsed = timer.stop()

    assert elapsed == 5.0


# --------------------------------------------------------------------
# TC26
# Verify stop() returns 0.0 if start() was never called
# --------------------------------------------------------------------
def test_step_timer_stop_without_start():
    timer = StepTimer()

    assert timer.stop() == 0.0


# --------------------------------------------------------------------
# TC27
# Verify Timer.reset() updates the start time correctly
# --------------------------------------------------------------------
@patch("core.timer.perf_counter")
def test_timer_reset(mock_perf_counter):
    mock_perf_counter.side_effect = [
        100.0,   # __init__()
        120.0,   # reset()
        125.0    # elapsed property
    ]

    timer = Timer()

    timer.reset()

    assert timer.elapsed == 5.0


# --------------------------------------------------------------------
# TC28
# Verify elapsed_str returns formatted elapsed time
# --------------------------------------------------------------------
@patch("core.timer.perf_counter")
def test_elapsed_str(mock_perf_counter):
    mock_perf_counter.side_effect = [
        100.0,      # __init__()
        101.236     # elapsed property
    ]

    timer = Timer()

    assert timer.elapsed_str == "1.24s"