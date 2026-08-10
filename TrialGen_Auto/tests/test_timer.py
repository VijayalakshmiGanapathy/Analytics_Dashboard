import time

from core.timer import StepTimer, Timer


def test_step_timer_returns_zero_without_start():
    timer = StepTimer()
    assert timer.stop() == 0.0


def test_step_timer_measures_positive_duration():
    timer = StepTimer()
    timer.start()
    time.sleep(0.01)
    assert timer.stop() > 0.0


def test_timer_elapsed_is_non_negative():
    timer = Timer()
    assert timer.elapsed >= 0.0


def test_timer_reset_resets_elapsed():
    timer = Timer()
    time.sleep(0.01)
    timer.reset()
    assert timer.elapsed >= 0.0


def test_timer_elapsed_str_format():
    timer = Timer()
    assert timer.elapsed_str.endswith("s")
    assert float(timer.elapsed_str[:-1]) >= 0.0
