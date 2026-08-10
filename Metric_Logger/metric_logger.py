"""
Metric Logger
"""
import threading

from datetime import datetime
from time import perf_counter

from .config import (
    LOG_PREFIX,
    FIRST_CAPTURE_SECONDS,
    CAPTURE_INTERVAL_SECONDS,
)

from .workbook import (
    WorkbookManager,
)

from .collector import (
    Collector,
)

from .excel_writer import (
    ExcelWriter,
)


class PerformanceMonitor:

    # ==========================================================
    # Constructor
    # ==========================================================

    def __init__(
        self,
        log_id=None,
    ):

        self.log_id = log_id

        self.collector = Collector()

        self.writer = None

        self.is_running = False

        self.interval_thread = None

        self.interval_stop_event = threading.Event()

    # ==========================================================
    # Start
    # ==========================================================

    def start(self):

        WorkbookManager().create()

        self.writer = ExcelWriter()

        self.collector.connect()

        if self.log_id is None:

            self.log_id = (

                f"{LOG_PREFIX}_"

                f"{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            )

        self.is_running = True

    # ==========================================================
    # Get Log ID
    # ==========================================================

    def get_log_id(self):

        return self.log_id

    # ==========================================================
    # Capture
    # ==========================================================

    def capture(
        self,
        batch,
        step,
        sample_type="Checkpoint",
        step_elapsed=0,
    ):

        if not self.is_running:

            return

        metrics = self.collector.collect()

        self.writer.write(

            batch=batch,

            log_id=self.log_id,

            step=step,

            metrics=metrics,

            sample_type=sample_type,

            step_elapsed=step_elapsed,

        )

    # ==========================================================
    # Batch Information
    # ==========================================================

    def batch_info(
        self,
        **data,
    ):

        if not self.is_running:

            return

        data["log_id"] = self.log_id

        self.writer.write_batch_info(
            data
        )
        self.writer.save()

    # ==========================================================
    # Step Timeline
    # ==========================================================

    def record_step_timeline(
        self,
        batch,
        step,
        start_time,
        end_time,
        duration,
    ):

        if not self.is_running:

            return

        self.writer.write_step_timeline(
            batch=batch,
            log_id=self.log_id,
            step=step,
            start_time=start_time,
            end_time=end_time,
            duration=duration,
        )

    # ==========================================================
    # Interval Monitor
    # ==========================================================
    # Reusable monitor-thread pattern for any step expected to run long
    # enough to benefit from periodic samples in addition to its
    # before/after Checkpoint captures (originally validation-only).

    def _interval_monitor(
        self,
        batch,
        step,
    ):

        start = perf_counter()

        if self.interval_stop_event.wait(FIRST_CAPTURE_SECONDS):

            return

        while not self.interval_stop_event.is_set():

            self.capture(

                batch=batch,

                step=step,

                sample_type="Interval",

                step_elapsed=round(perf_counter() - start, 2),

            )

            if self.interval_stop_event.wait(CAPTURE_INTERVAL_SECONDS):

                break

    # ==========================================================
    # Start Interval Monitor
    # ==========================================================

    def start_interval_monitor(
        self,
        batch,
        step,
    ):

        self.interval_stop_event.clear()

        self.interval_thread = threading.Thread(

            target=self._interval_monitor,

            args=(batch, step),

            daemon=True,

        )

        self.interval_thread.start()

    # ==========================================================
    # Stop Interval Monitor
    # ==========================================================

    def stop_interval_monitor(self):

        self.interval_stop_event.set()

        if self.interval_thread:

            self.interval_thread.join()

            self.interval_thread = None

    # ==========================================================
    # Stop
    # ==========================================================

    def stop(self):

        self.stop_interval_monitor()

        if not self.is_running:

            return

        self.collector.close()

        self.writer.save()

        self.is_running = False

