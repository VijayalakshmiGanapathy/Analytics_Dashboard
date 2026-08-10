# Metric Report — Template v2 Upgrade Plan

## Objective

Upgrade `Metric_Logger` so the generated `Metric_Report.xlsx` matches the refined
`Metric_Report_Template_v2.xlsx` (Summary dashboard, Sampling Config, Step Timeline,
and Thresholds sheets, plus new columns on Dev/Test/GraphDB Performance and Batch Info).

Source files compared: `Metric_Report 1.xlsx` (current automation output, same
content as the tracked `Data/Static/Metric_Report.xlsx`) vs.
`Metric_Report_Template_v2.xlsx` (refined template, now tracked at
[`Data/Static/Metric_Report_Template_v2.xlsx`](../Data/Static/Metric_Report_Template_v2.xlsx)).

---

## What v2 Adds

| Sheet | Change |
|---|---|
| Summary | **New.** Latest-run pass/warning/critical snapshot against Thresholds, plus a trend table across all runs. Pure formulas (MAXIFS/MINIFS), no automation logic — but formulas hardcode column letters, so this sheet must be built last, after final column layout is locked. |
| Sampling Config | **New.** Static reference table describing Checkpoint vs. Interval sampling. |
| Thresholds | **New.** Static table of Warning/Critical thresholds per metric/scope, feeds Summary. |
| Step Timeline | **New.** Canonical start/end time per pipeline step per run — join key between Batch Info durations and the Timepoint/Step samples elsewhere. No existing data model for this. |
| Dev / Test Performance | + `Sample Type`, `Step Elapsed (s)` after Timepoint/Step. + `Disk Read/Write (MB/s)`, `Net RX/TX (MB/s)`, `Top Process 1/2 Name/CPU%/Mem%` appended at the end. |
| GraphDB Performance | + `Sample Type`, `Step Elapsed (s)`. + `Disk Read/Write (MB/s)`, `Query Count`, `Avg/Max Query Latency (ms)`, `Slow Query Count`, `Active/Idle Connections` appended at the end. |
| Batch Info | + `Full Pipeline Runtime (s)` = TrialGen+Imputation+P21 Validation+Kwalify Upload+Total Runtime (the existing `Total Runtime (s)` only covers Convert+Validate+Consolidate). |
| Interpretation | Glossary rows for all of the above, changelog line, corrected bold-row indices. |

---

## Scope Decision (2026-07-17)

**Query Count / Avg Query Latency / Max Query Latency are dropped from this pass,
deferred to a future phase.** GraphDB's REST monitoring API does not expose them —
confirmed by live probe (see below). Producing real values would require
instrumenting the Validation Service's own SPARQL calls
(`Validation/app/converter_service.py`, `custom_rule_graphdb_service.py`) with local
timing, which is cross-service scope beyond `Metric_Logger`. **Slow Query Count is
kept** — it's directly available.

---

## Confirmed Technical Findings (live probe, 2026-07-17)

Probed Dev (`103.189.89.119`) and Test (`103.189.89.49`) over SSH using the creds
already in `config.py:43-75`, and GraphDB's monitoring endpoints on
`103.189.89.49:7201`.

- **Disk/Net I/O:** `/proc/diskstats` and `/proc/net/dev` work on **both** servers.
  `iostat`/`sar` are installed on Dev but **not** on Test — so `/proc` is the only
  approach that works on both. These are cumulative counters since boot, not rates:
  computing MB/s requires the collector to hold the previous reading and divide the
  delta by elapsed time (new stateful requirement, not a stock parse-and-go).
- **Top-N process attribution:** `top -b -n1` already returns full process rows once
  the current `head -5` truncation (`config.py:56-58,78-80`) is dropped. No new SSH
  command needed, just a parser change.
- **GraphDB query/connection metrics:** `/rest/monitor/repository/{repoId}` (Prometheus
  text format, same shape the existing `parse_graphdb()` already consumes) exposes
  `graphdb_slow_queries_count`, `graphdb_active_transactions`, `graphdb_open_connections`,
  `graphdb_suboptimal_queries_count`, entity pool stats. Repos available on Test
  GraphDB: `SDTMIG_v3-4_DATA`, `Rules_Test_1`, `Test_Custom`.
- **GraphDB query count/latency:** `/rest/monitor/query` returns 405 (OPTIONS) / 406
  (GET) — not a usable aggregate-stats endpoint on GraphDB 11.4.0. Confirms the scope
  decision above.

---

## Phased Plan

### Phase 0 — Fix the stale-workbook bug (blocker, do first)
Every later phase adds more concurrent writers/sheets. VR3's own `PerformanceMonitor`
loads the workbook once at `start()` and saves that stale in-memory copy at `stop()`,
overwriting every row every child-process automation wrote in between — root-caused
in [`METRIC_LOGGER_DIAGNOSIS.md`](METRIC_LOGGER_DIAGNOSIS.md). Gets worse with a
Step Timeline sheet that multiple stages append to across process boundaries, so this
must land before Phase 5.
- Files: `metric_logger.py` (`stop()`), `VR3 Automation/main.py`

### Phase 1 — Low-risk additive changes
- `Batch Info`: add `Full Pipeline Runtime (s)` as column 14 (formula) —
  `excel_writer.py` `write_batch_info()` mapping dict, `workbook.py` header
- Add a `capture()` call for the P21 stage (`P21_Run_Auto/main.py`) so it has a
  Timepoint/Step row like every other stage — currently the only stage with no
  snapshot at all
- Interpretation sheet text for the pieces that don't depend on later phases

### Phase 2 — Column schema migration (Dev/Test/GraphDB Performance)
Inserts `Sample Type` + `Step Elapsed (s)` after `Timepoint/Step`, shifting every
existing column right by 2. Must land before Phase 3 (new columns append after this
shift) and before Phase 6 (Summary's formulas hardcode column letters that only
resolve correctly post-migration).
- Files: `workbook.py` (headers), `excel_writer.py` (`_write_top_metrics()`,
  `write_graphdb()`, `apply_logid_shading()` — every hardcoded column index),
  `metric_logger.py`/`collector.py` (`capture()` needs to pass
  `sample_type="Checkpoint"` / `step_elapsed=0` by default)
- **Highest audit risk** — every hardcoded column reference in the writer needs
  checking; the change most likely to silently misalign a workbook if missed

### Phase 3a — Dev/Test disk I/O, network I/O, top-2 process attribution
- New `/proc/diskstats` + `/proc/net/dev` SSH commands, new `Parser` methods with
  delta-based rate computation (collector must hold previous reading per server)
- Drop `head -5` truncation on `top`, parse process rows for top-2 by CPU
- Files: `config.py`, `collector.py`, `parser.py`, `ssh_client.py`,
  `excel_writer.py` (`_write_top_metrics()`)

### Phase 3b — GraphDB disk I/O + Slow Query Count + connections
- Disk I/O via the GraphDB host's `/proc/diskstats` (same approach as 3a)
- `Slow Query Count` ← `graphdb_slow_queries_count`, `Active/Idle Connections` ←
  `graphdb_active_transactions`/`graphdb_open_connections` from
  `/rest/monitor/repository/{repoId}`
- Query Count / Avg / Max Query Latency: **out of scope, see Scope Decision above**
- Files: `config.py`, `collector.py`, `parser.py`, `excel_writer.py` (`write_graphdb()`)

### Phase 4 — Generalize interval sampling
Depends on Phase 2 (`Sample Type`/`Step Elapsed` columns must exist). Today only
"During Validation" is sampled periodically, via `_validation_monitor()`
(`metric_logger.py:132-153`, hardcoded 30s first-capture + 60s interval from
`config.py:92-94`).
- Extract the monitor-thread pattern into a reusable helper, not validation-specific
- Decide which other steps qualify as "long" (>15s) from real Batch Info durations,
  wire the interval monitor around those call sites

### Phase 5 — Step Timeline sheet
No start/end-timestamp data model exists today — only elapsed-duration floats from
`StepTimer`/`Timer` (`core/timer.py`, duplicated across 6 modules) fed directly into
specific `batch_info()` fields.
- New `write_step_timeline()` in `excel_writer.py`, new headers in `workbook.py`
- Every existing timer-wrapped stage (`TrialGen_Auto/main.py`,
  `Error_Injection_Auto/main.py`, `P21_Run_Auto/main.py`,
  `Kwalify_Run_Auto/core/validation_manager.py`,
  `Kwalify_Run_Auto/core/upload_manager.py`) needs to also emit start/end wall-clock
  timestamps, not just elapsed seconds
- New `Step Order` counter per `(batch, log_id)`

### Phase 6 — Summary, Sampling Config, Thresholds sheets (last)
`Sampling Config` and `Thresholds` are static tables and could technically land
earlier, but grouped here because Summary's formulas hardcode column letters
(`Dev Performance!AD`, `GraphDB Performance!H/G/AE`, `Batch Info!K/M/N`) that are
only correct once Phases 1, 2, and 3 are finalized.
- Add `Sampling Config`, `Thresholds` static sheets
- Add `Summary` sheet with MAXIFS/MINIFS/status formulas, verified against final
  column positions
- Finish remaining Interpretation sheet text, fix bold-row indices
  (`workbook.py:492-504`, currently hardcoded `[3, 9, 39, 64]`)

---

## Suggested Order

`0 → 1 → 2 → 3a → 3b → 4 → 5 → 6`, with a real end-to-end batch run + manual
workbook inspection as the verification step after each phase before moving to the
next.

---

## Status

- **Phase 0 — audited, no code change needed.** `VR3 Automation/main.py` no longer
  instantiates `PerformanceMonitor` (someone removed it after the diagnosis doc was
  written); `Runner.run_pipeline()` runs child processes strictly sequentially via
  blocking `subprocess.run()`, so there's no remaining stale-writer path. Confirmed
  live: `Data/Static/Metric_Report.xlsx` has real accumulated rows in Dev/Test/GraphDB
  Performance, not header-only.
- **Phase 1 — done.** `Full Pipeline Runtime (s)` added as Batch Info column 14
  (Excel formula `=F+G+H+I+M`, written in `write_batch_info()`), Interpretation
  glossary row added, P21 stage now gets a `capture()` snapshot
  (`P21_Run_Auto/main.py`, step "Before P21 Validation"). Verified against an
  isolated test workbook (headers, formula, row-merge logic all correct).
- **Phase 2 — done.** `Sample Type` + `Step Elapsed (s)` inserted after
  `Timepoint / Step` on Dev/Test/GraphDB Performance (`workbook.py` headers +
  Interpretation glossary rows for both sections; `excel_writer.py`
  `common_columns()`/`_write_top_metrics()`/`write_dev()`/`write_test()`/
  `write_graphdb()`/`write()` all thread `sample_type="Checkpoint"`,
  `step_elapsed=0` defaults through; `metric_logger.py` `capture()` exposes the
  same two params). `apply_logid_shading()` and `write_batch_info()` needed no
  changes — both only touch columns before the insertion point (Log ID stays at
  column 3). Interpretation bold-header rows re-indexed `[3, 9, 39, 64]` →
  `[3, 9, 41, 68]` (2 new rows land in each of the two glossary sections before
  GraphDB's header, then 2 more before Batch Info's). `collector.py` needed no
  change — it only returns raw device metrics, unrelated to sample metadata.
  Verified on an isolated test workbook: headers, column alignment, row values,
  and bold-row placement all correct; every existing `capture()` call site in
  the repo keeps working unmodified since the new params default.
- **Phase 3a — done.** Confirmed by live SSH probe (2026-07-17) that both Dev
  (103.189.89.119) and Test (103.189.89.49) have root on `vda1` with parent
  whole-disk device `vda`, and `eth0` as the only non-loopback,
  non-Docker-virtual interface with real traffic — these are now
  `PRIMARY_DISK_DEVICE`/`PRIMARY_NET_INTERFACE` in `config.py`, alongside the
  new `DISKSTATS_COMMAND`/`NET_DEV_COMMAND` and the `head -5` truncation
  dropped from `DEV_COMMAND`/`TEST_COMMAND`. `parser.py` gained
  `parse_diskstats()`, `parse_net_dev()`, `disk_io_rates()`, `net_io_rates()`
  (delta-based, take current+previous raw readings), plus process-table
  parsing folded into `parse_top()` for top-2-by-CPU. `collector.py` holds
  per-server previous raw readings + timestamp (`_previous_io` dict,
  `_collect_io()` helper) — first sample of a run correctly yields `None` for
  all 4 rate columns since there's no prior reading to diff against.
  `excel_writer.py` `_write_top_metrics()` appends the 10 new columns;
  `workbook.py` headers + Interpretation glossary rows added, bold-header rows
  re-indexed `[3, 9, 41, 68]` → `[3, 9, 51, 78]` (10 new Dev/Test glossary
  rows). Verified live end-to-end against real Dev/Test SSH data (two
  captures 3s apart): rates None on sample 1, real MB/s deltas on sample 2,
  top-2 processes parsed correctly.
- **Phase 3b — done.** Repository ID resolved by live probe: `SDTMIG_v3-4_DATA`
  matches `Kwalify_Run_Auto/config/constants.py`'s `SDTM_VERSION = "3.4"` and
  is the one (of three repos on Test GraphDB) that actually holds validation
  data — now `GRAPHDB_REPOSITORY_ID`/`GRAPHDB_REPOSITORY_COMMAND` in
  `config.py`. `collector.py` `collect_graphdb()` now also hits
  `/rest/monitor/repository/{id}` and merges it into the metrics dict via the
  *same* `parser.parse_graphdb()` (no new parser method needed — it was
  already a generic Prometheus-text line parser), plus runs its own
  independent `_collect_io()` disk-I/O tracking against the Test host (state
  key `"graphdb"`, kept separate from `"test"`'s tracking even though it's
  physically the same host/device, so Phase 4's per-step capture cadences
  can't cross-contaminate the two). Per the v2 table, GraphDB only gets
  Disk Read/Write (no Net RX/TX, unlike Dev/Test). `excel_writer.py`
  `write_graphdb()` appends 5 columns: Disk Read/Write (MB/s), Slow Query
  Count, Active Connections (`graphdb_active_transactions`), Idle Connections
  (`graphdb_open_connections`) — mapping confirmed against the live endpoint's
  own `# HELP` text. `workbook.py` headers + Interpretation glossary rows
  added, bold-header rows re-indexed `[3, 9, 51, 78]` → `[3, 9, 51, 83]`.
  Verified live end-to-end: repo stats matched the raw probe exactly
  (Slow Query Count 0, Active 26, Idle 0), disk rates None→real across two
  samples, existing infrastructure fields (CPU/Heap/etc.) untouched.
- **Phase 4 — done.** Read `Metric_Report_Phase_3.xlsx` in full first (per
  user request) to confirm Phase 3 landed correctly in real automation
  output — it did; also caught that Disk/Net I/O blanks weren't just "first
  sample of a run" but "first capture of every pipeline-stage process" (each
  stage is a separate OS process with its own fresh `Collector`), so tightened
  the Interpretation glossary wording for those columns to say that
  explicitly.

  For "which steps qualify as long (>15s)": real Batch Info durations from
  that same file — TrialGen 28.08s, Imputation 47.74s, P21 Validation 15.17s,
  Validate 76.61s (already interval-sampled) — qualify; Kwalify Upload 5.91s,
  Convert 9.53s, Consolidate 2.93s don't. Found `FIRST_CAPTURE_SECONDS = 30`
  meant TrialGen/P21 Validation would never actually get an interval sample
  even if wired up (both finish before the first-capture delay elapses) —
  flagged to the user, who chose to lower it to `10` (safe margin under P21's
  ~15s) rather than skip those two steps or add a per-call override.
  `CAPTURE_INTERVAL_SECONDS` (60) left unchanged — out of scope of what was
  approved.

  `metric_logger.py`: `_validation_monitor()`/`start_validation_monitor()`/
  `stop_validation_monitor()` generalized to `_interval_monitor(batch, step)`/
  `start_interval_monitor(batch, step)`/`stop_interval_monitor()` — same
  thread/event pattern, now takes `step` as a parameter and passes
  `sample_type="Interval"` + a real `step_elapsed` (measured from
  `start_interval_monitor()`) into `capture()` instead of Phase 2's
  placeholder defaults. Wired around the actual long-running call in each
  qualifying stage: `TrialGen_Auto/core/trialgen.py` (the `generate_dataset()`
  + 15s wait), `Error_Injection_Auto/core/injector.py`
  (`wait_for_results()`), `P21_Run_Auto/main.py` (`validator.validate()`),
  and `Kwalify_Run_Auto/core/validation_manager.py` (renamed call site,
  same `self.validate(study_name)` span as before). Verified live: interval
  thread fires at ~10s with `Sample Type=Interval` and a real
  `Step Elapsed (s)`, surrounding checkpoints stay `Checkpoint`/`0`,
  `stop_interval_monitor()` interrupts the thread early rather than blocking
  to the next 60s boundary.
- **Phase 5 — skipped per user request** (independent of Phase 6, deferred
  rather than dropped). Still open: no start/end wall-clock timestamp data
  model exists, only elapsed-duration floats from `StepTimer`/`Timer`.
- **Phase 6 — done.** Read `Metric_Report_Phase_4.xlsx` first (per user
  request) to confirm Phase 4 landed correctly — it did (TrialGen and P21
  Validation each got exactly 1 interval sample at 10s, Validate got 2 at
  ~10s/~72.6s); one non-bug observation: `During Error Injection` produced
  zero interval rows in that run because `wait_for_results()` apparently
  resolved in under 10s that time — timing-dependent, not a defect.

  Thresholds needed real Warning/Critical values with no source in the code
  — flagged to the user, who approved a proposed default set (10 metrics:
  Dev/Test CPU Utilization, Dev/Test Memory Available, Dev/Test Swap Used,
  GraphDB Heap Utilization, GraphDB CPU Load, GraphDB Slow Query Count, Full
  Pipeline Runtime), tuned to ranges already seen in real runs (e.g. Test's
  lower Memory Available threshold since it normally runs ~900MB free).

  Two of those metrics needed a value that doesn't exist as a single raw
  column (CPU Utilization % = User+System; GraphDB Heap Utilization % =
  Used/Max) — rather than fragile array/dynamic-array formulas, added them
  as plain per-row formula columns on Dev/Test Performance (`CPU Utilization
  (%)`, col AO) and GraphDB Performance (`Heap Utilization (%)`, col AE),
  same pattern as Phase 1's `Full Pipeline Runtime` column
  (`excel_writer.py` `_write_top_metrics()`/`write_graphdb()`).

  New sheets (`workbook.py`): **Summary** (created at index 0 — the landing
  tab), **Sampling Config**, **Thresholds** — all driven from one
  `SUMMARY_METRICS` list (label, source sheet, column, direction,
  warning/critical) so Thresholds' table and Summary's formulas can't drift
  apart. Summary is pure formulas, no automation logic: one row per Batch
  Info row (same row number — Summary row R reads Batch Info row R
  directly), pre-provisioned for 50 rows. Per metric: Latest (via
  `LOOKUP(2,1/(BatchCol=ThisBatch),MetricCol)` — not a Time-based MAXIFS,
  because Time is a formatted string not a real Excel datetime and MAXIFS
  can't compare it numerically), Status (Pass/Warning/Critical against
  Thresholds, direction-aware), Worst-All-Runs (MAXIFS/MINIFS filtered by
  batch), plus an Overall Status column (worst status across all 10
  metrics for that batch).

  **Real bug caught and fixed via live Excel verification, not just syntax
  checking**: openpyxl doesn't add the `_xlfn.` prefix that Excel's file
  format requires for functions introduced after Excel 2007 (`MAXIFS`,
  `MINIFS`, etc.) when a formula is injected as raw text. Without it, Excel
  silently fails to recognize the function (shows `_xludf.MAXIFS`, evaluates
  to blank) — the Worst-All-Runs columns were all coming back empty. Fixed
  by writing `_xlfn.MAXIFS`/`_xlfn.MINIFS` explicitly. Caught this by
  actually driving Excel via COM automation (`pywin32`, installed for this
  purpose) to force a real recalculation and reading back computed values
  with `openpyxl(data_only=True)` — static syntax checking alone would have
  missed it, since `MAXIFS(...)` parses as valid formula text either way.

  Verified end-to-end after the fix with known synthetic values spanning
  Pass/Warning/Critical across two batches: every Latest/Status/Worst value
  and the Overall Status matched hand-computed expectations exactly, and
  MAXIFS/MINIFS correctly isolated BatchA's bad values from BatchB (BatchB
  stayed Pass, unaffected by BatchA's Critical rows).

  Adding the 2 new sheet-description rows (Summary, Sampling Config,
  Thresholds) plus the 2 new derived-metric glossary rows plus the
  Summary/Sampling-Config/Thresholds glossary blocks shifted the
  Interpretation bold-header rows: `[3, 9, 52, 85]` → `[3, 12, 55, 88]`.
- **Phase 5 — done.** New `Step Timeline` sheet (`Batch`, `Log ID`,
  `Step Order`, `Step Name`, `Start Time`, `End Time`, `Duration (s)`),
  positioned right after Batch Info. `Step Order` is determined the same way
  `write_batch_info()` already finds an existing row — scan existing Step
  Timeline rows for the same (Batch, Log ID), take the max Step Order found
  + 1 — rather than any new cross-process counter, since each pipeline stage
  is a separate OS process with no shared in-memory state (same constraint
  Phase 3a's I/O-rate collector hit). `excel_writer.py` gained
  `write_step_timeline()`, `metric_logger.py` gained
  `record_step_timeline()`. Wired around the same `StepTimer` span already
  reported to each step's Batch Info column, capturing wall-clock
  `datetime.now()` immediately before/after: `TrialGen_Auto/main.py`
  (TrialGen), `Error_Injection_Auto/main.py` (Imputation),
  `P21_Run_Auto/main.py` (P21 Validation),
  `Kwalify_Run_Auto/core/upload_manager.py` (Kwalify Upload),
  `Kwalify_Run_Auto/core/validation_manager.py` (Convert, Validate,
  Consolidate — 3 separate steps in one file). Duration (s) reuses the same
  elapsed value already sent to Batch Info rather than recomputing from the
  timestamps, so the two sheets can't disagree.

  Adding the sheet-description row shifted the Interpretation bold-header
  rows again: `[3, 12, 55, 88]` → `[3, 13, 56, 89]`.

  Verified in isolation: simulated 3 separate `PerformanceMonitor` instances
  (standing in for 3 separate OS processes) writing to the same (Batch,
  Log ID) — Step Order correctly came out 1, 2 in call order; a different
  batch independently started at 1, confirming per-batch isolation. Full
  fresh-workbook build confirmed all 9 sheets (Summary, Interpretation,
  Dev/Test/GraphDB Performance, Batch Info, Step Timeline, Sampling Config,
  Thresholds) construct cleanly with headers landing on the recomputed rows.

**Template found and Summary/Thresholds rebuilt to match it exactly
(2026-07-17).** User noticed the Summary sheet didn't look like
`Metric_Report_Template_v2.xlsx` — turned out that file was never actually
read during Phases 1–6; it lives at `Metric_Logger/Metric_Report_Template_v2.xlsx`,
not `Data/Static/...` as this doc's header claimed, so Summary/Thresholds
were designed from the plan's prose description plus approved generic
defaults rather than copied from the real template. Reading the template
revealed a genuinely different, already-calibrated design (confirmed with
user to adopt it exactly, not just borrow ideas):
- **Summary** is two sections, not one combined per-batch table: "Latest
  Run Snapshot" (9 metrics as rows, scoped to the single most recent Log ID
  via `MAXIFS`/`MINIFS` filtered on each sheet's Log ID column — Dev/Test/
  GraphDB Performance keep it at column C, but **Batch Info has no Time
  column so its Log ID is column B**, a real bug caught via Excel
  recalculation testing: two Batch-scope metrics silently read the wrong
  column and always showed 0) and "Trend Across Runs" (one row per Batch
  Info row, pre-filled 200 rows, a curated 8-metric set — Validate(s),
  Total Runtime(s), Full Pipeline Runtime(s), Dev/Test Min Mem Available,
  GraphDB Max Heap Used/CPU Load/Slow Query Count).
- **Thresholds** uses 9 metrics calibrated against a real prior run (notes
  like "Demo run min was 1275 MiB"), not the 10 generic ones approved
  earlier — e.g. Dev/Test **CPU Idle (%)** (Below) instead of a computed
  CPU Utilization (%), GraphDB **Heap Used (GiB)** (Above, raw value)
  instead of a computed Heap Utilization (%). Both of my earlier helper
  columns became unnecessary and were removed — the template's thresholds
  work directly off existing raw columns.
- **GraphDB Performance** got its 3 placeholder columns back (`Query
  Count`, `Avg Query Latency (ms)`, `Max Query Latency (ms)` — always
  blank, API doesn't expose them, kept only to match template column
  positions), which also fixed `Slow Query Count`'s position to match the
  template's `AE` exactly (was `AB` after the Scope Decision dropped those
  3 columns entirely instead of leaving them as placeholders).
- Net effect: Dev/Test Performance (40 cols), GraphDB Performance (33
  cols), and Thresholds (10 rows) now match the template's dimensions
  exactly.

Verified live via Excel COM recalculation (two synthetic runs, older
normal + newer Critical/Warning/OK spanning all 9 metrics): Latest Run
Snapshot correctly scoped to only the newest Log ID, every status matched
hand-computed expectations after the Batch Info column-B fix, Trend Across
Runs showed correct per-run values, header bolding and freeze panes
(`A9`, matching template) all correct.

All 6 phases (0–6, ex-numbering) now complete. User ran the full automation
end-to-end (`Metric_Report.xlsx`) and found 3 issues in the Interpretation
sheet's layout, now fixed:
- **Sheet order**: `Interpretation` now created first (tab 1), `Summary`
  second — previously Summary was first and Interpretation second.
- **Interpretation content order**: both the "Sheet Descriptions" table and
  the glossary sections now follow tab order (Summary, Dev/Test Performance,
  GraphDB Performance, Batch Info, Step Timeline, Sampling Config/
  Thresholds) — previously Summary/Step Timeline/Sampling Config/Thresholds
  were appended at the end regardless of where they actually sit in the tab
  bar.
- **Missing highlighting, real bug**: the 3 newest section headers (Summary,
  Step Timeline, Sampling Config/Thresholds) were never added to the
  hardcoded `header_rows = [3, 13, 56, 89]` list, so they silently never got
  the bold/fill/border treatment every other section header has. Root cause
  was the hand-counted-row-number approach itself — it had already required
  re-computation after nearly every phase in this plan. Fixed properly, not
  just patched: `header_rows` for Interpretation is now built up
  automatically (`interpretation_header_rows.append(interpretation.max_row)`
  right after writing each header row) instead of hardcoded, so this class
  of bug can't recur regardless of future content changes.

Verified: fresh-build sheet order, Sheet Descriptions order, and all 7
section headers (previously only 4) confirmed bold via `font.bold` check.
