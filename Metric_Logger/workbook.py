"""
Workbook
"""

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.styles import (
    Font,
    PatternFill,
    Border,
    Side,
)
from .config import (
    REPORT_FILE,
    INTERPRETATION_SHEET,
    DEV_PERFORMANCE_SHEET,
    TEST_PERFORMANCE_SHEET,
    GRAPHDB_PERFORMANCE_SHEET,
    BATCH_INFO_SHEET,
    STEP_TIMELINE_SHEET,
    SUMMARY_SHEET,
    SAMPLING_CONFIG_SHEET,
    THRESHOLDS_SHEET,
    METRIC_REPORT_VERSION,
    GRAPHDB_REPOSITORY_ID,
    FIRST_CAPTURE_SECONDS,
    CAPTURE_INTERVAL_SECONDS,
)


# ==========================================================
# Summary Metrics
# ==========================================================
# Single source of truth for the Thresholds sheet and the Summary sheet's
# "Latest Run Snapshot" formulas. Matches Metric_Report_Template_v2.xlsx's
# Thresholds sheet exactly (Scope/Metric/Direction/Warning/Critical/Notes,
# 9 metrics) — direction is the literal "Above"/"Below" text the template
# uses, since Summary's Status formula string-compares against it directly.
# Column letters reference existing raw columns (CPU Idle (%), Heap Used
# (GiB)) rather than derived helper columns — the template's thresholds
# were chosen to work directly off those, so no CPU Utilization / Heap
# Utilization (%) computed columns are needed. Notes are copied verbatim
# from the template, which calibrated them against a real prior run.

SUMMARY_METRICS = [

    {
        "scope": "Dev",
        "metric": "Memory Available (MiB)",
        "sheet": DEV_PERFORMANCE_SHEET,
        "column": "AD",
        "direction": "Below",
        "warning": 1500,
        "critical": 800,
        "notes": "Demo run min was 1275 MiB with only ~89% memory used steady-state; little headroom for larger batches.",
    },
    {
        "scope": "Dev",
        "metric": "CPU Idle (%)",
        "sheet": DEV_PERFORMANCE_SHEET,
        "column": "R",
        "direction": "Below",
        "warning": 10,
        "critical": 2,
        "notes": "Demo run touched 0% at Before Consolidation.",
    },
    {
        "scope": "Test",
        "metric": "Memory Available (MiB)",
        "sheet": TEST_PERFORMANCE_SHEET,
        "column": "AD",
        "direction": "Below",
        "warning": 900,
        "critical": 500,
        "notes": "Test server has 8GB RAM (half of Dev) and no swap configured; demo run dipped to 773 MiB during Validate.",
    },
    {
        "scope": "Test",
        "metric": "CPU Idle (%)",
        "sheet": TEST_PERFORMANCE_SHEET,
        "column": "R",
        "direction": "Below",
        "warning": 5,
        "critical": 0,
        "notes": "Demo run hit 0% idle at several checkpoints even on small steps.",
    },
    {
        "scope": "GraphDB",
        "metric": "Heap Used (GiB)",
        "sheet": GRAPHDB_PERFORMANCE_SHEET,
        "column": "H",
        "direction": "Above",
        "warning": 2.5,
        "critical": 3.5,
        "notes": "Heap max is 4 GiB; demo run peaked at 1.68 GiB during Validate.",
    },
    {
        "scope": "GraphDB",
        "metric": "CPU Load (%)",
        "sheet": GRAPHDB_PERFORMANCE_SHEET,
        "column": "G",
        "direction": "Above",
        "warning": 40,
        "critical": 70,
        "notes": "Demo run peaked at 50% during Validate.",
    },
    {
        "scope": "GraphDB",
        "metric": "Slow Query Count",
        "sheet": GRAPHDB_PERFORMANCE_SHEET,
        "column": "AE",
        "direction": "Above",
        "warning": 1,
        "critical": 10,
        "notes": "New metric -- no baseline yet. Warning=1 (any slow query at all) since the Status formula flags on >=, and a warning threshold of 0 would always fire for a count metric.",
    },
    {
        "scope": "Batch",
        "metric": "Validate (s)",
        "sheet": BATCH_INFO_SHEET,
        "column": "K",
        "direction": "Above",
        "warning": 100,
        "critical": 160,
        "notes": "Demo run baseline was 80.6s and already ~88% of the Kwalify workflow time.",
    },
    {
        "scope": "Batch",
        "metric": "Total Runtime (s)",
        "sheet": BATCH_INFO_SHEET,
        "column": "M",
        "direction": "Above",
        "warning": 115,
        "critical": 190,
        "notes": "Demo run baseline was 91.5s (Kwalify workflow only, see Batch Info notes).",
    },

]

# Number of Batch Info rows to pre-build Summary's Trend Across Runs
# formulas for (matches the template's "pre-filled for 200 runs").

SUMMARY_PROVISION_ROWS = 200


class WorkbookManager:

    # ==========================================================
    # Constructor
    # ==========================================================

    def __init__(self):

        REPORT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    # ==========================================================
    # Create Workbook
    # ==========================================================

    def create(self):

        header_fill = PatternFill(
            fill_type="solid",
            fgColor="D9EAF7",
        )

        thin = Side(
            style="thin",
            color="000000",
        )

        border = Border(
            left=thin,
            right=thin,
            top=thin,
            bottom=thin,
        )

        if REPORT_FILE.exists():

            return

        workbook = Workbook()

        workbook.remove(
            workbook.active
        )

        # ------------------------------------------------------
        # Sheets
        # ------------------------------------------------------

        interpretation = workbook.create_sheet(
            INTERPRETATION_SHEET
        )

        summary = workbook.create_sheet(
            SUMMARY_SHEET
        )

        dev = workbook.create_sheet(
            DEV_PERFORMANCE_SHEET
        )

        test = workbook.create_sheet(
            TEST_PERFORMANCE_SHEET
        )

        graphdb = workbook.create_sheet(
            GRAPHDB_PERFORMANCE_SHEET
        )

        batch = workbook.create_sheet(
            BATCH_INFO_SHEET
        )

        step_timeline = workbook.create_sheet(
            STEP_TIMELINE_SHEET
        )

        sampling_config = workbook.create_sheet(
            SAMPLING_CONFIG_SHEET
        )

        thresholds = workbook.create_sheet(
            THRESHOLDS_SHEET
        )

        # ------------------------------------------------------
        # Interpretation
        # ------------------------------------------------------
        # header_rows below is built up as content is written, rather than
        # hardcoded row numbers, so every section header always gets the
        # same bold/fill/border treatment regardless of how many rows are
        # above it — hand-counting row numbers here has been a recurring
        # source of bugs across earlier phases (including new section
        # headers silently missing the highlighting entirely).

        interpretation_header_rows = []

        interpretation.append(
            [
                "Metric Report",
            ]
        )

        interpretation.append([])

        # ------------------------------------------------------
        # Sheet Descriptions
        # ------------------------------------------------------
        # Ordered to match tab order (Interpretation excluded, since it
        # doesn't describe itself).

        interpretation.append(
            [
                "Sheet",
                "Description",
            ]
        )

        interpretation_header_rows.append(interpretation.max_row)

        interpretation.append(
            [
                SUMMARY_SHEET,
                "Pure-formula dashboard: a Latest Run Snapshot (9 Thresholds metrics vs the single most recent Log ID) plus a Trend Across Runs table (one row per Batch Info row, key durations and worst-case values for that run).",
            ]
        )

        interpretation.append(
            [
                DEV_PERFORMANCE_SHEET,
                "Performance metrics collected from the Development Server using the top command.",
            ]
        )

        interpretation.append(
            [
                TEST_PERFORMANCE_SHEET,
                "Performance metrics collected from the Test Server using the top command.",
            ]
        )

        interpretation.append(
            [
                GRAPHDB_PERFORMANCE_SHEET,
                "Performance metrics collected from the GraphDB monitoring endpoint.",
            ]
        )

        interpretation.append(
            [
                BATCH_INFO_SHEET,
                "Batch-level execution timings and summary information collected during the automation pipeline.",
            ]
        )

        interpretation.append(
            [
                STEP_TIMELINE_SHEET,
                "Canonical start/end wall-clock time per pipeline step per run — join key between Batch Info durations and the Timepoint/Step samples on Dev/Test/GraphDB Performance.",
            ]
        )

        interpretation.append(
            [
                SAMPLING_CONFIG_SHEET,
                "Static reference table describing Checkpoint vs Interval sampling, and which pipeline steps currently use interval sampling.",
            ]
        )

        interpretation.append(
            [
                THRESHOLDS_SHEET,
                "Static table of Warning/Critical thresholds per metric, feeding the Summary sheet's status formulas.",
            ]
        )

        interpretation.append([])

        # ------------------------------------------------------
        # Summary
        # ------------------------------------------------------

        interpretation.append(
            [
                "Summary",
                "Meaning",
            ]
        )

        interpretation_header_rows.append(interpretation.max_row)

        interpretation.append(
            (
                "Latest Log ID / Latest Batch",
                "The most recently appended Batch Info row's Log ID and Batch, found via INDEX/COUNTA on Batch Info column B. Scopes every Latest Run Snapshot formula below.",
            )
        )

        interpretation.append(
            (
                "Latest Run Snapshot — Value",
                "MAXIFS/MINIFS (direction-aware) of that metric's column, filtered to rows whose Log ID matches Latest Log ID — i.e. every sample taken during the most recent VR3 execution, across whichever batch(es) it processed.",
            )
        )

        interpretation.append(
            (
                "Latest Run Snapshot — Status",
                "CRITICAL / WARNING / OK, from comparing Value against the Warning/Critical thresholds pulled from the Thresholds sheet (same row).",
            )
        )

        interpretation.append(
            (
                "Trend Across Runs",
                "One row per Batch Info row: that run's own Validate/Total Runtime/Full Pipeline Runtime durations, plus Dev/Test min memory available and GraphDB max heap/CPU/slow-query-count seen during that specific run — scan down the rows to see how a metric moves run over run.",
            )
        )

        interpretation.append([])

        # ------------------------------------------------------
        # Dev/Test Performance
        # ------------------------------------------------------

        interpretation.append(
            [
                "Dev/Test Performance",
                "Meaning",
            ]
        )

        interpretation_header_rows.append(interpretation.max_row)

        dev_test_rows = [

            ("Batch", "Name of the batch being processed."),
            ("Time", "Date and time when the metrics were captured."),
            ("Log ID", "Unique automation execution identifier."),
            ("Timepoint / Step", "Automation step during which the metrics were captured."),
            ("Sample Type", "Checkpoint (single snapshot at a pipeline step) or Interval (repeated snapshot during a long-running step)."),
            ("Step Elapsed (s)", "Seconds elapsed since interval sampling started for this step; 0 for Checkpoint samples."),
            ("Load Avg 1m", "Average CPU load over the last 1 minute."),
            ("Load Avg 5m", "Average CPU load over the last 5 minutes."),
            ("Load Avg 15m", "Average CPU load over the last 15 minutes."),
            ("Tasks Total", "Total number of processes on the server."),
            ("Tasks Running", "Number of currently running processes."),
            ("Tasks Sleeping", "Number of sleeping (idle) processes."),
            ("Tasks Stopped", "Number of stopped processes."),
            ("Tasks Zombie", "Number of zombie processes."),
            ("CPU User (%)", "Percentage of CPU used by user processes."),
            ("CPU System (%)", "Percentage of CPU used by kernel/system processes."),
            ("CPU Nice (%)", "Percentage of CPU used by low-priority (nice) processes."),
            ("CPU Idle (%)", "Percentage of CPU currently idle."),
            ("CPU Wait (%)", "Percentage of CPU waiting for I/O operations."),
            ("CPU Hardware Interrupt (%)", "Percentage of CPU servicing hardware interrupts."),
            ("CPU Software Interrupt (%)", "Percentage of CPU servicing software interrupts."),
            ("CPU Stolen (%)", "Percentage of CPU time used by other virtual machines."),
            ("Memory Total (MiB)", "Total installed system memory."),
            ("Memory Free (MiB)", "Available system memory."),
            ("Memory Used (MiB)", "Memory currently in use."),
            ("Memory Buffer Cache (MiB)", "Memory used for buffers and filesystem cache."),
            ("Swap Total (MiB)", "Total configured swap space."),
            ("Swap Free (MiB)", "Available swap space."),
            ("Swap Used (MiB)", "Swap space currently in use."),
            ("Memory Available (MiB)", "Estimated memory available for new applications."),
            ("Disk Read (MB/s)", "Read throughput on the server's primary disk, computed from the delta between consecutive /proc/diskstats samples. Blank on the first capture of every pipeline-stage process (TrialGen, Error Injection, P21, Kwalify each run as a separate process with no memory of the previous stage's reading) — P21 in particular will always be blank since it only takes one snapshot."),
            ("Disk Write (MB/s)", "Write throughput on the server's primary disk, computed the same way as Disk Read (MB/s)."),
            ("Net RX (MB/s)", "Inbound network throughput on the server's primary interface, computed from the delta between consecutive /proc/net/dev samples. Blank under the same per-process conditions as Disk Read (MB/s)."),
            ("Net TX (MB/s)", "Outbound network throughput on the server's primary interface, computed the same way as Net RX (MB/s)."),
            ("Top Process 1 Name", "Name of the process using the most CPU at capture time."),
            ("Top Process 1 CPU (%)", "CPU usage of the #1 process by CPU."),
            ("Top Process 1 Mem (%)", "Memory usage of the #1 process by CPU."),
            ("Top Process 2 Name", "Name of the process using the second-most CPU at capture time."),
            ("Top Process 2 CPU (%)", "CPU usage of the #2 process by CPU."),
            ("Top Process 2 Mem (%)", "Memory usage of the #2 process by CPU."),

        ]

        for row in dev_test_rows:

            interpretation.append(row)

        interpretation.append([])

        # ------------------------------------------------------
        # GraphDB Performance
        # ------------------------------------------------------

        interpretation.append(
            [
                "GraphDB Performance",
                "Meaning",
            ]
        )

        interpretation_header_rows.append(interpretation.max_row)

        graphdb_rows = [

            ("Batch", "Name of the batch being processed."),
            ("Time", "Date and time when the metrics were captured."),
            ("Log ID", "Unique automation execution identifier."),
            ("Timepoint / Step", "Automation step during which the metrics were captured."),
            ("Sample Type", "Checkpoint (single snapshot at a pipeline step) or Interval (repeated snapshot during a long-running step)."),
            ("Step Elapsed (s)", "Seconds elapsed since interval sampling started for this step; 0 for Checkpoint samples."),
            ("CPU Load (%)", "Current CPU utilization of the GraphDB JVM."),
            ("Heap Used (GiB)", "JVM heap memory currently in use."),
            ("Heap Committed (GiB)", "Heap memory allocated by the JVM."),
            ("Heap Max (GiB)", "Maximum heap memory available to the JVM."),
            ("Heap Init (GiB)", "Initial heap memory allocated when GraphDB started."),
            ("NonHeap Used (MiB)", "Non-heap JVM memory currently in use."),
            ("NonHeap Committed (MiB)", "Allocated non-heap JVM memory."),
            ("NonHeap Max (GiB)", "Maximum non-heap memory available to the JVM."),
            ("Threads", "Number of active JVM threads."),
            ("Open File Descriptors", "Number of file descriptors currently open."),
            ("Max File Descriptors", "Maximum file descriptors allowed by the operating system."),
            ("Garbage Collections", "Total number of JVM garbage collection events."),
            ("Class Count", "Number of Java classes currently loaded."),
            ("Data Dir Free (GiB)", "Available disk space in the GraphDB data directory."),
            ("Data Dir Used (GiB)", "Used disk space in the GraphDB data directory."),
            ("Logs Dir Free (GiB)", "Available disk space in the GraphDB logs directory."),
            ("Logs Dir Used (GiB)", "Used disk space in the GraphDB logs directory."),
            ("Work Dir Free (GiB)", "Available disk space in the GraphDB working directory."),
            ("Work Dir Used (GiB)", "Used disk space in the GraphDB working directory."),
            ("Disk Read (MB/s)", "Read throughput on the GraphDB host's primary disk (same host as Test Performance), computed from the delta between consecutive /proc/diskstats samples. Blank on the first capture of every pipeline-stage process, same as Test Performance's Disk Read (MB/s)."),
            ("Disk Write (MB/s)", "Write throughput on the GraphDB host's primary disk, computed the same way as Disk Read (MB/s)."),
            ("Query Count", "Placeholder column, always blank -- GraphDB's REST monitoring API does not expose an aggregate query count (confirmed by live probe; /rest/monitor/query returns 405/406 on GraphDB 11.4.0). Kept in this position to match the template's column layout for a future phase."),
            ("Avg Query Latency (ms)", "Placeholder column, always blank -- same reason as Query Count."),
            ("Max Query Latency (ms)", "Placeholder column, always blank -- same reason as Query Count."),
            ("Slow Query Count", f"Cumulative count of slow queries executed on the {GRAPHDB_REPOSITORY_ID} repository, from GraphDB's own monitoring endpoint."),
            ("Active Connections", "Count of currently active transactions on the repository (GraphDB metric: graphdb_active_transactions)."),
            ("Idle Connections", "Count of currently open repository connections not currently running a transaction (GraphDB metric: graphdb_open_connections)."),

        ]

        for row in graphdb_rows:

            interpretation.append(row)

        interpretation.append([])

        # ------------------------------------------------------
        # Batch Info
        # ------------------------------------------------------

        interpretation.append(
            [
                "Batch Info",
                "Meaning",
            ]
        )

        interpretation_header_rows.append(interpretation.max_row)

        batch_rows = [

            ("Batch", "Name of the processed batch."),
            ("Log ID", "Unique automation execution identifier."),
            ("Domain Count", "Number of SDTM domains processed in the batch."),
            ("Target Rule Count", "Number of target Rule IDs allocated to the batch."),
            ("Record Count", "Total number of records processed across all datasets."),
            ("TrialGen (s)", "Time taken to generate the original datasets using Trial Generator."),
            ("Imputation (s)", "Time taken to complete the Error Injection process."),
            ("P21 Validation (s)", "Time taken to complete Pinnacle21 validation."),
            ("Kwalify Upload (s)", "Time taken to upload datasets into Kwalify."),
            ("Convert (s)", "Time taken to convert uploaded datasets into RDF graphs."),
            ("Validate (s)", "Time taken to execute Kwalify validation."),
            ("Consolidate (s)", "Time taken to consolidate Kwalify validation results."),
            ("Total Runtime (s)", "Total execution time of the Kwalify validation workflow."),

            ("Full Pipeline Runtime (s)", "TrialGen + Imputation + P21 Validation + Kwalify Upload + Total Runtime combined; the complete pipeline duration from dataset generation through Kwalify upload and validation."),

        ]

        for row in batch_rows:

            interpretation.append(row)

        interpretation.append([])

        # ------------------------------------------------------
        # Step Timeline
        # ------------------------------------------------------

        interpretation.append(
            [
                "Step Timeline",
                "Meaning",
            ]
        )

        interpretation_header_rows.append(interpretation.max_row)

        interpretation.append(
            (
                "Step Order",
                "Sequential position of this step within the run for this (Batch, Log ID) — determined by scanning existing Step Timeline rows for the same Batch/Log ID at write time, so it stays correct across the separate OS processes each pipeline stage runs in.",
            )
        )

        interpretation.append(
            (
                "Step Name",
                "Name of the timed step (TrialGen, Imputation, P21 Validation, Kwalify Upload, Convert, Validate, Consolidate).",
            )
        )

        interpretation.append(
            (
                "Start Time / End Time",
                "Wall-clock time the step began/ended, captured around the same StepTimer used for that step's Batch Info duration.",
            )
        )

        interpretation.append(
            (
                "Duration (s)",
                "Same elapsed value reported to the corresponding Batch Info column for this step.",
            )
        )

        interpretation.append([])

        # ------------------------------------------------------
        # Sampling Config / Thresholds
        # ------------------------------------------------------

        interpretation.append(
            [
                "Sampling Config / Thresholds",
                "Meaning",
            ]
        )

        interpretation_header_rows.append(interpretation.max_row)

        interpretation.append(
            (
                "Sampling Config",
                "Static reference: what Checkpoint vs Interval sampling means, the current first-capture delay and interval, and which steps use interval sampling.",
            )
        )

        interpretation.append(
            (
                "Thresholds",
                "Static reference: the Warning/Critical value and comparison direction (\"High is bad\" / \"Low is bad\") behind every Summary sheet status.",
            )
        )

        # ------------------------------------------------------
        # Common Columns
        # ------------------------------------------------------

        common_columns = [

            "Batch",

            "Time",

            "Log ID",

            "Timepoint / Step",

            "Sample Type",

            "Step Elapsed (s)",

        ]

        # ------------------------------------------------------
        # Dev Performance
        # ------------------------------------------------------

        dev.append(

            common_columns +

            [

                "Load Avg 1m",

                "Load Avg 5m",

                "Load Avg 15m",

                "Tasks Total",

                "Tasks Running",

                "Tasks Sleeping",

                "Tasks Stopped",

                "Tasks Zombie",

                "CPU User (%)",
                "CPU System (%)",
                "CPU Nice (%)",
                "CPU Idle (%)",
                "CPU Wait (%)",
                "CPU Hardware Interrupt (%)",
                "CPU Software Interrupt (%)",
                "CPU Stolen (%)",

                "Memory Total (MiB)",
                "Memory Free (MiB)",
                "Memory Used (MiB)",
                "Memory Buffer Cache (MiB)",

                "Swap Total (MiB)",
                "Swap Free (MiB)",
                "Swap Used (MiB)",

                "Memory Available (MiB)",

                "Disk Read (MB/s)",

                "Disk Write (MB/s)",

                "Net RX (MB/s)",

                "Net TX (MB/s)",

                "Top Process 1 Name",

                "Top Process 1 CPU (%)",

                "Top Process 1 Mem (%)",

                "Top Process 2 Name",

                "Top Process 2 CPU (%)",

                "Top Process 2 Mem (%)",

            ]

        )

        # ------------------------------------------------------
        # Test Performance
        # ------------------------------------------------------

        test.append([

            "Batch",

            "Time",

            "Log ID",

            "Timepoint / Step",

            "Sample Type",

            "Step Elapsed (s)",

            "Load Avg 1m",

            "Load Avg 5m",

            "Load Avg 15m",

            "Tasks Total",

            "Tasks Running",

            "Tasks Sleeping",

            "Tasks Stopped",

            "Tasks Zombie",

            "CPU User (%)",
            "CPU System (%)",
            "CPU Nice (%)",
            "CPU Idle (%)",
            "CPU Wait (%)",
            "CPU Hardware Interrupt (%)",
            "CPU Software Interrupt (%)",
            "CPU Stolen (%)",

            "Memory Total (MiB)",
            "Memory Free (MiB)",
            "Memory Used (MiB)",
            "Memory Buffer Cache (MiB)",

            "Swap Total (MiB)",
            "Swap Free (MiB)",
            "Swap Used (MiB)",

            "Memory Available (MiB)",

            "Disk Read (MB/s)",

            "Disk Write (MB/s)",

            "Net RX (MB/s)",

            "Net TX (MB/s)",

            "Top Process 1 Name",

            "Top Process 1 CPU (%)",

            "Top Process 1 Mem (%)",

            "Top Process 2 Name",

            "Top Process 2 CPU (%)",

            "Top Process 2 Mem (%)",

        ])

        # ------------------------------------------------------
        # GraphDB Performance
        # ------------------------------------------------------

        graphdb.append(

            common_columns +

            [

                "CPU Load (%)",

                "Heap Used (GiB)",

                "Heap Committed (GiB)",

                "Heap Max (GiB)",

                "Heap Init (GiB)",

                "NonHeap Used (MiB)",

                "NonHeap Committed (MiB)",

                "NonHeap Max (GiB)",

                "Threads",

                "Open File Descriptors",

                "Max File Descriptors",

                "Garbage Collections",

                "Class Count",

                "Data Dir Free (GiB)",

                "Data Dir Used (GiB)",

                "Logs Dir Free (GiB)",

                "Logs Dir Used (GiB)",

                "Work Dir Free (GiB)",

                "Work Dir Used (GiB)",

                "Disk Read (MB/s)",

                "Disk Write (MB/s)",

                "Query Count",

                "Avg Query Latency (ms)",

                "Max Query Latency (ms)",

                "Slow Query Count",

                "Active Connections",

                "Idle Connections",

            ]

        )

        # ------------------------------------------------------
        # Batch Info
        # ------------------------------------------------------

        batch.append(

            [

                "Batch",

                "Log ID",

                "Domain Count",

                "Target Rule Count",

                "Record Count",

                "TrialGen (s)",

                "Imputation (s)",

                "P21 Validation (s)",

                "Kwalify Upload (s)",

                "Convert (s)",

                "Validate (s)",

                "Consolidate (s)",

                "Total Runtime (s)",

                "Full Pipeline Runtime (s)",

            ]

        )

        # ------------------------------------------------------
        # Step Timeline
        # ------------------------------------------------------

        step_timeline.append(
            [
                "Batch",
                "Log ID",
                "Step Order",
                "Step Name",
                "Start Time",
                "End Time",
                "Duration (s)",
            ]
        )

        # ------------------------------------------------------
        # Sampling Config
        # ------------------------------------------------------

        sampling_config.append(
            [
                "Sample Type",
                "Description",
                "First Capture Delay (s)",
                "Interval (s)",
            ]
        )

        sampling_config.append(
            [
                "Checkpoint",
                "A single snapshot taken at a fixed pipeline-step boundary "
                "(e.g. Before TrialGen, After Rule Selection). "
                "Step Elapsed (s) is always 0.",
                "",
                "",
            ]
        )

        sampling_config.append(
            [
                "Interval",
                "Repeated snapshots taken periodically while a long-running "
                "step is in progress, in addition to that step's own "
                "before/after Checkpoint captures. Step Elapsed (s) is the "
                "time since interval sampling started for that step.",
                FIRST_CAPTURE_SECONDS,
                CAPTURE_INTERVAL_SECONDS,
            ]
        )

        sampling_config.append([])

        sampling_config.append(
            [
                "Interval-Sampled Steps",
                "Wrapped Call",
            ]
        )

        sampling_config.append(
            [
                "During Study Generation",
                "TrialGen_Auto/core/trialgen.py — generate_dataset() + 15s wait",
            ]
        )

        sampling_config.append(
            [
                "During Error Injection",
                "Error_Injection_Auto/core/injector.py — wait_for_results()",
            ]
        )

        sampling_config.append(
            [
                "During P21 Validation",
                "P21_Run_Auto/main.py — validator.validate()",
            ]
        )

        sampling_config.append(
            [
                "During Validation",
                "Kwalify_Run_Auto/core/validation_manager.py — self.validate(study_name)",
            ]
        )

        # ------------------------------------------------------
        # Thresholds
        # ------------------------------------------------------
        # Matches Metric_Report_Template_v2.xlsx's Thresholds sheet
        # exactly. Summary's Latest Run Snapshot references these cells
        # directly (=Thresholds!A2 etc.), so column order here is load-
        # bearing, not just cosmetic.

        thresholds.append(
            [
                "Scope",
                "Metric",
                "Direction",
                "Warning Threshold",
                "Critical Threshold",
                "Notes",
            ]
        )

        for metric in SUMMARY_METRICS:

            thresholds.append(
                [
                    metric["scope"],
                    metric["metric"],
                    metric["direction"],
                    metric["warning"],
                    metric["critical"],
                    metric["notes"],
                ]
            )

        # ------------------------------------------------------
        # Summary
        # ------------------------------------------------------
        # Matches Metric_Report_Template_v2.xlsx's Summary sheet exactly:
        # a "Latest Run Snapshot" (9 metrics as rows, scoped to the single
        # most recent Log ID via MAXIFS/MINIFS filtered on each sheet's
        # Log ID column) plus a "Trend Across Runs" table (one row per
        # Batch Info row, pre-filled for SUMMARY_PROVISION_ROWS runs).
        # Pure formulas, no automation logic.

        summary_header_rows = []

        summary.append(
            [
                "Summary / Dashboard",
            ]
        )

        summary.append(
            [
                "Assumes: Batch Info has exactly one row per run (Log ID), "
                "appended in order with no gaps; Timepoint / Step names "
                "match across Dev/Test/GraphDB Performance sheets. If the "
                "automation appends differently, these formulas will need "
                "adjusting. Aggregate formulas scan rows 2-20000 (Dev/Test/"
                "GraphDB) and 2-2000 (Batch Info) rather than whole "
                "columns, for recalculation speed -- extend those bounds "
                "if you outgrow them.",
            ]
        )

        summary.append([])

        summary.append(
            [
                "Latest Log ID:",
                "=IF(COUNTA('Batch Info'!B2:B2000)=0,\"\","
                "INDEX('Batch Info'!B2:B2000,COUNTA('Batch Info'!B2:B2000)))",
            ]
        )

        summary.append(
            [
                "Latest Batch:",
                "=IF($B$4=\"\",\"\",INDEX('Batch Info'!A2:A2000,"
                "COUNTA('Batch Info'!B2:B2000)))",
            ]
        )

        summary.append([])

        summary.append(
            [
                "Latest Run Snapshot",
            ]
        )

        summary_header_rows.append(summary.max_row)

        summary.append(
            [
                "Scope",
                "Metric",
                "Value",
                "Direction",
                "Warning",
                "Critical",
                "Status",
            ]
        )

        summary_header_rows.append(summary.max_row)

        for index, metric in enumerate(SUMMARY_METRICS):

            row = summary.max_row + 1

            threshold_row = index + 2  # Thresholds data starts at row 2

            # Batch Info has no Time column, so its Log ID sits at column B,
            # not C like Dev/Test/GraphDB Performance.

            log_id_column = (
                "B"
                if metric["sheet"] == BATCH_INFO_SHEET
                else "C"
            )

            value_formula = (
                f'=IF($B$4="","",IF($D{row}="Above",'
                f"_xlfn.MAXIFS('{metric['sheet']}'!{metric['column']}2:"
                f"{metric['column']}20000,'{metric['sheet']}'!{log_id_column}2:"
                f"{log_id_column}20000,$B$4),"
                f"_xlfn.MINIFS('{metric['sheet']}'!{metric['column']}2:"
                f"{metric['column']}20000,'{metric['sheet']}'!{log_id_column}2:"
                f"{log_id_column}20000,$B$4)))"
            )

            status_formula = (
                f'=IF(OR($B$4="",C{row}=""),"",IF($D{row}="Above",'
                f'IF(C{row}>=$F{row},"CRITICAL",IF(C{row}>=$E{row},"WARNING","OK")),'
                f'IF(C{row}<=$F{row},"CRITICAL",IF(C{row}<=$E{row},"WARNING","OK"))))'
            )

            summary.append(
                [
                    f"=Thresholds!A{threshold_row}",
                    f"=Thresholds!B{threshold_row}",
                    value_formula,
                    f"=Thresholds!C{threshold_row}",
                    f"=Thresholds!D{threshold_row}",
                    f"=Thresholds!E{threshold_row}",
                    status_formula,
                ]
            )

        summary.append([])

        summary.append(
            [
                "Trend Across Runs",
            ]
        )

        summary_header_rows.append(summary.max_row)

        summary.append(
            [
                "One row per run, aligned to Batch Info row-for-row. "
                f"Pre-filled for {SUMMARY_PROVISION_ROWS} runs -- drag the "
                "last formula row down further if the automation exceeds "
                "that.",
            ]
        )

        summary.append([])

        summary.append(
            [
                "Log ID",
                "Batch",
                "Validate (s)",
                "Total Runtime (s)",
                "Full Pipeline Runtime (s)",
                "Dev Min Mem Avail (MiB)",
                "Test Min Mem Avail (MiB)",
                "GraphDB Max Heap Used (GiB)",
                "GraphDB Max CPU Load (%)",
                "GraphDB Max Slow Query Count",
            ]
        )

        summary_header_rows.append(summary.max_row)

        for offset in range(SUMMARY_PROVISION_ROWS):

            row = summary.max_row + 1

            batch_info_row = offset + 2

            log_id_cell = f"A{row}"

            summary.append(
                [
                    f"=IF('Batch Info'!B{batch_info_row}=\"\",\"\","
                    f"'Batch Info'!B{batch_info_row})",
                    f'=IF(${log_id_cell}="","",\'Batch Info\'!A{batch_info_row})',
                    f'=IF(${log_id_cell}="","",\'Batch Info\'!K{batch_info_row})',
                    f'=IF(${log_id_cell}="","",\'Batch Info\'!M{batch_info_row})',
                    f'=IF(${log_id_cell}="","",\'Batch Info\'!N{batch_info_row})',
                    f'=IF(${log_id_cell}="","",_xlfn.MINIFS(\'Dev Performance\'!AD2:AD20000,'
                    f"'Dev Performance'!C2:C20000,${log_id_cell}))",
                    f'=IF(${log_id_cell}="","",_xlfn.MINIFS(\'Test Performance\'!AD2:AD20000,'
                    f"'Test Performance'!C2:C20000,${log_id_cell}))",
                    f'=IF(${log_id_cell}="","",_xlfn.MAXIFS(\'GraphDB Performance\'!H2:H20000,'
                    f"'GraphDB Performance'!C2:C20000,${log_id_cell}))",
                    f'=IF(${log_id_cell}="","",_xlfn.MAXIFS(\'GraphDB Performance\'!G2:G20000,'
                    f"'GraphDB Performance'!C2:C20000,${log_id_cell}))",
                    f'=IF(${log_id_cell}="","",_xlfn.MAXIFS(\'GraphDB Performance\'!AE2:AE20000,'
                    f"'GraphDB Performance'!C2:C20000,${log_id_cell}))",
                ]
            )

        # ------------------------------------------------------
        # Formatting
        # ------------------------------------------------------

        for sheet in workbook.worksheets:

            header_rows = [1]

            freeze_panes = "A2"

            if sheet.title == INTERPRETATION_SHEET:

                header_rows = interpretation_header_rows

            elif sheet.title == SUMMARY_SHEET:

                header_rows = summary_header_rows

                freeze_panes = "A9"

            for row in header_rows:

                for cell in sheet[row]:

                    cell.font = Font(
                        bold=True,
                    )

                    cell.fill = header_fill

                    cell.border = border

            sheet.freeze_panes = freeze_panes

        workbook.save(
            REPORT_FILE
        )