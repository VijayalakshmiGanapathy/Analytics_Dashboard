"""
Validation manager.
"""

import time
from datetime import datetime

import requests

from Metric_Logger.ssh_client import SSHClient
from Metric_Logger.config import TEST_SERVER

from config.constants import VALIDATION_BASE_URL
from config.config import (
    VALIDATE_INITIAL_TIMEOUT,
    VALIDATE_POLL_INTERVAL,
    VALIDATE_POLL_MAX_WAIT,
    KWALIFY_RESULT_PATH,
    VALIDATION_ARTIFACT_SUFFIX,
    VALIDATION_ARTIFACT_STABILITY_WAIT,
    VALIDATION_ARTIFACT_MAX_WAIT,
)
from core.logger import info, success, warning
from core.timer import StepTimer


class ValidationManager:

    def __init__(
        self,
        client,
        monitor=None,
    ):

        self.client = client
        self.monitor = monitor

    def convert(self, study_name):

        response = self.client.post(
            f"{VALIDATION_BASE_URL}/validation/convert/",
            params={
                "study_id": study_name,
            },
            retries=1,
            timeout=None,
        )

        return response.json()

    def validate(self, study_name):

        existing_run_ids = self._list_run_ids(study_name)

        try:

            response = self.client.post(
                f"{VALIDATION_BASE_URL}/validation/validate/",
                params={
                    "study_id": study_name,
                },
                retries=1,
                timeout=VALIDATE_INITIAL_TIMEOUT,
            )

            return response.json()

        except requests.exceptions.Timeout:

            warning(
                f"validate() POST timed out after {VALIDATE_INITIAL_TIMEOUT}s "
                f"with no response. The backend may have finished the run "
                f"anyway — falling back to polling GET /runs/."
            )

            return self._poll_for_new_run(
                study_name,
                existing_run_ids,
            )

    def _list_run_ids(self, study_name):

        response = self.client.get(
            f"{VALIDATION_BASE_URL}/runs/",
            params={
                "study_id": study_name,
            },
        )

        return {
            run["run_id"]: run
            for run in response.json()
        }

    def _poll_for_new_run(self, study_name, existing_runs):

        elapsed = 0

        while elapsed < VALIDATE_POLL_MAX_WAIT:

            time.sleep(VALIDATE_POLL_INTERVAL)

            elapsed += VALIDATE_POLL_INTERVAL

            current_runs = self._list_run_ids(study_name)

            new_run_ids = (

                current_runs.keys()

                - existing_runs.keys()

            )

            if new_run_ids:

                latest = max(

                    (current_runs[run_id] for run_id in new_run_ids),

                    key=lambda run: run["timestamp"],

                )

                run_id = latest["run_id"]

                info(
                    f"Run '{run_id}' appeared after {elapsed}s polling -- "
                    f"the run_id exists as soon as validation starts, not "
                    f"when it finishes, so waiting for GraphDB's validation "
                    f"artifact before treating it as complete..."
                )

                self._wait_for_artifact(
                    study_name,
                    run_id,
                )

                success(
                    f"Run '{run_id}' confirmed complete via artifact check "
                    f"({elapsed}s polling + artifact wait)."
                )

                return {"run_id": run_id}

            info(
                f"Still waiting for validation run to appear "
                f"({elapsed}s / {VALIDATE_POLL_MAX_WAIT}s polled)..."
            )

        raise TimeoutError(
            f"Validation for '{study_name}' did not complete within "
            f"{VALIDATE_INITIAL_TIMEOUT + VALIDATE_POLL_MAX_WAIT} seconds "
            f"total (initial timeout + polling fallback)."
        )

    def _wait_for_artifact(self, study_name, run_id):
        """
        A run_id in GET /runs/ only means validation STARTED. Confirm it has
        actually FINISHED by waiting for GraphDB's output file for this run
        to exist on the Test server and stop growing (it can be 50-90+ MB,
        so existence alone isn't enough -- still-being-written counts as
        not done). See PLAN.md, Gap 1.
        """

        artifact_path = (
            f"{KWALIFY_RESULT_PATH}/{study_name}/"
            f"{run_id}{VALIDATION_ARTIFACT_SUFFIX}"
        )

        ssh = SSHClient(TEST_SERVER)

        last_size = None

        elapsed = 0

        try:

            while elapsed < VALIDATION_ARTIFACT_MAX_WAIT:

                output = ssh.run(
                    f"stat -c %s '{artifact_path}' 2>/dev/null || echo MISSING"
                )

                if output == "MISSING":

                    last_size = None

                    info(
                        f"Artifact not yet present : {artifact_path}"
                    )

                else:

                    size = int(output)

                    if (
                        last_size is not None
                        and size == last_size
                    ):

                        return

                    info(
                        f"Artifact size : {size} bytes "
                        f"(waiting for a stable read)..."
                    )

                    last_size = size

                time.sleep(VALIDATION_ARTIFACT_STABILITY_WAIT)

                elapsed += VALIDATION_ARTIFACT_STABILITY_WAIT

        finally:

            ssh.close()

        raise TimeoutError(
            f"Validation artifact for run '{run_id}' "
            f"({artifact_path}) did not appear/stabilize within "
            f"{VALIDATION_ARTIFACT_MAX_WAIT} seconds."
        )

    def consolidate(self, study_name, run_id):

        response = self.client.post(
            f"{VALIDATION_BASE_URL}/validation/consolidate/",
            params={
                "study_id": study_name,
                "run_id": run_id,
            },
            retries=1,
            timeout=None,
        )

        return response.json()

    def run_validation(self, study_name):

        total_timer = StepTimer()
        total_timer.start()

        # ---------------- Conversion ----------------

        timer = StepTimer()
        timer.start()

        convert_start = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        info("Converting study...")

        if self.monitor:
            self.monitor.capture(
                batch=study_name,
                step="Before Convert",
            )

        conversion = self.convert(study_name)

        convert_time = timer.stop()

        convert_end = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        success(
            f"Conversion completed ({convert_time:.2f}s)"
        )

        if self.monitor:
            self.monitor.batch_info(
                batch=study_name,
                convert=convert_time,
            )
            self.monitor.record_step_timeline(
                batch=study_name,
                step="Convert",
                start_time=convert_start,
                end_time=convert_end,
                duration=convert_time,
            )

        # # ---------------- Wait ----------------

        # info("Waiting for conversion to complete...")
        # time.sleep(10)

        # ---------------- Validation ----------------

        timer = StepTimer()
        timer.start()

        validate_start = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        info("Running validation...")

        if self.monitor:
            self.monitor.start_interval_monitor(
                batch=study_name,
                step="During Validation",
            )

        validation = self.validate(study_name)

        if self.monitor:
            self.monitor.stop_interval_monitor()

        validate_time = timer.stop()

        validate_end = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        success(
            f"Validation completed ({validate_time:.2f}s)"
        )

        if self.monitor:
            self.monitor.batch_info(
                batch=study_name,
                validate=validate_time,
            )
            self.monitor.record_step_timeline(
                batch=study_name,
                step="Validate",
                start_time=validate_start,
                end_time=validate_end,
                duration=validate_time,
            )

        run_id = validation["run_id"]

        info(f"Run ID : {run_id}")

        # ---------------- Consolidation ----------------

        timer = StepTimer()
        timer.start()

        consolidate_start = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        info("Consolidating results...")

        if self.monitor:
            self.monitor.capture(
                batch=study_name,
                step="Before Consolidation",
            )

        consolidation = self.consolidate(
            study_name,
            run_id,
        )

        consolidate_time = timer.stop()

        consolidate_end = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        success(
            f"Consolidation completed ({consolidate_time:.2f}s)"
        )

        if self.monitor:
            self.monitor.batch_info(
                batch=study_name,
                consolidate=consolidate_time,
            )
            self.monitor.record_step_timeline(
                batch=study_name,
                step="Consolidate",
                start_time=consolidate_start,
                end_time=consolidate_end,
                duration=consolidate_time,
            )

        total_time = total_timer.stop()

        success(
            f"Validation workflow completed ({total_time:.2f}s)"
        )

        if self.monitor:
            self.monitor.batch_info(
                batch=study_name,
                total_runtime=total_time,
            )
            
        return run_id


