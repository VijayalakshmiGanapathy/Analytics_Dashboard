"""
Excel Writer
"""

from datetime import datetime

from openpyxl import load_workbook
from openpyxl.styles import (
    PatternFill,
)

from .config import (
    REPORT_FILE,
    DEV_PERFORMANCE_SHEET,
    TEST_PERFORMANCE_SHEET,
    GRAPHDB_PERFORMANCE_SHEET,
    BATCH_INFO_SHEET,
    STEP_TIMELINE_SHEET,
)


class ExcelWriter:

    # ==========================================================
    # Constructor
    # ==========================================================

    def __init__(self):

        self.workbook = load_workbook(
            REPORT_FILE
        )

        self.white_fill = PatternFill(
            fill_type="solid",
            fgColor="FFFFFF",
        )

        self.gray_fill = PatternFill(
            fill_type="solid",
            fgColor="F2F2F2",
        )

    # ==========================================================
    # Save
    # ==========================================================

    def save(self):

        self.workbook.save(
            REPORT_FILE
        )

    # ==========================================================
    # Bytes to GiB
    # ==========================================================

    def bytes_to_gib(
        self,
        value,
    ):

        if value is None:

            return None

        return round(
            value / (1024 ** 3),
            2,
        )

    # ==========================================================
    # Common Columns
    # ==========================================================

    def common_columns(
        self,
        batch,
        log_id,
        step,
        sample_type="Checkpoint",
        step_elapsed=0,
    ):

        return [

            batch,

            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            log_id,

            step,

            sample_type,

            step_elapsed,

        ]


    # ==========================================================
    # Write Top Metrics
    # ==========================================================

    def _write_top_metrics(
        self,
        sheet_name,
        batch,
        log_id,
        step,
        metrics,
        sample_type="Checkpoint",
        step_elapsed=0,
    ):

        sheet = self.workbook[
            sheet_name
        ]

        row = self.common_columns(
            batch,
            log_id,
            step,
            sample_type,
            step_elapsed,
        )

        row.extend([

            metrics.get("load_avg_1m"),

            metrics.get("load_avg_5m"),

            metrics.get("load_avg_15m"),

            metrics.get("tasks_total"),

            metrics.get("tasks_running"),

            metrics.get("tasks_sleeping"),

            metrics.get("tasks_stopped"),

            metrics.get("tasks_zombie"),

            metrics.get("cpu_user"),

            metrics.get("cpu_system"),

            metrics.get("cpu_nice"),

            metrics.get("cpu_idle"),

            metrics.get("cpu_wait"),

            metrics.get(
                "cpu_hardware_interrupt"
            ),

            metrics.get(
                "cpu_software_interrupt"
            ),

            metrics.get("cpu_stolen"),

            metrics.get("memory_total"),

            metrics.get("memory_free"),

            metrics.get("memory_used"),

            metrics.get(
                "memory_buffer_cache"
            ),

            metrics.get("swap_total"),

            metrics.get("swap_free"),

            metrics.get("swap_used"),

            metrics.get(
                "memory_available"
            ),

            metrics.get("disk_read_mb_s"),

            metrics.get("disk_write_mb_s"),

            metrics.get("net_rx_mb_s"),

            metrics.get("net_tx_mb_s"),

            metrics.get("top_process_1_name"),

            metrics.get("top_process_1_cpu"),

            metrics.get("top_process_1_mem"),

            metrics.get("top_process_2_name"),

            metrics.get("top_process_2_cpu"),

            metrics.get("top_process_2_mem"),

        ])

        sheet.append(
            row
        )

        self.apply_logid_shading(sheet)

    # ==========================================================
    # Dev Performance
    # ==========================================================

    def write_dev(
        self,
        batch,
        log_id,
        step,
        metrics,
        sample_type="Checkpoint",
        step_elapsed=0,
    ):

        self._write_top_metrics(

            DEV_PERFORMANCE_SHEET,

            batch,

            log_id,

            step,

            metrics,

            sample_type,

            step_elapsed,

        )

    # ==========================================================
    # Test Performance
    # ==========================================================

    def write_test(
        self,
        batch,
        log_id,
        step,
        metrics,
        sample_type="Checkpoint",
        step_elapsed=0,
    ):

        self._write_top_metrics(

            TEST_PERFORMANCE_SHEET,

            batch,

            log_id,

            step,

            metrics,

            sample_type,

            step_elapsed,

        )

    # ==========================================================
    # GraphDB Performance
    # ==========================================================

    def write_graphdb(

        self,

        batch,

        log_id,

        step,

        metrics,

        sample_type="Checkpoint",

        step_elapsed=0,

    ):

        sheet = self.workbook[
            GRAPHDB_PERFORMANCE_SHEET
        ]

        row = self.common_columns(
            batch,
            log_id,
            step,
            sample_type,
            step_elapsed,
        )

        row.extend([

            metrics.get(
                "graphdb_cpu_load"
            ),

            self.bytes_to_gib(
                metrics.get("graphdb_heap_used_mem")
            ),

            self.bytes_to_gib(
                metrics.get("graphdb_heap_committed_mem")
            ),

            self.bytes_to_gib(
                metrics.get("graphdb_heap_max_mem")
            ),

            self.bytes_to_gib(
                metrics.get("graphdb_heap_init_mem")
            ),

            round(
                metrics.get("graphdb_nonheap_used_mem", 0) / (1024 ** 2),
                2,
            ),

            round(
                metrics.get("graphdb_nonheap_committed_mem", 0) / (1024 ** 2),
                2,
            ),

            self.bytes_to_gib(
                metrics.get("graphdb_nonheap_max_mem")
            ),

            metrics.get("graphdb_threads_count"),

            metrics.get("graphdb_open_file_descriptors"),

            metrics.get("graphdb_max_file_descriptors"),

            metrics.get("graphdb_mem_garbage_collections_count"),

            metrics.get("graphdb_class_count"),

            self.bytes_to_gib(
                metrics.get("graphdb_data_dir_free")
            ),

            self.bytes_to_gib(
                metrics.get("graphdb_data_dir_used")
            ),

            self.bytes_to_gib(
                metrics.get("graphdb_logs_dir_free")
            ),

            self.bytes_to_gib(
                metrics.get("graphdb_logs_dir_used")
            ),

            self.bytes_to_gib(
                metrics.get("graphdb_work_dir_free")
            ),

            self.bytes_to_gib(
                metrics.get("graphdb_work_dir_used")
            ),

            metrics.get("disk_read_mb_s"),

            metrics.get("disk_write_mb_s"),

            None,  # Query Count -- not available, see Interpretation glossary

            None,  # Avg Query Latency (ms) -- not available, see Interpretation glossary

            None,  # Max Query Latency (ms) -- not available, see Interpretation glossary

            metrics.get("graphdb_slow_queries_count"),

            metrics.get("graphdb_active_transactions"),

            metrics.get("graphdb_open_connections"),

        ])

        sheet.append(
            row
        )

        self.apply_logid_shading(sheet)


    # ==========================================================
    # Batch Info
    # ==========================================================

    def write_batch_info(
        self,
        data,
    ):

        sheet = self.workbook[
            BATCH_INFO_SHEET
        ]

        row_number = None

        for row in range(
            2,
            sheet.max_row + 1,
        ):

            batch = sheet.cell(
                row=row,
                column=1,
            ).value

            log_id = sheet.cell(
                row=row,
                column=2,
            ).value

            if (

                batch == data["batch"]

                and

                log_id == data["log_id"]

            ):

                row_number = row

                break

        if row_number is None:

            row_number = sheet.max_row + 1

            sheet.cell(
                row=row_number,
                column=1,
            ).value = data["batch"]

            sheet.cell(
                row=row_number,
                column=2,
            ).value = data["log_id"]

        mapping = {

            3: "domain_count",

            4: "target_rule_count",

            5: "record_count",

            6: "trialgen",

            7: "imputation",

            8: "p21_validation",

            9: "kwalify_upload",

            10: "convert",

            11: "validate",

            12: "consolidate",

            13: "total_runtime",

        }
        for column, key in mapping.items():

            if key in data:

                value = data[key]

                if value is not None:

                    sheet.cell(

                        row=row_number,

                        column=column,

                    ).value = value

        sheet.cell(

            row=row_number,

            column=14,

        ).value = f"=F{row_number}+G{row_number}+H{row_number}+I{row_number}+M{row_number}"

    # ==========================================================
    # Step Timeline
    # ==========================================================

    def write_step_timeline(
        self,
        batch,
        log_id,
        step,
        start_time,
        end_time,
        duration,
    ):

        sheet = self.workbook[
            STEP_TIMELINE_SHEET
        ]

        step_order = 1

        for row in range(
            2,
            sheet.max_row + 1,
        ):

            row_batch = sheet.cell(
                row=row,
                column=1,
            ).value

            row_log_id = sheet.cell(
                row=row,
                column=2,
            ).value

            if (

                row_batch == batch

                and

                row_log_id == log_id

            ):

                existing_order = sheet.cell(
                    row=row,
                    column=3,
                ).value

                if (

                    isinstance(existing_order, (int, float))

                    and existing_order >= step_order

                ):

                    step_order = int(existing_order) + 1

        sheet.append(
            [
                batch,
                log_id,
                step_order,
                step,
                start_time,
                end_time,
                duration,
            ]
        )

        self.save()

    # ==========================================================
    # Write All
    # ==========================================================

    def write(

        self,

        batch,

        log_id,

        step,

        metrics,

        sample_type="Checkpoint",

        step_elapsed=0,

    ):

        self.write_dev(

            batch,

            log_id,

            step,

            metrics["dev"],

            sample_type,

            step_elapsed,

        )

        self.write_test(

            batch,

            log_id,

            step,

            metrics["test"],

            sample_type,

            step_elapsed,

        )

        self.write_graphdb(

            batch,

            log_id,

            step,

            metrics["graphdb"],

            sample_type,

            step_elapsed,

        )

        self.save()


    def apply_logid_shading(
        self,
        sheet,
    ):

        current_log = None

        current_fill = self.white_fill

        for row in range(2, sheet.max_row + 1):

            log_id = sheet.cell(
                row=row,
                column=3,
            ).value

            if log_id != current_log:

                current_log = log_id

                current_fill = (

                    self.gray_fill

                    if current_fill == self.white_fill

                    else self.white_fill

                )

            for cell in sheet[row]:

                cell.fill = current_fill