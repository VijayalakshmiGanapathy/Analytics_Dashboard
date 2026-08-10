"""
validator.py

Executes the Pinnacle21 CLI validation.
"""

import subprocess
import time
from pathlib import Path

from config import (
    JAVA_EXE,
    P21_JAR,
    ENGINE_VERSION,
    CONFIG_XML,
    STANDARD,
    STANDARD_VERSION,
)


class P21Validator:

    def __init__(self):
        pass

    # ==========================================================
    # Build CLI Command
    # ==========================================================

    def build_command(
        self,
        source_folder: Path,
        output_file: Path,
    ):

        return [
            str(JAVA_EXE),
            "-jar",
            str(P21_JAR),
            f"--engine.version={ENGINE_VERSION}",
            f"--config={CONFIG_XML}",
            f"--standard={STANDARD}",
            f"--standard.version={STANDARD_VERSION}",
            f"--source.sdtm={source_folder}",
            f"--report={output_file}",
        ]

    # ==========================================================
    # Save CLI Log
    # ==========================================================

    def save_console_log(
        self,
        output_file: Path,
        stdout: str,
        stderr: str,
    ):

        log_folder = output_file.parent.parent / "logs"
        log_folder.mkdir(exist_ok=True)

        log_file = log_folder / f"{output_file.stem}_console.log"

        with open(log_file, "w", encoding="utf-8") as f:

            f.write("===== STDOUT =====\n\n")
            f.write(stdout)

            f.write("\n\n===== STDERR =====\n\n")
            f.write(stderr)

        return log_file

    # ==========================================================
    # Execute Validation
    # ==========================================================

    def validate(
        self,
        source_folder: Path,
        output_file: Path,
        timeout=None,
    ):

        command = self.build_command(
            source_folder,
            output_file,
        )

        start = time.perf_counter()

        try:

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout,
            )

            elapsed = time.perf_counter() - start

            report_created = output_file.exists()

            process_completed = (
                "Process completed" in result.stdout
            )

            success = (
                report_created
                and process_completed
            )

            report_size = (
                output_file.stat().st_size
                if report_created
                else 0
            )

            console_log = None

            if not success:

                console_log = self.save_console_log(
                    output_file,
                    result.stdout,
                    result.stderr,
                )

            return {

                "success": success,

                "elapsed": elapsed,

                "return_code": result.returncode,

                "stdout": result.stdout,

                "stderr": result.stderr,

                "output_file": output_file,

                "report_created": report_created,

                "process_completed": process_completed,

                "report_size": report_size,

                "console_log": console_log,
            }

        except subprocess.TimeoutExpired:

            elapsed = time.perf_counter() - start

            console_log = self.save_console_log(
                output_file,
                "",
                "Validation timed out.",
            )

            return {

                "success": False,

                "elapsed": elapsed,

                "return_code": -1,

                "stdout": "",

                "stderr": "Validation timed out.",

                "output_file": output_file,

                "report_created": False,

                "process_completed": False,

                "report_size": 0,

                "console_log": console_log,
            }

        except Exception as ex:

            elapsed = time.perf_counter() - start

            console_log = self.save_console_log(
                output_file,
                "",
                str(ex),
            )

            return {

                "success": False,

                "elapsed": elapsed,

                "return_code": -1,

                "stdout": "",

                "stderr": str(ex),

                "output_file": output_file,

                "report_created": False,

                "process_completed": False,

                "report_size": 0,

                "console_log": console_log,
            }