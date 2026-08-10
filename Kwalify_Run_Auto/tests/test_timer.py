
"""
Unit tests for core.timer
"""
from time import perf_counter

from unittest.mock import patch

from core.timer import StepTimer, Timer


class TestStepTimer:
    """Tests for StepTimer."""

    def test_init(self):
        """Verify StepTimer is initialized correctly."""

        timer = StepTimer()

        assert timer._start is None

    @patch("core.timer.perf_counter")
    def test_start(self, mock_perf_counter):
        """Verify start() stores the current time."""

        mock_perf_counter.return_value = 100.0

        timer = StepTimer()
        timer.start()

        assert timer._start == 100.0

    def test_stop_without_start(self):
        """Verify stop() returns 0.0 if start() was never called."""

        timer = StepTimer()

        assert timer.stop() == 0.0

    @patch("core.timer.perf_counter")
    def test_stop_after_start(self, mock_perf_counter):
        """Verify stop() returns the elapsed time."""

        mock_perf_counter.side_effect = [100.0, 105.5]

        timer = StepTimer()

        timer.start()
        elapsed = timer.stop()

        assert elapsed == 5.5


class TestTimer:
    """Tests for Timer."""

    @patch("core.timer.perf_counter")
    def test_init(self, mock_perf_counter):
        """Verify Timer initializes correctly."""

        mock_perf_counter.return_value = 50.0

        timer = Timer()

        assert timer._start == 50.0

    @patch("core.timer.perf_counter")
    def test_reset(self, mock_perf_counter):
        """Verify reset() updates the start time."""

        mock_perf_counter.side_effect = [50.0, 75.0]

        timer = Timer()
        timer.reset()

        assert timer._start == 75.0

    @patch("core.timer.perf_counter")
    def test_elapsed(self, mock_perf_counter):
        """Verify elapsed property returns the elapsed time."""

        mock_perf_counter.side_effect = [100.0, 110.0]

        timer = Timer()

        assert timer.elapsed == 10.0

    @patch("core.timer.perf_counter")
    def test_elapsed_str(self, mock_perf_counter):
        """Verify elapsed_str returns formatted elapsed time."""
        
        mock_perf_counter.side_effect = [100.0, 112.36]

        timer = Timer()

        assert timer.elapsed_str == "12.36s"