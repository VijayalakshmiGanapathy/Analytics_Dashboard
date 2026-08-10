

Project structure:

core/

-   batch_manager.py

-   browser.py

-   downloader.py

-   injector.py

-   logger.py

-   timer.py

locators/

-   injection_locators.py

config.py

main.py

The automation uploads SDTM datasets into the Error Injection Harness,
executes rule injection, downloads Dirty CSV, Manifest JSON, Export
Summary and Export Audit Report.

Generate:

1.  Unit testing strategy

2.  Module-wise testing plan

3.  Functions to test

4.  Positive test cases

5.  Negative test cases

6.  Edge cases

7.  Mocking requirements

8.  pytest fixtures

9.  Expected assertions

10. Estimated number of test cases

11. Coverage recommendations



Copilot CLI: Below is a complete, runnable pytest unit testing plan for
your SDTM Error Injection Harness Automation project. It does NOT
include test code --- only the strategy, test targets, cases, fixtures,
mocks and assertions you requested so engineers can write tests
confidently.

Summary of project structure (for reference)

-   core/

-   batch_manager.py

-   browser.py

-   downloader.py

-   injector.py

-   logger.py

-   timer.py

-   locators/

-   injection_locators.py

-   config.py

-   main.py

Goal of the automation (restated)

-   Upload SDTM datasets to the Error Injection Harness

-   Trigger rule injection

-   Download artifacts: Dirty CSV, Manifest JSON, Export Summary, Export
    Audit Report

-   Track and orchestrate batches, logs and timing

1)  Unit testing strategy

-   Scope: Unit tests for pure-Python logic, orchestration, parsing, and
    decision-making in core modules, plus locator constants and config
    parsing. Avoid driving a real browser, network, or filesystem in
    unit tests --- those are integration tests.

-   Approach:

-   Isolate units with heavy mocking/stubbing for external dependencies
    (browser, network, filesystem, OS).

-   Use parameterized tests for permutations (valid/invalid inputs,
    concurrency levels).

-   Test happy-path and failure/retry paths, timeouts, partial
    downloads, malformed artifacts and logging behavior.

-   Use fixtures for common test assets (sample CSV/JSON files, temp
    directories, config variants).

-   Keep tests fast and deterministic: use fake timers, deterministic
    UUIDs if used, and fixed sample files.

-   Test types:

-   Unit tests: functional and edge cases for each function/method.

-   Contract tests: verify that public methods call expected
    collaborator APIs in correct order (calls & args).

-   Smoke integration tests (recommended separately): headless browser +
    local file server to validate end-to-end flows.

2)  Module-wise testing plan (high-level)

-   core/batch_manager.py

-   Test batch lifecycle: create, start, pause, resume, stop, mark
    complete/fail, retry handling, state persistence (if any).

-   Concurrency/locking primitives, queue handling and scheduling
    decisions.

-   core/browser.py

-   Test browser wrapper logic that constructs navigation, waits, finds
    elements and performs clicks/submit.

-   Error handling for element not found, timeout, navigation failure,
    retries.

-   Interactions with locators and how exceptions propagate up.

-   core/downloader.py

-   Test download orchestration: start download, wait for file
    completion, rename/move, verify checksum/manifest.

-   Handle partial/incomplete downloads, retries, download timeouts, and
    filesystem errors.

-   core/injector.py

-   Test upload orchestration, rule injection triggering, mapping
    between dataset file(s) and UI actions/API calls, and response
    parsing to determine success/failure.

-   Validate handling of injector responses (e.g., UI success banner vs
    error dialog).

-   core/logger.py

-   Test log formatting, levels, optional file sinks, rotating behavior
    (if implemented), and that critical events are logged.

-   core/timer.py

-   Test duration measurement, elapsed, start/stop/restart, and optional
    timeout wrapper.

-   locators/injection_locators.py

-   Test constants and ensure they follow expected structure (strings,
    dicts). For any composed locator functions, test correct output.

-   config.py

-   Test config parsing with valid/invalid data, environment overrides,
    default values and validation logic.

-   main.py

-   Test CLI entrypoint behavior: parse args, build config, call
    orchestration with right parameters. Stub orchestrator to ensure
    main delegates correctly.

-   Cross-module behaviors to test:

-   Interaction patterns: uploader -\> injector -\> downloader -\>
    report parsing.

-   Error propagation and retry/backoff policies across modules.

3)  Functions (or behaviors) to test

Note: function names are inferred from modules; if actual names differ,
map tests accordingly.

core/batch_manager.py

-   create_batch(batch_payload)

-   start_batch(batch_id)

-   stop_batch(batch_id)

-   pause_batch(batch_id)

-   resume_batch(batch_id)

-   mark_batch_complete(batch_id, result)

-   mark_batch_failed(batch_id, error)

-   get_batch_status(batch_id)

-   list_batches(filter_params)

-   \_retry_or_fail(batch_id, attempt_count) (private but important)

core/browser.py

-   Browser.open(url)

-   Browser.navigate_to(path_or_locator)

-   Browser.find(locator, timeout)

-   Browser.click(locator)

-   Browser.fill(locator, value)

-   Browser.upload_file(locator, file_path)

-   Browser.wait_for(condition, timeout)

-   Browser.take_screenshot(path)

-   Browser.close()

-   Browser.with_retry(callable, retries, backoff)

core/downloader.py

-   Downloader.start_download(download_url_or_ui_locator)

-   Downloader.wait_for_download(file_pattern, timeout)

-   Downloader.verify_download(file_path, expected_checksum=None)

-   Downloader.move_to_target(file_path, target_dir)

-   Downloader.clean_temp_downloads()

-   Downloader.\_is_download_complete(file_path) (helper)

core/injector.py

-   Injector.prepare_upload(dataset_path)

-   Injector.upload_dataset(dataset_path)

-   Injector.trigger_injection(rule_set)

-   Injector.wait_for_injection_completion(batch_id, timeout)

-   Injector.fetch_result_artifacts(batch_id)

-   Injector.parse_manifest(manifest_path)

-   Injector.parse_export_summary(summary_path)

-   Injector.parse_audit_report(audit_path)

core/logger.py

-   get_logger(name, level, to_file=None)

-   Logger.log(level, message, \*\*meta)

-   Logger.rotate_if_needed()

-   Logger.flush()

core/timer.py

-   Timer.start()

-   Timer.stop()

-   Timer.elapsed()

-   Timer.context(seconds) (if present)

-   Timer.timeout_decorator / Timer.wrap_with_timeout(callable, timeout)

locators/injection_locators.py

-   constants like UPLOAD_BUTTON, FILE_INPUT_LOCATOR,
    START_INJECTION_BUTTON, DOWNLOAD_LINKS mapping

-   any helper functions that resolve dynamic locators

config.py

-   load_config(file_path=None, env_override=True)

-   validate_config(cfg)

-   get_config_value(key, default=None)

main.py

-   parse_args(argv)

-   run_from_args(args)

4)  Positive test cases (happy-path examples)

Per function, list core positive tests to implement.

batch_manager

-   create_batch stores batch record and returns batch_id. Assert
    returned id and initial status == "created".

-   start_batch transitions status to "running" and records start_time.

-   mark_batch_complete sets status to "completed" and stores result
    artifacts paths.

-   list_batches returns created batches when filtering by status.

browser

-   open(url) calls underlying driver.get() and returns success.

-   find(locator) returns a mock element when present; click/fill
    succeed and return expected side effects.

-   upload_file(locator, file_path) calls the
    element.send_keys(file_path) (or equivalent) and returns success.

downloader

-   start_download triggers appropriate click and starts a simulated
    file creation in download dir; wait_for_download returns when file
    exists.

-   verify_download validates checksum when provided; returns True on
    match.

-   move_to_target moves file from tmp to final directory and returns
    new path.

injector

-   prepare_upload ensures file exists and is accessible.

-   upload_dataset returns an upload token or success response mock.

-   trigger_injection returns a job/batch id;
    wait_for_injection_completion returns success when job status
    changes to done.

-   fetch_result_artifacts returns paths to dirty CSV, manifest.json,
    export_summary.json, audit_report.pdf (or structured data).

-   parse_manifest correctly parses valid manifest JSON into expected
    dict structure.

-   parse_export_summary extracts expected metrics (e.g., record_count,
    injected_issues_count) from a valid summary.

logger

-   get_logger returns object that writes to in-memory handler in tests;
    log emits formatted messages containing expected metadata.

timer

-   Timer.start followed by Timer.stop yields elapsed approximately
    equal to simulated time delta using a time-freeze; elapsed returns
    expected float.

config

-   load_config reads valid YAML/JSON and populates defaults.

-   validate_config passes for minimal acceptable config.

main

-   parse_args returns parsed options for valid CLI args

-   run_from_args delegates to orchestrator with parsed config (mock
    orchestrator), returns expected exit code.

5)  Negative test cases (failure scenarios)

Test error handling, exceptions and failure paths.

batch_manager

-   start_batch on non-existent batch_id raises KeyError or custom
    NotFound error.

-   create_batch with invalid payload raises ValueError.

-   mark_batch_failed stores error details and sets status to "failed".

-   \_retry_or_fail with max retries reached marks batch failed.

browser

-   find(locator) times out -\> raises TimeoutError; Browser.with_retry
    retries N times then raises.

-   click on stale element raises an exception caught and wrapped in a
    browser-specific error.

-   upload_file with missing file_path raises FileNotFoundError.

downloader

-   wait_for_download times out -\> raises DownloadTimeoutError.

-   verify_download checksum mismatch -\> raises or returns False
    depending on implementation.

-   move_to_target with filesystem permission error -\> raises
    PermissionError, leaves temp file intact (or triggers cleanup).

injector

-   upload_dataset returns HTTP 5xx or UI error -\> function raises
    UploadError and triggers retry/backoff logic.

-   trigger_injection returns malformed response (no batch id) -\>
    raises ParseError.

-   wait_for_injection_completion times out -\> raises TimeoutError and
    leaves batch status indecisive.

-   parse_manifest given invalid JSON -\> raises JSONDecodeError or
    custom ParsingError.

logger

-   Log to file with invalid path raises OSError.

timer

-   Timer.stop called before start -\> raises RuntimeError or returns 0
    depending on design.

config

-   load_config with missing required keys -\> raises ConfigurationError
    with readable message.

-   invalid env override types -\> validate_config raises.

main

-   run_from_args when config invalid -\> return non-zero exit or raise
    SystemExit; ensure cli handles it.

6)  Edge cases

-   Very large dataset file (multi-GB): test logic that only checks for
    file existence, not content read; ensure no read-into-memory.

-   Zero-byte dataset file: verify upload handles or rejects with
    meaningful error.

-   Corrupted CSV (broken rows) in Dirty CSV: parser should raise or
    mark failure.

-   Partial download file (temp extension like .crdownload): downloader
    must wait until complete (size stable), not treat partial as
    success.

-   Manifest missing expected keys (e.g., missing checksum): parse
    should fill defaults or error as designed.

-   Simultaneous batches started concurrently: ensure unique batch IDs
    and no cross-batch state bleed (test using multiple batch objects).

-   Intermittent browser failures (flaky finds) where retries succeed on
    second/third attempt.

-   Race conditions: download detected then moved while still writing
    --- ensure safe atomic move pattern or retry on locked file error.

-   Config with unexpected types (strings vs ints): validate type
    coercion and errors.

-   Timeouts: very short timeouts leading to immediate failures.

-   Duplicate uploads: re-uploading same dataset returns idempotent
    behavior or error.

-   Non-UTF8 encoded files: parsing functions handle or fail gracefully
    with explanatory error.

7)  Mocking requirements

-   Browser driver: mock Selenium or internal browser client
    (WebDriver.get, find_element, click, send_keys, execute_script,
    wait). Provide a test double that can simulate element not found,
    stale elements, timeouts, and success.

-   Network/HTTP: if uploads or API calls are made via requests, mock
    requests.post/get with responses (200, 500, 429, timeouts). Use
    responses or requests-mock in unit tests.

-   Filesystem: use tmp_path fixture and monkeypatch for os.path, open,
    shutil.move behavior. For file locks or partial downloads, simulate
    file creation and size growth.

-   Time: freeze time or monkeypatch time.time/sleep to make Timer
    deterministic (freezegun or monkeypatch).

-   Threading/async: if concurrency primitives used, mock
    threading/runnable tasks or run in single-threaded synchronous test
    harness. For asyncio, use pytest-asyncio with event loop mocking.

-   Subprocess/External commands: mock subprocess.run if any external
    process invoked.

-   Logging handlers: inject an in-memory handler or caplog (pytest) to
    assert logs.

-   Randomness/UUIDs: patch uuid.uuid4 or random seeds to deterministic
    values.

-   Config/env: monkeypatch os.environ to simulate env overrides.

-   Downloads: instead of real downloads, simulate creation of files in
    download directory with expected names and content.

-   Database/persistence: if batch_manager persists to disk/db, mock
    persistence layer (or use an ephemeral in-memory stub).

-   Exceptions: create mocks that raise exceptions at precise steps to
    test retry/backoff paths.

-   File permission errors: monkeypatch os.rename/shutil.move to raise
    PermissionError.

8)  pytest fixtures

-   sample_files (module/session)

-   dirty_csv_content: path to a small valid Dirty CSV file (tmp_path /
    "dirty.csv")

-   manifest_json: minimal valid manifest.json content (tmp_path /
    "manifest.json")

-   export_summary_json: small valid export summary JSON

-   audit_report_pdf: placeholder binary file to represent audit
    (tmp_path / "audit.pdf")

-   tmp_download_dir (function)

-   Creates and yields a temporary directory for downloads; cleans
    afterwards

-   mock_browser (function)

-   Yields a mocked browser client implementing needed methods;
    configurable to simulate success/fail paths.

-   mock_requests (function)

-   Use requests-mock or monkeypatch to stub HTTP requests.

-   config_minimal & config_invalid (session)

-   Provide minimal valid config dict and variants with missing/invalid
    keys.

-   batch_manager_instance (function)

-   Returns a fresh BatchManager instance using in-memory persistence;
    can be injected with mock storage.

-   caplog / log_capture (pytest builtin)

-   Capture logs for assertions on message content and levels.

-   frozen_time (function)

-   Freeze time/time.time using monkeypatch or freezegun for timer
    tests.

-   monkeypatch_filesystem (function)

-   Helper fixture to monkeypatch os.path.exists, open, or create test
    files.

-   deterministic_uuid (function)

-   Patch uuid generator to return fixed ID for assertions.

-   large_file_simulator (function)

-   Create a large file stub or use a sparse file where available to
    test large-file handling without consuming disk.

-   permission_denied_fs (function)

-   Fixture that forces filesystem operations to raise PermissionError
    when invoked.

Suggested fixture scope: prefer function for isolation; session for
static sample assets.

9)  Expected assertions (what to check in tests)

-   Return values: functions return expected values (ids, paths, dicts).

-   State transitions: batch status values change as expected (created
    -\> running -\> completed/failed).

-   Calls & call args: verify mocked collaborators (browser, HTTP
    client, storage) were called with expected arguments and order (use
    mock.assert_called_with and mock.call_args_list).

-   Files: downloaded files exist at expected target paths and contain
    expected content or metadata (e.g., manifest keys).

-   Exceptions: functions raise the expected exception class and message
    on invalid inputs or error conditions.

-   Retry behavior: verify number of attempts (e.g., mock was called N
    times then success or N times then fail).

-   Logs: assert specific log messages are emitted at correct level and
    contain metadata (batch_id, error messages).

-   Time: elapsed returns expected approximate durations when using
    frozen time.

-   Cleanup: temporary files cleaned up after download failures or
    cancellation.

-   No side-effects leak: ensure state from one test doesn't affect
    another (clean temp dirs, reset mocks).

-   Data parsed: manifest and summary parsers return expected dict keys
    and values (e.g., record_count == expected).

-   Atomic move semantics: when move_to_target is called, ensure there's
    no partial file at target after success.

-   Resource closure: browser.close or driver.quit called in finally
    blocks on success/failure.

10) Estimated number of test cases

Provide a practical estimate, broken down by module and test type. Exact
counts depend on functions' complexity; below is a recommended plan that
balances coverage and maintainability.

-   core/batch_manager.py: 18--24 tests

-   Positive: 6

-   Negative: 6

-   Edge cases & concurrency: 6--12

-   core/browser.py: 20--30 tests

-   Positive: 8

-   Negative/timeouts/stale: 8--12

-   Retry/backoff: 4--6

-   core/downloader.py: 18--26 tests

-   Positive: 6

-   Negative (timeouts, partial download): 8--10

-   Edge cases (move/permission/large files): 4--10

-   core/injector.py: 20--30 tests

-   Positive: 8--10

-   Negative: 8--10

-   Parsing artifacts: 4--10

-   core/logger.py: 4--8 tests

-   Formatting, file error, level filtering

-   core/timer.py: 4--8 tests

-   Start/stop/elapsed, timeout wrapper, stop-before-start

-   locators/injection_locators.py: 2--6 tests

-   Constants presence, structure and any helper functions

-   config.py: 6--10 tests

-   valid config, missing keys, type coercion, env overrides

-   main.py: 4--8 tests

-   CLI parse, delegation, failure exit codes

TOTAL estimated unit tests: roughly 96--150 tests. Aim for \~120 tests
as a reasonable target.

11) Coverage recommendations

-   Target lines / branch coverage: 80--95%

-   Minimum goal: 80% line coverage for unit-tested modules. For core
    logic modules (batch_manager, injector, downloader, browser), aim
    for 90%+.

-   Prioritize coverage for:

-   All error/exception branches (timeouts, network failures, missing
    files).

-   Parsing and data transformations (manifest, summary, audit parsing).

-   Retry and backoff logic and state transitions in batch_manager and
    injector.

-   Any conditional flows based on config or environment.

-   Do not spend unit-test effort on:

-   Third-party library internals (Selenium, requests). Instead verify
    integration contracts with mocks.

-   Trivial one-line getters/setters unless they contain logic.

-   Supplement with a small number (2--5) of integration/acceptance
    tests:

-   One headless browser end-to-end happy-path (real or containerized
    test environment) that performs upload -\> injection -\> download
    using a test harness server that returns canned responses.

-   One end-to-end failure scenario (e.g., upload failure) to validate
    real-world error flow.

-   Use coverage.py with pytest-cov to collect metrics. Gate commit or
    CI on minimum coverage (e.g., 80%) for core modules.

Additional guidance / best practices

-   Parametrize tests where possible (pytest.mark.parametrize) to reduce
    duplicated test code (e.g., test downloader with several file name
    patterns, timeouts).

-   Use type hints and small helper factories in tests to construct
    sample artifact payloads.

-   Keep unit tests small and focused --- one assertion of behavior per
    test (but it's okay to assert several related things, like function
    return and a log entry).

-   Use freeze-time and monkeypatch liberally to make tests
    deterministic.

-   Organize test files mirroring the package layout:

-   tests/test_batch_manager.py

-   tests/test_browser.py

-   tests/test_downloader.py

-   tests/test_injector.py

-   tests/test_timer.py

-   tests/test_logger.py

-   tests/test_injection_locators.py

-   tests/test_config.py

-   tests/test_main.py

-   Add meaningful test names and docstrings describing the behavior
    being validated (important for future maintainers).

-   Add CI integration (GitHub Actions or equivalent) that runs pytest
    with pytest-cov and fails builds when coverage drops below
    threshold. (This is not a unit test but strongly recommended.)

Deliverables checklist for test implementers

-   Create fixtures described above (tmp_download_dir, mock_browser,
    sample_files, frozen_time, config variants).

-   Mock external dependencies: browser, HTTP, filesystem operations,
    uuid/time.

-   Implement unit tests per function and case lists above with
    assertions on return values, side-effects, calls and logs.

-   Run pytest with -k and -q while developing tests and run full suite
    in CI with coverage reporting.

-   Add a small integration smoke test suite to validate e2e flow
    occasionally (not necessarily in every PR).

If desired next step

-   I can generate a prioritized list of concrete test functions with
    names and short bodies (skeletons) or produce the pytest fixture
    file and test templates to accelerate implementation. Ask which
    module to start with (recommended start: core/injector.py and
    core/downloader.py because they encode the most logic), and whether
    any actual implementation snippets exist so tests can be tightly
    coupled to function signatures.

Note: I am an AI assistant using Copilot CLI runtime in VS Code.

User: make this plan as a document

Copilot CLI: Updated todo list

Title: SDTM Error Injection Harness Automation --- Pytest Unit Testing
Plan

Date: 2026-07-17T13:20:35.716+05:30

Purpose

-   Provide a complete, actionable pytest unit testing plan for the SDTM
    Error Injection Harness Automation project.

-   The plan covers strategy, module-by-module test targets, cases
    (positive/negative/edge), mocking needs, fixtures, assertions,
    estimates and coverage guidance.

-   This is a document (no test code included). Use it to implement
    tests and CI policies.

Project structure (reference)

-   core/

-   batch_manager.py

-   browser.py

-   downloader.py

-   injector.py

-   logger.py

-   timer.py

-   locators/

-   injection_locators.py

-   config.py

-   main.py

Summary of automation goal

-   Upload SDTM datasets to Error Injection Harness

-   Trigger rule injection

-   Download artifacts: Dirty CSV, Manifest JSON, Export Summary, Export
    Audit Report

-   Orchestrate batches, logs and timing; handle retries/timeouts and
    artifact parsing

Table of Contents

1.  Unit testing strategy

2.  Module-wise testing plan

3.  Functions/behaviors to test

4.  Positive (happy-path) test cases

5.  Negative (failure) test cases

6.  Edge cases

7.  Mocking requirements

8.  pytest fixtures

9.  Expected assertions

10. Estimated number of test cases

11. Coverage recommendations

Deliverables checklist and next steps

1.  Unit testing strategy

-   Scope

-   Unit tests for pure Python logic, orchestration, parsing, decision
    making.

-   External components (browser, network, filesystem) are
    mocked/stubbed in unit tests; real browser/network tests are
    integration-level and run separately.

-   Goals

-   Fast, deterministic tests.

-   Cover happy path, failures, retries/backoff, parsing and state
    transitions.

-   Approach

-   Isolate units with mocks for WebDriver/HTTP/filesystem/time/UUIDs.

-   Parametrize tests for permutations (timeouts, file names, invalid
    inputs).

-   Use fixtures for sample artifact files and common test setup.

-   Verify calls to collaborators (call order and arguments) with mocks.

-   Test types

-   Unit tests: focused, isolated function and method tests.

-   Contract tests: ensure modules call collaborators with correct
    inputs.

-   Integration smoke tests (separately): end-to-end headless flow
    against a canned test harness---not part of unit suite.

2.  Module-wise testing plan

-   core/batch_manager.py

-   Test lifecycle: create -\> start -\> pause/resume -\> complete/fail
    -\> retry behavior.

-   Concurrency and queueing behavior; ensure no cross-batch state
    leakage.

-   Persistence stubs (in-memory persistence or mocked storage).

-   core/browser.py

-   Wrapper around browser driver (navigation, find/click/fill/upload,
    waits, retries).

-   Test normal element interactions, timeouts, stale element, retry
    wrapper.

-   core/downloader.py

-   Download orchestration: trigger download, detect completion, verify
    checksum, move/rename, cleanup.

-   Test partial downloads (.crdownload), permission errors, timeouts
    and retry.

-   core/injector.py

-   Upload orchestration, trigger injection, wait for completion, fetch
    and parse artifacts (manifest, export summary, audit).

-   Test parsing logic, response handling, retry on failures.

-   core/logger.py

-   Formatting, levels, sinks (in-memory/file), rotation or flush
    behavior (if implemented).

-   core/timer.py

-   Start/stop/elapsed; timeout wrapper semantics (if present).

-   locators/injection_locators.py

-   Presence and structure of constants; helper function outputs (if
    any).

-   config.py

-   load/validate config, defaults, environment overrides.

-   main.py

-   CLI argument parsing and delegation to orchestrator (mock
    orchestrator calls).

3.  Functions/behaviors to test

(Adapt names to your actual code; these are typical functions/behaviors
to cover.)

core/batch_manager.py

-   create_batch(batch_payload)

-   start_batch(batch_id)

-   stop_batch(batch_id)

-   pause_batch(batch_id)

-   resume_batch(batch_id)

-   mark_batch_complete(batch_id, result)

-   mark_batch_failed(batch_id, error)

-   get_batch_status(batch_id)

-   list_batches(filter_params)

-   \_retry_or_fail(batch_id, attempt_count) \[private behavior\]

core/browser.py

-   Browser.open(url)

-   Browser.navigate_to(path_or_locator)

-   Browser.find(locator, timeout)

-   Browser.click(locator)

-   Browser.fill(locator, value)

-   Browser.upload_file(locator, file_path)

-   Browser.wait_for(condition, timeout)

-   Browser.take_screenshot(path)

-   Browser.close()

-   Browser.with_retry(callable, retries, backoff)

core/downloader.py

-   Downloader.start_download(download_url_or_ui_locator)

-   Downloader.wait_for_download(file_pattern, timeout)

-   Downloader.verify_download(file_path, expected_checksum=None)

-   Downloader.move_to_target(file_path, target_dir)

-   Downloader.clean_temp_downloads()

-   Downloader.\_is_download_complete(file_path) (helper)

core/injector.py

-   Injector.prepare_upload(dataset_path)

-   Injector.upload_dataset(dataset_path)

-   Injector.trigger_injection(rule_set)

-   Injector.wait_for_injection_completion(batch_id, timeout)

-   Injector.fetch_result_artifacts(batch_id)

-   Injector.parse_manifest(manifest_path)

-   Injector.parse_export_summary(summary_path)

-   Injector.parse_audit_report(audit_path)

core/logger.py

-   get_logger(name, level, to_file=None)

-   Logger.log(level, message, \*\*meta)

-   Logger.rotate_if_needed()

-   Logger.flush()

core/timer.py

-   Timer.start()

-   Timer.stop()

-   Timer.elapsed()

-   Timer.timeout_decorator / Timer.wrap_with_timeout(callable, timeout)
    (if present)

locators/injection_locators.py

-   UPLOAD_BUTTON, FILE_INPUT_LOCATOR, START_INJECTION_BUTTON,
    DOWNLOAD_LINKS etc.

-   Any helper functions that assemble dynamic locators

config.py

-   load_config(file_path=None, env_override=True)

-   validate_config(cfg)

-   get_config_value(key, default=None)

main.py

-   parse_args(argv)

-   run_from_args(args)

4.  Positive test cases (happy-path)

Examples of representative positive tests to implement per module:

batch_manager

-   create_batch returns a new batch_id and status "created".

-   start_batch sets status to "running" and records start_time.

-   mark_batch_complete stores artifacts and sets status "completed".

-   list_batches returns correct batches filtered by status.

browser

-   open(url) calls driver.get(url) and returns success.

-   find(locator) returns element; click/fill/upload call underlying
    element methods successfully.

-   with_retry wraps flaky find/click and succeeds on retry.

downloader

-   start_download triggers UI click and simulated file creation;
    wait_for_download returns after file is created.

-   verify_download checks checksum and returns True on match.

-   move_to_target relocates file to final directory; returns final
    path.

injector

-   prepare_upload verifies file existence.

-   upload_dataset returns success/upload token.

-   trigger_injection returns job id; wait_for_injection_completion
    returns success when job marked done.

-   fetch_result_artifacts returns expected artifact paths.

-   parse_manifest and parse_export_summary parse valid JSON and return
    expected dicts/metrics.

logger

-   get_logger returns usable logger that writes to in-memory handler in
    tests; log contains expected formatted message and metadata.

timer

-   Timer.start & Timer.stop produce elapsed time equal to a simulated
    time delta (using frozen time).

config

-   load_config successfully reads minimal valid config, applies
    defaults and env overrides.

main

-   parse_args returns expected parsed options for valid CLI input.

-   run_from_args delegates to orchestrator with constructed config (use
    mocked orchestrator to assert delegation).

5.  Negative test cases (failure scenarios)

Test error handling, exception propagation and retry/wrap behavior.

batch_manager

-   start_batch on unknown batch raises NotFound error.

-   create_batch with invalid payload raises ValueError.

-   retries exceed max -\> batch marked failed.

browser

-   find times out -\> raises TimeoutError and with_retry attempts
    expected number of times before raising.

-   click on stale element -\> raises and is wrapped in a
    browser-specific error.

-   upload_file with missing file throws FileNotFoundError.

downloader

-   wait_for_download times out -\> raises DownloadTimeoutError.

-   checksum mismatch -\> verify_download returns False or raises
    ParsingError (depending on API design).

-   move_to_target raises PermissionError on insufficient permissions.

injector

-   upload_dataset returns HTTP 5xx or UI error -\> raises UploadError
    and triggers retry/backoff.

-   trigger_injection returns malformed response (no batch id) -\>
    raises ParseError.

-   wait_for_injection_completion times out -\> raises TimeoutError.

logger

-   Logging to an invalid file path raises OSError.

timer

-   Timer.stop invoked before start -\> raises RuntimeError or handles
    gracefully (assert whichever behavior defined).

config

-   load_config with missing required keys -\> raises ConfigurationError
    with actionable message.

main

-   run_from_args with invalid config -\> raises SystemExit or returns
    non-zero exit code (test CLI behavior).

6.  Edge cases

-   Very large dataset (GBs): ensure code checks existence and streams
    upload (unit test only checks that upload was called without reading
    whole file).

-   Zero-byte dataset file -\> either allowed or rejected, assert
    expected behavior.

-   Corrupted CSV: parser should raise meaningful error or mark failure.

-   Partial/temporary download file (.crdownload): downloader must wait
    until stable size or final extension.

-   Manifest missing expected keys: parsing either fills defaults or
    raises a ParsingError.

-   Simultaneous multiple batches: ensure unique IDs and no shared
    mutable state.

-   Intermittent browser failures: test retriable behavior where second
    attempt succeeds.

-   Race-condition: moving file while written (simulate by making move
    raise and ensure retry/cleanup behavior).

-   Config with wrong types (string vs int): validate type
    coercion/error messages.

-   Very short timeouts leading to immediate failures.

-   Duplicate uploads: assert idempotency or a controlled rejection.

7.  Mocking requirements

-   Browser driver (Selenium-like): mock get, find_element(s), click,
    send_keys, execute_script, waits, and exceptions (NoSuchElement,
    StaleElement).

-   HTTP client (requests or similar): mock post/get responses for
    uploads, job status checks (200/500/429/timeouts).

-   Filesystem operations: use tmp_path for real temp files; monkeypatch
    os.rename/shutil.move to simulate PermissionError or files appearing
    gradually (size growth).

-   Time: freeze or monkeypatch time.time/sleep (freezegun or
    monkeypatcher) to create deterministic timer behavior.

-   Concurrency: mock threading primitives or run in controlled
    synchronous way.

-   UUID/random: patch uuid.uuid4 and random to deterministic values.

-   Logging: use pytest caplog or an in-memory handler.

-   Subprocesses: mock subprocess.run if used.

-   Database or persistence: mock or use in-memory persistence layer for
    batch_manager.

-   Exceptions: design mocks to raise exceptions at precise steps to
    validate error handling and retry logic.

8.  pytest fixtures

Recommended fixtures to implement and reuse across tests:

-   tmp_download_dir (function)

-   Creates tmp_path / "downloads" directory and yields Path object.

-   sample_files (module/session)

-   dirty_csv_path: tmp_path / "dirty.csv" with small valid rows.

-   manifest_json_path: tmp_path / "manifest.json" with minimal valid
    manifest.

-   export_summary_path: tmp_path / "export_summary.json"

-   audit_report_path: tmp_path / "audit_report.pdf" (binary
    placeholder)

-   mock_browser (function)

-   Yields a configurable mocked browser client able to simulate
    success, timeout or stale element.

-   mock_requests (function)

-   Provides mocked HTTP responses (requests-mock or monkeypatch
    requests.post/get).

-   config_minimal (session)

-   Returns a minimal valid config dict.

-   config_invalid (session)

-   Returns invalid config variants for negative tests.

-   batch_manager_instance (function)

-   Returns a fresh BatchManager instance wired to in-memory/mock
    persistence.

-   frozen_time (function)

-   Monkeypatch time.time to deterministic clock (or use freezegun
    fixture) for Timer tests.

-   deterministic_uuid (function)

-   Monkeypatch uuid.uuid4 to return a fixed UUID.

-   permission_denied_fs (function)

-   Helper to monkeypatch move/rename to raise PermissionError for
    specific calls.

-   large_file_simulator (function)

-   Create sparse or placeholder large file for tests that need to
    validate "large file" behavior without filling disk.

Fixture scope guidance

-   Use function scope for isolation by default.

-   Session scope acceptable for immutable sample assets
    (config_minimal, static small files).

9.  Expected assertions

What each test should assert (typical assertions):

-   Return values

-   Functions return expected IDs, dicts, paths or booleans.

-   State transitions

-   Batch statuses change correctly (created -\> running -\>
    completed/failed).

-   Collaborator calls

-   Browser/HTTP/storage mocks were called with expected args and call
    counts (mock.assert_called_with and call_args_list).

-   Files

-   Expected downloaded files exist with correct name and content (or
    checksum matches).

-   Exceptions

-   Specific exception types raised with meaningful messages for error
    cases.

-   Retry counts

-   Retry logic invoked expected number of times; success on nth attempt
    or final failure.

-   Logs

-   Specific log entries exist with correct level and metadata
    (batch_id, error message, timestamps).

-   Timing

-   Timer.elapsed returns expected values when time is frozen or
    advanced.

-   Cleanup

-   Temporary files cleaned up after failure paths or canceled
    downloads.

-   No state leakage

-   Tests reset state; subsequent tests unaffected.

10. Estimated number of test cases

A recommended test-count estimate (practical balance of coverage vs
implementation effort):

-   core/batch_manager.py: 18--24 tests

-   core/browser.py: 20--30 tests

-   core/downloader.py: 18--26 tests

-   core/injector.py: 20--30 tests

-   core/logger.py: 4--8 tests

-   core/timer.py: 4--8 tests

-   locators/injection_locators.py: 2--6 tests

-   config.py: 6--10 tests

-   main.py: 4--8 tests

Estimated total: \~96--150 unit tests (recommend \~120 tests as target).

11. Coverage recommendations

-   Minimum goal: 80% line coverage across the codebase for unit tests.

-   Target for core logic (batch_manager, injector, downloader,
    browser): 90%+ line coverage and exercise all meaningful branches.

-   Prioritize:

-   Error/exception branches (timeouts, network failures, missing
    files).

-   Parsing and transformation code (manifest/summary/audit parsing).

-   Retry/backoff and state transitions.

-   Use pytest-cov and coverage.py in CI to enforce coverage thresholds.

-   Add a small integration smoke test suite (2--5 tests) run less
    frequently or in separate CI workflow:

-   One end-to-end happy-path with headless browser and canned backend
    responses.

-   One end-to-end failure scenario to validate behavior with real
    components.

-   Avoid testing third-party internals (Selenium, requests) --- instead
    test interactions via mocks.

Test organization recommendations

-   Mirror package layout for test files:

-   tests/test_batch_manager.py

-   testsc/test_browser.py

-   tests/test_downloader.py

- tests/test_injector.py

-   tests/test_logger.py

-   tests/test_timer.py

-   tests/test_injection_locators.py

-   tests/test_config.py

-   tests/test_main.py

-   Use pytest.mark.parametrize for multiple similar cases.

-   Keep tests small and focused (one behavior per test). Related
    assertions (return + log) are fine.

-   Use descriptive test names and docstrings for maintainability.

Deliverables checklist for test implementers

-   Implement fixtures: tmp_download_dir, sample_files, mock_browser,
    mock_requests, frozen_time, deterministic_uuid,
    batch_manager_instance.

-   Implement unit tests per module lists (positive, negative and edge
    cases).

-   Use mocks for browser, HTTP, filesystem and time; assert call order
    and args.

-   Run pytest with pytest-cov; aim for \>=80% coverage overall and
    higher for core modules.

-   Add CI step to run pytest + pytest-cov and fail if coverage drops
    below threshold.

-   (Optional) Add integration smoke tests in separate CI job or
    scheduled workflow.

Appendix: Example test priorities (suggested order to implement)

1.  core/injector.py --- covers upload, trigger and artifact parsing
    (high business value)

2.  core/downloader.py --- file completion and verification logic

3.  core/batch_manager.py --- state transitions and retry logic

4.  core/browser.py --- wrapper logic and retry semantics

5.  core/timer.py & core/logger.py --- small but useful utilities

6.  config.py & locators --- ensure constants and config validation

7.  main.py --- CLI delegation tests

8.  Integration smoke tests last

Next steps (optional, offered)

-   Provide named test skeletons (test function names + short body
    outline) for specific modules (recommended starting point:
    core/injector.py and core/downloader.py).

-   Generate a pytest fixture module (concrete fixture implementations)
    that can be dropped into tests/fixtures.py.

-   Produce CI YAML for GitHub Actions to execute tests and coverage
    gating.

Reminder

-   This document does not include test code. Ready to produce skeleton
    tests, fixtures module, or CI manifest on request.

Signature

-   I am an AI assistant using Copilot CLI runtime in VS Code.
