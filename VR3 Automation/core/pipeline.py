"""
VR3 Pipeline
"""

from config import (
    APPROACH,
    ENABLE_TD_VALIDATION,
    PIPELINE,
)


class Pipeline:

    def __init__(self):

        self.pipeline = PIPELINE.copy()

        if not ENABLE_TD_VALIDATION:

            self.pipeline = [

                program

                for program in self.pipeline

                if program != "TD_Val_Auto"

            ]

    # ==========================================================
    # Get Pipeline
    # ==========================================================

    def get_pipeline(self):

        if APPROACH == 1:

            return self.pipeline

        if APPROACH == 2:

            return self.pipeline[1:]

        if APPROACH == 3:

            if "P21_Run_Auto" in self.pipeline:

                start = self.pipeline.index(
                    "P21_Run_Auto"
                )

                return self.pipeline[start:]

            raise ValueError(
                "P21_Run_Auto not found in pipeline."
            )

        raise ValueError(
            f"Invalid APPROACH : {APPROACH}"
        )

    # ==========================================================
    # Get First Program
    # ==========================================================

    def get_first_program(self):

        return self.get_pipeline()[0]

    # ==========================================================
    # Get Last Program
    # ==========================================================

    def get_last_program(self):

        return self.get_pipeline()[-1]

    # ==========================================================
    # Contains Program
    # ==========================================================

    def contains(self, program):

        return program in self.get_pipeline()

    # ==========================================================
    # Length
    # ==========================================================

    def __len__(self):

        return len(
            self.get_pipeline()
        )