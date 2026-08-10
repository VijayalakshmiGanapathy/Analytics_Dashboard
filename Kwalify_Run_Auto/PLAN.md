# Kwalify Run Automation — Plan & Roadmap

## Overview

Kwalify Run Automation automates the complete validation workflow for Kwalify studies end to end:

1. Login to Backend API
2. Detect available study batches
3. Create study (if required) + configure domains
4. Upload SDTM datasets
5. Run conversion
6. Run validation
7. Run consolidation
8. Download Validation Report (Selenium, frontend)
9. Rename and organize reports
10. Generate execution logs + performance metrics (via `Metric_Logger`)

Objective: minimal manual intervention during validation runs, with consistent outputs and execution logs.

---

## Architecture — Modules & Responsibilities

```
Kwalify_Run_Auto/
├── main.py                       Orchestrator — see "Execution Flow" below
├── core/
│   ├── api_client.py             APIClient — shared requests.Session wrapper, retry loop
│   ├── auth.py                   AuthManager — logs in via .env creds, stores bearer token on APIClient
│   ├── study_manager.py          StudyManager — batch discovery, study existence/creation, domain config
│   ├── upload_manager.py         UploadManager — uploads every CSV in a batch's `imputed/` folder
│   ├── validation_manager.py     ValidationManager — convert → validate → consolidate workflow
│   ├── report_downloader.py      ReportDownloader — Selenium: logs into frontend, downloads/renames report
│   ├── logger.py                 Structured logging (console + rotating file), per-run EXECUTION_ID
│   └── timer.py                  StepTimer / Timer — perf_counter-based elapsed-time helpers
├── config/
│   ├── config.py                 Environment-tunable settings (paths, modes, timeouts, credentials via .env)
│   └── constants.py               Fixed values: API base URLs, endpoints, study defaults (sponsor, SDTM version, etc.)
├── chrome_profile/                Persisted Chrome profile (frontend session/login) used by ReportDownloader
├── downloads/                     Selenium's temp download landing folder before files are moved/renamed
├── cache/                         (present, not currently read from in code — reserved)
└── logs/automation.log            Rotating log, one EXECUTION_ID per run
```

### Module detail

**`core/api_client.py` — `APIClient`**
Wraps a single `requests.Session`. `set_token()` attaches a `Bearer` JWT to all subsequent requests. `request()` is the single retry point for every HTTP call: on `requests.RequestException` it retries up to `retries` (or `MAX_RETRIES` if not given) times, sleeping `RETRY_DELAY` seconds between attempts, then re-raises the last exception. Non-2xx responses print status/body and raise via `raise_for_status()` (the `raise_for_status()` line at the top is commented out — the manual `if not response.ok` check below it is what's actually live).

**`core/auth.py` — `AuthManager`**
Reads `USERNAME`/`PASSWORD` from `.env` (via `python-dotenv`), POSTs to `AUTH_BASE_URL + LOGIN_ENDPOINT`, and stores the returned `access_token` on the shared `APIClient`. Called once per `main()` run, before any study work.

**`core/study_manager.py` — `StudyManager`**
- `get_batches()` — lists batch folders from `BATCHES_FOLDER` per `RUN_MODE`/`SINGLE_BATCH` (or the `run_mode`/`batch` args passed in from `main.py`, which come from VR3 Automation's orchestrator when run as a pipeline stage).
- `study_exists()` / `create_study()` — checks/creates the study via the Study API, using fixed defaults from `constants.py` (sponsor, SDTM version, etc.) plus the batch name.
- `get_batch_domains()` — inspects each CSV filename under `<batch>/imputed/` to infer required SDTM domains (`SUPP*` → `SUPPQUAL`, else first 2 letters of filename).
- `get_domain_mapping()` / `save_domains()` — maps detected domain codes to backend domain-definition IDs and saves them to the study.

**`core/upload_manager.py` — `UploadManager`**
Uploads every `*.csv` under `<batch>/imputed/` to `/study/studies/{study_name}/files/upload`, one file per request (`overwrite=False`, `retain_versions=True`). If the backend reports `status == "exists"` the file is counted as skipped rather than re-uploaded (this is what produced the `"already exists"` warnings in the incident log below — expected/idempotent behavior on a batch that was already uploaded).

**`core/validation_manager.py` — `ValidationManager`**  *(see Known Gaps — this is where the bug lives)*
- `convert()` — POST `/validation/convert/`, blocking, no timeout.
- `validate()` — POST `/validation/validate/` with `timeout=VALIDATE_INITIAL_TIMEOUT`. On `requests.exceptions.Timeout`, falls back to `_poll_for_new_run()`.
- `_list_run_ids()` — GET `/runs/`, returns `{run_id: run}` for the study.
- `_poll_for_new_run()` — polls `_list_run_ids()` every `VALIDATE_POLL_INTERVAL`s, for up to `VALIDATE_POLL_MAX_WAIT`s, looking for any `run_id` not present in the pre-validate snapshot. **Treats "run_id appeared in the list" as "validation is done"** — this is the bug (see Known Gaps).
- `consolidate()` — POST `/validation/consolidate/`, blocking, no timeout.
- `run_validation()` — orchestrates convert → validate → consolidate for one study, recording step timing and `Metric_Logger` capture points at each stage boundary if a `monitor` was passed in.

**`core/report_downloader.py` — `ReportDownloader`**
Selenium/Chrome automation against the frontend (`FRONTEND_URL`, from `constants.py`/`config.py`). Uses a persisted `chrome_profile/` dir so login can be skipped if the session is still valid. Navigates to the study's row in Study Management, finds the row matching `run_id` in Validation History, clicks download, waits (polling every 1s, up to 60s) for a non-`.crdownload` file to land in `downloads/`, then moves+renames it to `Data/Batches/<batch>/Kwalify Report/K_<batch[:3]>_<run_id>.xlsx`. Raises `RuntimeError` if no file appears within the 60s wait.

**`core/logger.py`** — per-run `EXECUTION_ID` (`RUN-YYYYMMDD-HHMMSS-XXXX`), console + rotating file handler (`logs/automation.log`, 10 MB × 5 backups), `info/success/warning/error/separator` helpers. `start_run()`/`end_run()` bracket a full execution.

**`core/timer.py`** — `StepTimer` (`.start()`/`.stop()` → elapsed seconds) used for per-step timing throughout; `Timer` (elapsed property) is defined but not currently used in this project.

**`Metric_Logger` integration** — `main.py` builds a `PerformanceMonitor(log_id=log_id)` (from the shared `Metric_Logger` package, SSH'd into Dev/Test servers) and passes it into every manager as `monitor=`. Each manager calls `monitor.capture(...)` / `monitor.batch_info(...)` / `monitor.record_step_timeline(...)` at stage boundaries, feeding `Metric_Report.xlsx`. `log_id` is normally supplied by VR3 Automation's orchestrator (`runner.py`); when run standalone it's `None` and `PerformanceMonitor` generates its own.

---

## Execution Flow (`main.py`)

```
start_run() → PerformanceMonitor.start()
  → AuthManager.login()
  → for each batch:
       study_exists? → create_study + save_domains (if not)
       upload_manager.upload_batch()
       validation_manager.run_validation()   # convert → validate → consolidate
       report_downloader.login()             # Selenium download + rename
  → end_run()
  finally: monitor.stop()
```

**Important:** there is no per-batch `try/except` around this loop (contrast with VR3 Automation's top-level orchestrator, which does continue past a failed batch when `CONTINUE_ON_BATCH_FAILURE=True`). Inside `Kwalify_Run_Auto`, if `run_validation()` (or anything else in the loop) raises for one batch, the exception propagates out of `main()` and the whole script exits — any remaining batches in that invocation are never attempted. In practice this is usually run one batch at a time via VR3 Automation (`--batch <name>`), so the blast radius is normally just that one batch/pipeline-stage subprocess (which `runner.py` in VR3 Automation catches and reports as a failed stage, then continues to the next batch at the top-level).

---

## Configuration Reference

### `config/config.py` (environment-tunable)

| Setting | Value | Status | Notes |
|---|---|---|---|
| `RUN_MODE` | `"single"` | **Live** | `"single"` or `"all"`; overridden by `--run-mode` CLI arg when launched from VR3 Automation |
| `SINGLE_BATCH` | `"B04"` | **Live** | Overridden by `--batch` CLI arg |
| `HEADLESS` | `True` | **Live** (Selenium `Options`, wired in `report_downloader.py`... currently *not* actually referenced there — see note below) | |
| `KEEP_BROWSER_OPEN` | `False` | **Dead** | Not referenced anywhere in code |
| `LOGIN_REFRESH_INTERVAL` | `60` (min) | **Dead** | Not referenced anywhere in code |
| `MAX_RETRIES` | `3` | **Live** | Used by `api_client.py` as default retry count |
| `RETRY_DELAY` | `5` (sec) | **Live** | Used by `api_client.py` between retries |
| `VALIDATION_DELAY` | `10` (sec) | **Dead** | Not referenced anywhere in code |
| `DOWNLOAD_TIMEOUT` | `300` (sec) | **Dead** | Not referenced anywhere in code (the real download wait loop in `report_downloader.py` is hardcoded to 60 × 1s, not this value) |
| `VALIDATE_INITIAL_TIMEOUT` | `1800` (sec / 30 min) | **Live** | Blocking timeout on the initial `POST /validate/` before falling back to polling |
| `VALIDATE_POLL_INTERVAL` | `60` (sec) | **Live** | Polling cadence in `_poll_for_new_run()` |
| `VALIDATE_POLL_MAX_WAIT` | `2700` (sec / 45 min) | **Live** | Max additional polling time before `_poll_for_new_run()` raises `TimeoutError` |
| `FRONTEND_URL` | `http://103.189.89.49:4300` | **Live** | Selenium target |
| `FRONTEND_USERNAME`/`PASSWORD` | from `.env` | **Live** | Frontend login (separate from backend API `.env` creds used by `auth.py`) |

> **Note on `HEADLESS`:** this flag exists in `config.py` (recently flipped `False → True` in the 34-batch pilot commit) but `report_downloader.py`'s `Options()` construction does not currently import or apply it — the Chrome instance always launches with whatever Selenium/Chrome's own defaults are, headed or not, regardless of this setting. Confirm intended behavior before relying on `HEADLESS` to control the pilot run's browser visibility.

### `config/constants.py` (fixed)
API base URLs (`AUTH_BASE_URL`, `STUDY_BASE_URL`, `VALIDATION_BASE_URL` — all `103.189.89.49`, the same host `Metric_Logger` already SSHes into as `TEST_SERVER`), API endpoint paths, and study-creation defaults (`SPONSOR`, `EXPECTED_SUBJECT_COUNT`, `SDTM_VERSION`/`SDTM_VERSION_ID`, `CREATED_BY`, etc.).

### Credentials
Two independent `.env`-backed credential pairs: `USERNAME`/`PASSWORD` for the backend API (`auth.py`), and `FRONTEND_USERNAME`/`FRONTEND_PASSWORD` for the Selenium frontend login (`report_downloader.py`, printed at `config.py` import time — see Exceptions/side-effects below). Both currently resolve to the same env var names loaded twice.

---

## Exception Handling — current behavior

| Layer | Behavior |
|---|---|
| `APIClient.request()` | Retries `MAX_RETRIES` times (5s apart) on any `requests.RequestException`; non-2xx responses print status+body then raise `HTTPError` (caught by the retry loop like any other `RequestException`); after exhausting retries, re-raises the last exception as-is |
| `ValidationManager.validate()` | Catches only `requests.exceptions.Timeout` specifically (i.e. the *client-side* timeout from `VALIDATE_INITIAL_TIMEOUT`) and falls back to polling. Any other exception from the POST (e.g. an `HTTPError` bubbling up from `APIClient`) is not caught here and propagates. |
| `ValidationManager._poll_for_new_run()` | Raises `TimeoutError` if no new run_id appears within `VALIDATE_POLL_MAX_WAIT` |
| `ValidationManager.consolidate()` | No exception handling — a backend 500 (as in the incident below) propagates straight up as `requests.exceptions.HTTPError` |
| `ReportDownloader.login()` | Raises `RuntimeError` if no downloaded file appears within 60s; calls `self.driver.quit()` first so the browser doesn't leak on this specific failure path (other exception paths in this method do **not** guarantee `driver.quit()` — e.g. an exception thrown by a `WebDriverWait` timeout earlier in `login()` would leave the Chrome process running) |
| `main.py` loop | `run_validation()` is wrapped in `try/except Exception as exc: error(...); raise` — this only adds a log line before re-raising; it does not stop the batch loop from crashing the whole script (see Execution Flow note above) |
| `main.py` overall | No top-level `try/except` around the batch loop; `finally: monitor.stop()` guarantees the `Metric_Logger` SSH connections are closed even on failure, but nothing else is cleaned up (e.g. no browser/session cleanup, no partial-batch bookkeeping) |
| Caller (VR3 Automation) | `runner.py` invokes this as a subprocess with `check=True`; an unhandled exception here → non-zero exit code → caught as `CalledProcessError` → stage marked failed, batch continues (`CONTINUE_ON_BATCH_FAILURE=True`) to `TD_Val_Auto`... wait, actually to whatever the next *pipeline stage* is for that same batch, not the next batch — a Kwalify failure does not skip the remaining stages for other batches, just leaves this stage's output missing for the current batch |

---

## Known Gaps

### Gap 1 — Validation "completion" is detected too early, causing consolidation to fail (500)

**Status: Fixed** (`core/validation_manager.py`, `config/config.py`) — see "Implemented fix" at the end of this section.

**Symptom (real incident, 2026-07-24, `RUN-20260724-121643-8E7C`, batch `B01_DM_dates_p1`):**
```
12:16:43  Execution started
12:17:54  Conversion completed (64.15s); validate() POST begins
12:47:54  validate() POST times out after 1800s (30 min) — falls back to polling /runs/
12:48:54  Polling finds new run_id 'Run2' after 60s → treated as "validation completed" (1860.08s)
12:48:54  Consolidate called immediately → 500 Internal Server Error
          "500 Server Error: Internal Server Error for url: .../validation/consolidate/?study_id=B01_DM_dates_p1&run_id=Run2"
          → unhandled, crashes Kwalify_Run_Auto for this batch
~13:12–13:14  Study actually finishes validating (confirmed below) — ~24 minutes after the failed consolidate attempt
```

**Root cause:** per the backend developer, a study's `run_id` is created **at the start** of validation (right when conversion hands off), not on completion. `_poll_for_new_run()` in `validation_manager.py` treats *any new run_id appearing in `GET /runs/`* as proof validation finished — but the run_id is visible in that list the whole time validation is running, so the very first poll after the run_id exists reports a false "completed."

**Evidence gathered today (read-only SSH check, per your instruction — no code changed):**
The backend developer's tip was verified directly. `Metric_Logger`'s existing `SSHClient` + `TEST_SERVER` config (`103.189.89.49`, same creds already used for performance metrics — no new credentials or servers involved) was reused to inspect the backend's result directory for this exact study/run:

```
/opt/kwalify/app/PoC/PoC_1/Dev/Backend/Validation/data/result/B01_DM_dates_p1/
  Run2_rules.json     6,852 bytes    07:42 UTC (13:12 local)
  Run2_study.json    10,049 bytes    07:42 UTC (13:12 local)
  Run2Result.json    35,216,497 bytes  07:42 UTC (13:12 local)
  Run2_cleaned.ttl   49,974,181 bytes  07:42 UTC (13:12 local)
  Run2_raw.ttl       90,194,279 bytes  07:42 UTC (13:12 local)
  Run2_clean.json    13,798,220 bytes  07:44 UTC (13:14 local)
  Run2_timing.json       2,510 bytes  07:44 UTC (13:14 local)
```
(Server clock is UTC; local = UTC+5:30, confirmed by comparing the server's live `date` output against the local execution timestamp at the moment of the check.)

This confirms: the false "completed" signal fired at **12:48:54 local**, but `Run2_cleaned.ttl` wasn't written until **~13:12 local** — roughly a **24-minute gap**, matching your own observation ("completed validation after 1 hour" from the 12:16:43 start).

Correction to an earlier draft of this section: `Run2_timing.json` (and `Run2_clean.json`, both dated ~2 min after `_cleaned.ttl`) are **consolidation's own output**, not a pre-consolidation marker — they don't exist until *after* `consolidate()` has already succeeded, so they can't be used to gate the call to `consolidate()`. `_cleaned.ttl` — GraphDB's validation output, written *during* validation, before consolidation is even called — is the correct artifact to check.

**Implemented fix — SSH-based artifact check before consolidating**

`core/validation_manager.py`'s polling fallback (`_poll_for_new_run()`, only used when the initial blocking `POST /validate/` times out) no longer treats "run_id appeared in `GET /runs/`" as done. Once a new run_id appears, it now calls a new method, `_wait_for_artifact(study_name, run_id)`, which:

1. Opens an `SSHClient` (from `Metric_Logger.ssh_client`, using `Metric_Logger.config.TEST_SERVER` — same host/creds `Metric_Logger` and `health_gate.py` already use; `paramiko` was already in `requirements.txt`, no new dependency).
2. Polls `stat -c %s '{KWALIFY_RESULT_PATH}/{study_name}/{run_id}_cleaned.ttl' 2>/dev/null || echo MISSING` every `VALIDATION_ARTIFACT_STABILITY_WAIT` seconds (default 15s).
3. Requires two consecutive equal size reads before treating the file as fully written (it can be 50–90+ MB, so existence alone isn't enough — it may still be mid-write).
4. Raises `TimeoutError` if the artifact hasn't appeared and stabilized within `VALIDATION_ARTIFACT_MAX_WAIT` (default 3600s / 1 hour), so a genuinely stuck/failed validation still surfaces an error instead of hanging forever.

Only `consolidate()` is called after this check passes. The fast/normal path (`validate()` returning without timing out) is untouched — that response is already synchronous/blocking from the backend, so it doesn't have this problem.

New config values added to `config/config.py`: `KWALIFY_RESULT_PATH`, `VALIDATION_ARTIFACT_SUFFIX` (`"_cleaned.ttl"`), `VALIDATION_ARTIFACT_STABILITY_WAIT`, `VALIDATION_ARTIFACT_MAX_WAIT`.

Verified (read-only, live): the exact `stat -c %s ... || echo MISSING` command was run against the real Test server for both an existing artifact (`Run2_cleaned.ttl`, returned `49974181` — its real size) and a nonexistent one (returned `MISSING`, no error) before this was considered done.

---

## Roadmap

### Completed

**Core Framework** — Project structure, API Client, Authentication, Configuration management, Logging framework, Timer utility.

**Study Management** — Detect batches, check/create study, configure domains.

**Dataset Upload** — Upload datasets, skip existing files, upload status logging.

**Validation** — Conversion, Validation, Consolidation, Run ID retrieval, artifact-verified completion detection for the polling fallback path (Gap 1, fixed).

**Report Download** — Selenium automation, automatic frontend login, navigate to Study Management, open Validation History, download correct run, rename report, move report to study folder.

**Logging** — Console logging, file logging, rotating logs, unique execution IDs, step timing framework.

**Metrics** — `Metric_Logger` `PerformanceMonitor` integration (capture points, step timeline, batch info) wired through every manager.

---

### In Progress

**Error Handling**
- [x] **Fix validation-completion detection (Gap 1 above)** — SSH artifact-stability check added to the polling fallback path
- [ ] Retry API failures beyond the current flat `MAX_RETRIES`/`RETRY_DELAY` (e.g. backoff, retry on 5xx specifically)
- [ ] Retry downloads (currently a single 60s wait with no retry)
- [ ] Continue remaining batches after failures (currently one batch's unhandled exception ends the whole `main()` invocation — see Execution Flow note)
- [ ] Guarantee `driver.quit()` on every exception path in `report_downloader.py`, not just the "no file appeared" path

**Reporting**
- [ ] Generate execution summary
- [ ] Failed batch summary
- [ ] Success rate summary

**Configuration**
- [ ] Wire up or remove the dead config values (`KEEP_BROWSER_OPEN`, `LOGIN_REFRESH_INTERVAL`, `VALIDATION_DELAY`, `DOWNLOAD_TIMEOUT`) — currently defined but unused
- [ ] Confirm/wire `HEADLESS` into `report_downloader.py`'s Chrome `Options` (currently defined in config but not applied)
- [ ] Configurable download directory
- [ ] Configurable log retention

---

### Future Enhancements

**Scheduling**
- [ ] Windows Task Scheduler support
- [ ] Jenkins pipeline
- [ ] GitHub Actions

---

## Long-Term Goal

```
Input Batch
      │
      ▼
Study Creation
      │
      ▼
Upload
      │
      ▼
Conversion
      │
      ▼
Validation (artifact-verified completion)
      │
      ▼
Consolidation
      │
      ▼
Download Report
      │
      ▼
Rename Report
      │
      ▼
Execution Summary
      │
      ▼
Notification
```

---

## Current Progress

```
90%
```

Remaining work is focused on the validation-completion reliability gap above, plus performance optimization, resilience, and reporting — not core functionality.
