"""
test_timer.py

Unit tests for core.timer
"""

from unittest.mock import patch

from core.timer import StepTimer, Timer


# ==========================================================
# StepTimer.start()
# ==========================================================

@patch("core.timer.perf_counter")
def test_step_timer_start(mock_perf):

    mock_perf.return_value = 100.0

    timer = StepTimer()

    timer.start()

    assert timer._start == 100.0


# ==========================================================
# StepTimer.stop()
# Without start
# ==========================================================

def test_step_timer_stop_without_start():

    timer = StepTimer()

    assert timer.stop() == 0.0


# ==========================================================
# StepTimer.stop()
# ==========================================================

@patch("core.timer.perf_counter")
def test_step_timer_stop(mock_perf):

    mock_perf.side_effect = [
        100.0,   # start()
        105.5,   # stop()
    ]

    timer = StepTimer()

    timer.start()

    elapsed = timer.stop()

    assert elapsed == 5.5


# ==========================================================
# Timer.__init__()
# ==========================================================

@patch("core.timer.perf_counter")
def test_timer_init(mock_perf):

    mock_perf.return_value = 200.0

    timer = Timer()

    assert timer._start == 200.0


# ==========================================================
# Timer.reset()
# ==========================================================

@patch("core.timer.perf_counter")
def test_timer_reset(mock_perf):

    mock_perf.side_effect = [
        100.0,   # __init__
        250.0,   # reset
    ]

    timer = Timer()

    timer.reset()

    assert timer._start == 250.0


# ==========================================================
# Timer.elapsed
# ==========================================================

@patch("core.timer.perf_counter")
def test_timer_elapsed(mock_perf):

    mock_perf.side_effect = [
        100.0,   # __init__
        108.25,  # elapsed
    ]

    timer = Timer()

    assert timer.elapsed == 8.25


# ==========================================================
# Timer.elapsed_str
# ==========================================================

@patch("core.timer.perf_counter")
def test_timer_elapsed_str(mock_perf):

    mock_perf.side_effect = [
        100.0,    # __init__
        104.567,  # elapsed
    ]

    timer = Timer()

    assert timer.elapsed_str == "4.57s"


# ==========================================================
# Multiple elapsed calls
# ==========================================================

@patch("core.timer.perf_counter")
def test_timer_elapsed_multiple(mock_perf):

    mock_perf.side_effect = [
        10.0,   # __init__
        15.0,   # elapsed
        20.0,   # elapsed
    ]

    timer = Timer()

    assert timer.elapsed == 5.0
    assert timer.elapsed == 10.0


# ==========================================================
# StepTimer restart
# ==========================================================

@patch("core.timer.perf_counter")
def test_step_timer_restart(mock_perf):

    mock_perf.side_effect = [
        5.0,    # first start
        10.0,   # second start
        15.0,   # stop
    ]

    timer = StepTimer()

    timer.start()
    timer.start()

    assert timer.stop() == 5.0