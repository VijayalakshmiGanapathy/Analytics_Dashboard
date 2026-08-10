# Kwalify Run Automation — Steps, Timeouts, Exceptions & Retries

Reference doc generated from a source read of `Kwalify_Run_Auto/` and `VR3 Automation/` (incl. `logs/automation.log`, 2026-07-13 → 2026-07-21). Documentation-only — reflects the code as it actually behaves, including bugs found.

## 1. Overview

`Kwalify_Run_Auto` is a standalone Python tool (entry point `main.py`) that logs into the Kwalify backend/frontend, uploads SDTM datasets for a study batch, runs the validation workflow, and downloads the resulting report via Selenium. It also runs as **stage 5 of 6** inside the larger VR3 Automation pipeline:

```
TrialGen_Auto → Error_Injection_Auto → P21_Run_Auto → TD_Val_Auto → Kwalify_Run_Auto → K_P21_Comparison
```

VR3 launches it as a subprocess: `VR3 Automation/core/runner.py` → `subprocess.run(["py","main.py","--run-mode","single","--batch",batch,"--log-id",log_id], cwd=KWALIFY_FOLDER, check=True)`.

## 2. Step-by-step flow

### VR3 wrapper (production entry path)
| # | Stage | File:Function |
|---|---|---|
| W1 | Read batch list from `VR3_Batches.xlsx` | `core/batch_manager.py: BatchManager.get_batches()` |
| W2 | Build ordered pipeline for the configured `APPROACH` | `core/pipeline.py: Pipeline.get_pipeline()` |
| W3 | For each batch/program, build CLI command and launch subprocess | `core/runner.py: Runner.run_pipeline()/run()/build_command()` |
| W4 | Log start/success/failure per stage | `core/logger.py` |

### Kwalify_Run_Auto (invoked by W3, or run standalone)
| # | Stage | File:Function |
|---|---|---|
| 1 | Start run, generate execution ID | `core/logger.py: start_run()` |
| 2 | Start overall timer + performance monitor | `main.py` → `StepTimer`, `Metric_Logger.PerformanceMonitor` |
| 3 | Instantiate API client (`requests.Session()`) | `core/api_client.py: APIClient.__init__` |
| 4 | Backend login | `core/auth.py: AuthManager.login()` → POST `AUTH_BASE_URL/auth/login` |
| 5 | Instantiate `StudyManager`, `UploadManager`, `ValidationManager` | `main.py` |
| 6 | Discover batch(es) to process | `core/study_manager.py: get_batches()` (single vs. all mode) |
| 7 | Check if study already exists | `study_manager.py: study_exists()` → GET `STUDY_BASE_URL/study/studies` |
| 8 | Create study if missing | `study_manager.py: create_study()` → POST `STUDY_BASE_URL/study/studies` |
| 9 | Detect SDTM domains from `batch/imputed/*.csv` | `study_manager.py: get_batch_domains()` |
| 10 | Save/configure domains | `study_manager.py: save_domains()` → POST `.../study/studies/{study}/domains` |
| 11 | Upload SDTM CSVs | `core/upload_manager.py: upload_batch()/upload_file()` (skips file if server reports `status == "exists"`) |
| 12a | Convert | `core/validation_manager.py: convert()` → POST `VALIDATION_BASE_URL/validation/convert/` |
| 12b | Validate | `validation_manager.py: validate()` → POST `VALIDATION_BASE_URL/validation/validate/` (returns `run_id`) |
| 12c | Consolidate | `validation_manager.py: consolidate()` → POST `VALIDATION_BASE_URL/validation/consolidate/` |
| 13 | Selenium login + navigate to report | `core/report_downloader.py: ReportDownloader.login()` |
| 14 | Poll `downloads/` folder for `.xlsx` | `report_downloader.py` (60 × 1s loop) |
| 15 | Rename/move report to `Data/Batches/{batch}/Kwalify Report/K_{batch[:3]}_{run_id}.xlsx` | `report_downloader.py` |
| 16 | Close browser | `report_downloader.py: driver.quit()` |
| 17 | Next batch / finish loop | `main.py` |
| 18 | Stop timer/monitor, end run | `core/logger.py: end_run()` |

## 3. Timeouts

| Value | Applies to | Source | Status |
|---|---|---|---|
| **100000 sec (~27.8h)** | Every HTTP request via `APIClient.request()` (login, study CRUD, upload, convert/validate/consolidate) | `core/api_client.py:49` hardcoded literal, not a named constant | **Bug** — effectively no real timeout |
| **None** | VR3's `subprocess.run(command, cwd=folder, check=True)` for every pipeline stage incl. Kwalify | `VR3 Automation/core/runner.py:156-164` | **Bug** — no `timeout=` kwarg; VR3 blocks indefinitely if Kwalify hangs |
| 20 sec | Selenium `WebDriverWait` default (login, dashboard nav, download button) | `core/report_downloader.py:51` | Active |
| 60 × 1 sec (~60 sec max) | Poll loop waiting for downloaded `.xlsx` to appear | `core/report_downloader.py:174-194` | Active |
| 5 sec | Delay between HTTP retry attempts | `config/config.py:54` (`RETRY_DELAY`), used in `api_client.py:66` | Active |
| 3 sec / 1 sec / 1 sec | Fixed `time.sleep()` waits around page load / row scroll-into-view / button scroll-into-view | `report_downloader.py:60,112,159` | Active |
| `DOWNLOAD_TIMEOUT = 300` sec | Declared for report download | `config/config.py:62` | **Unused** — actual wait is the 60×1s loop above |
| `VALIDATION_DELAY = 10` sec | Declared as wait between Convert and Validate | `config/config.py:60` | **Unused/dead** — corresponding `time.sleep(10)` is commented out at `validation_manager.py:101-104` |
| `LOGIN_REFRESH_INTERVAL = 60` min | Declared for token refresh cadence | `config/config.py:46` | **Unused** — no token-refresh logic exists anywhere |

**Net effect:** there is no working timeout guard on the critical `/validation/validate/` call. This combination is the confirmed cause of real multi-hour hangs (see §6).

## 4. Exceptions

No custom exception classes exist anywhere in either codebase — all handling uses Python built-ins.

| Location | Trigger | Behavior |
|---|---|---|
| `core/api_client.py: APIClient.request()` | Any `requests.RequestException` (connection error, timeout, or `raise_for_status()` on non-OK response) | Retried up to `MAX_RETRIES`; after exhaustion, `raise last_exception` — propagates uncaught, crashes the process |
| `core/study_manager.py: get_batches()` | Batch folder / single-batch subfolder missing on disk | Raises `FileNotFoundError` — uncaught, crashes the run |
| `core/report_downloader.py:133-136` | Deleting a stale `Validation_Report_*.xlsx` fails (e.g. file locked) | `except Exception: pass` — silently swallowed, not logged |
| `core/report_downloader.py:196-202` | 60×1s poll never finds the downloaded file | `driver.quit()` then `raise RuntimeError("Validation report download failed.")` — uncaught, crashes the run |
| `core/logger.py: error()` | — | Defined but **never called** anywhere in the codebase |
| HTTP error diagnostics | `response.raise_for_status()` failure path | Status code/body sent to `print()` (stdout) — **not** written to `automation.log` |

**VR3 side:** `core/runner.py: Runner.run()` wraps the subprocess call in `try/except subprocess.CalledProcessError` and does **not** re-raise — it logs `"{program} Failed / Exit Code : {n}"` and returns `{"success": False}`. `Runner.run_pipeline()` does not stop on a failed stage (`if not result["success"]: pass` is a no-op), so downstream stages (e.g. `K_P21_Comparison`) still run after a Kwalify failure. Net result: VR3's log never contains the underlying Python traceback for a Kwalify failure — only the exit code.

## 5. Retry / rerun logic

- **Only one retry mechanism exists**, inside `core/api_client.py: APIClient.request()`:
  - Attempts: `MAX_RETRIES = 3` (`config/config.py:52`) → 1 initial + 2 retries.
  - Backoff: flat `RETRY_DELAY = 5` sec between attempts, no exponential/jitter.
  - Trigger: any `requests.RequestException`.
  - Permanent failure: after 3 failed attempts, re-raises the last exception — nothing catches it further up, so the process crashes.
  - **Caveat:** because `timeout=100000` (§3) is so large, a hanging request never actually raises `requests.Timeout` in any practical timeframe — so in the real hang incidents (§6), the retry loop never even triggers; the process just sits on attempt 1 of 3.
- The report-download 60×1s loop is a **wait/poll loop**, not a retry — it doesn't retry the click, only checks for the resulting file, then raises once on exhaustion.
- **VR3 does not retry a failed stage or batch.** `CONTINUE_ON_BATCH_FAILURE = True` (VR3 `config.py:198`) only lets the pipeline continue to the *next batch* — it never re-invokes the failed step. No cron/scheduled reruns exist anywhere.

## 6. Real-world evidence from logs (2026-07-13 → 2026-07-21)

Cross-referencing `VR3 Automation/logs/automation.log` and `Kwalify_Run_Auto/logs/automation.log`, ~27 Kwalify invocations observed:

| Outcome | Count | Duration |
|---|---|---|
| Success | 19 | ~110–250 sec |
| Fast failure (early auth/connectivity error) | several | seconds to ~65 sec |
| Slow failure (error surfaces late) | several | ~9–35 min |
| **Full hang** (never returned to VR3; manually restarted) | **2** | one ~10 min, one **~13 hours** |

Both confirmed hangs stopped at the identical point: log shows `"Converting study..."` complete, then `"Running validation..."`, then nothing — stuck inside the `/validation/validate/` POST call (`validation_manager.py:121` → `api_client.py:46-59`). This is the direct real-world consequence of the `timeout=100000` + no-subprocess-timeout combination in §3.

Retries leave no trace in the logs (no logging inside the retry loop), so it's not possible to tell from the logs whether the fast/slow failures involved 1 or 3 attempts.

Unrelated but adjacent: `K_P21_Comparison Failed / Exit Code: 2` occurred repeatedly on 2026-07-16 immediately after *successful* Kwalify runs — a separate comparison-stage issue, not a Kwalify problem.

## 7. Configuration reference (keys only, no secrets)

**Kwalify_Run_Auto** — `config/config.py`: `RUN_MODE`, `SINGLE_BATCH`, `HEADLESS`, `KEEP_BROWSER_OPEN`, `LOGIN_REFRESH_INTERVAL`, `MAX_RETRIES`, `RETRY_DELAY`, `VALIDATION_DELAY`, `DOWNLOAD_TIMEOUT`, `FRONTEND_URL`, `AUTH_BASE_URL`, `STUDY_BASE_URL`, `VALIDATION_BASE_URL`, `FRONTEND_USERNAME`/`FRONTEND_PASSWORD` (from `.env`). `config/constants.py`: `SPONSOR`, `EXPECTED_SUBJECT_COUNT`, `SDTM_VERSION`, `SDTM_VERSION_ID`, `STUDY_DESCRIPTION_SUFFIX`, `CREATED_BY`, plus endpoint path constants. `.env`: `USERNAME`, `PASSWORD`.

**VR3 Automation** — `config.py`: `APPROACH`, `STYLE`, `RUN_MODE`, `SINGLE_BATCH`, `ENABLE_TD_VALIDATION`, `CONTINUE_ON_BATCH_FAILURE`, `PYTHON_COMMAND`, `PROGRAMS`, `PIPELINE`, `LOG_FOLDER`, `LOG_MAX_SIZE_MB`, `WORKING_RULE_BATCHES`, `BATCHES_FOLDER`.

## 8. Known gaps / recommendations

- Fix `api_client.py:49` — `timeout=100000` is almost certainly a units bug; should be a small, sane per-request timeout (e.g. 100 sec).
- Add a `timeout=` to VR3's `subprocess.run()` in `core/runner.py` so a hung Kwalify call can't block the whole pipeline for hours.
- Either wire up `DOWNLOAD_TIMEOUT`/`VALIDATION_DELAY`/`LOGIN_REFRESH_INTERVAL` or remove them — they currently suggest behavior that doesn't exist.
- Call `core/logger.py: error()` on the exception paths in `main.py`, `api_client.py`, and `report_downloader.py` so root cause survives in `automation.log` instead of only showing up as a bare non-zero exit code in VR3's log.
- Add logging inside the retry loop (`api_client.py`) so retry attempts are visible instead of invisible.
