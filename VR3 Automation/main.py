"""
VR3 Automation
"""

from config import (
    APPROACH,
    STYLE,
    RUN_MODE,
    CONTINUE_ON_BATCH_FAILURE,
)

from core.batch_manager import BatchManager
from core.pipeline import Pipeline
from core.runner import Runner

from core.logger import (
    separator,
    section,
    info,
    success,
    error,
)

from core.timer import (
    StepTimer,
)


def main():

    separator()

    info(
        "Starting VR3 Automation"
    )

    separator()

    overall_timer = StepTimer()

    overall_timer.start()

    batch_manager = BatchManager()

    pipeline = Pipeline()

    runner = Runner()

    batches = batch_manager.get_batches()

    info(
        f"Approach      : {APPROACH}"
    )

    info(
        f"Style         : {STYLE}"
    )

    info(
        f"Run Mode      : {RUN_MODE}"
    )

    info(
        f"Batches Found : {len(batches)}"
    )

    successful = 0

    failed = 0

    # ==========================================================
    # Style 1
    # ==========================================================

    if STYLE == 1:

        for batch in batches:

            section(
                f"Batch : {batch}"
            )

            try:

                results = runner.run_pipeline(

                    pipeline=pipeline.get_pipeline(),

                    run_mode="single",

                    batch=batch,

                )

                if all(

                    result["success"]

                    for result in results

                ):

                    successful += 1

                else:

                    failed += 1

                    if not CONTINUE_ON_BATCH_FAILURE:

                        break

            except Exception as ex:

                error(
                    str(ex)
                )

                failed += 1

                if not CONTINUE_ON_BATCH_FAILURE:

                    break

    # ==========================================================
    # Style 2
    # ==========================================================

    elif STYLE == 2:

        for program in pipeline.get_pipeline():

            section(
                f"{program}"
            )

            for batch in batches:

                info(
                    f"Batch : {batch}"
                )

                try:

                    result = runner.run(

                        program=program,

                        run_mode="single",

                        batch=batch,

                    )

                    if result["success"]:

                        successful += 1

                    else:

                        failed += 1

                        if not CONTINUE_ON_BATCH_FAILURE:

                            break

                except Exception as ex:

                    error(
                        str(ex)
                    )

                    failed += 1

                    if not CONTINUE_ON_BATCH_FAILURE:

                        break

    else:

        raise ValueError(
            f"Invalid STYLE : {STYLE}"
        )

    separator()

    section(
        "Automation Summary"
    )

    success(
        "VR3 Automation Completed"
    )

    info(
        f"Successful : {successful}"
    )

    info(
        f"Failed     : {failed}"
    )

    info(
        f"Execution Time : {overall_timer.stop():.2f} sec"
    )

    separator()


if __name__ == "__main__":

    main()