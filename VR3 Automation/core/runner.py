"""
VR3 Program Runner
"""

import subprocess

from config import (
    PROGRAMS,
    PYTHON_COMMAND,
)

from core.logger import (
    info,
    success,
    error,
)

from core.timer import (
    StepTimer,
)


class Runner:

    # ==========================================================
    # Constructor
    # ==========================================================

    def __init__(self):

        pass

    # ==========================================================
    # Build Command
    # ==========================================================

    def build_command(

        self,

        program,

        run_mode,

        batch=None,

    ):

        command = [

            PYTHON_COMMAND,

            PROGRAMS[program]["command"],

            "--run-mode",

            run_mode,

        ]

        if (

            run_mode == "single"

            and batch

        ):

            command.extend(

                [

                    "--batch",

                    batch,

                ]

            )

        return command

    # ==========================================================
    # Run Program
    # ==========================================================

    def run(

        self,

        program,

        run_mode,

        batch=None,

    ):

        folder = PROGRAMS[program]["folder"]

        command = self.build_command(

            program,

            run_mode,

            batch,

        )

        timer = StepTimer()

        timer.start()

        info(

            f"Running {program}..."

        )

        info(

            f"Command : {' '.join(command)}"

        )

        try:

            result = subprocess.run(

                command,

                cwd=folder,

                check=True,

            )

            elapsed = timer.stop()

            success(

                f"{program} Completed "

                f"({elapsed:.2f} sec)"

            )

            return {

                "success": True,

                "program": program,

                "elapsed": elapsed,

                "return_code": result.returncode,

            }

        except subprocess.CalledProcessError as ex:

            elapsed = timer.stop()

            error(

                f"{program} Failed"

            )

            error(

                f"Exit Code : {ex.returncode}"

            )

            return {

                "success": False,

                "program": program,

                "elapsed": elapsed,

                "return_code": ex.returncode,

            }

    # ==========================================================
    # Run Pipeline
    # ==========================================================

    def run_pipeline(

        self,

        pipeline,

        run_mode,

        batch=None,

    ):

        results = []

        for program in pipeline:

            result = self.run(

                program,

                run_mode,

                batch,

            )

            results.append(

                result

            )

            if not result["success"]:

                pass

        return results