

# TrialGen Automation Unit Testing Plan

## Project Name
**TrialGen Automation**


---

# Objective

To verify that each module, function, and workflow of the TrialGen Automation project behaves correctly and independently before integrating with the Error Injection Automation, P21 Automation, and other downstream components.

---

# Scope

The unit testing covers:

* Configuration validation
* Batch workbook processing
* Browser initialization
* Trial Generator automation workflow
* Dataset download and extraction
* Logging utilities
* Timer utilities
* Main orchestration
* Folder creation
* Exception handling
* Selenium method validation (using mocks)

The testing does **not** validate the actual Trial Generator website or browser behavior. External dependencies such as Selenium WebDriver and file downloads should be mocked during unit testing.

---

# Project Structure

```
TrialGen_Auto
│
├── core
│   ├── batch_manager.py
│   ├── browser.py
│   ├── downloader.py
│   ├── logger.py
│   ├── timer.py
│   └── trialgen.py
│
├── locators
│   └── trialgen_locators.py
│
├── downloads
│
├── logs
│   └── automation.log
│
├── tests
│
├── config.py
├── main.py
├── plan.md
├── readme.md
└── Trialgen Automation Unit Testing Plan.md
```

---

# Unit Testing Modules

---

# Module 1

## config.py

### Scope

Validate project configuration settings.

### Objectives

* Verify default configuration values.
* Validate folder paths.
* Verify timeout values.
* Verify execution mode.
* Verify subject count configuration.

### Test Cases

| Test ID | Test Case                | Expected Result |
| ------- | ------------------------ | --------------- |
| CFG_001 | RUN_MODE exists          | PASS            |
| CFG_002 | DATA_FOLDER exists       | PASS            |
| CFG_003 | STATIC_FOLDER exists     | PASS            |
| CFG_004 | Workbook path configured | PASS            |
| CFG_005 | Subject Count configured | PASS            |
| CFG_006 | Download folder created  | PASS            |
| CFG_007 | Log folder created       | PASS            |

---

# Module 2

## core/batch_manager.py

### Scope

Read batch workbook and prepare batch configuration.

### Functions

```
__init__()

get_batches()

get_batch_info()
```

### Objectives

* Read Excel workbook.
* Retrieve batch names.
* Read Host Generator Key.
* Read Rule IDs.
* Create batch folders.
* Create Original_Data folder.
* Create logs folder.

### Test Cases

| Test ID | Function       | Expected Result                 |
| ------- | -------------- | ------------------------------- |
| BM_001  | **init**       | Workbook loaded                 |
| BM_002  | **init**       | Invalid workbook raises error   |
| BM_003  | get_batches    | Single batch returned           |
| BM_004  | get_batches    | All batches returned            |
| BM_005  | get_batches    | Invalid batch raises ValueError |
| BM_006  | get_batch_info | Returns dictionary              |
| BM_007  | get_batch_info | Original_Data folder created    |
| BM_008  | get_batch_info | Logs folder created             |
| BM_009  | get_batch_info | Rule count correct              |
| BM_010  | get_batch_info | ZIP filename created            |

---

# Module 3

## core/browser.py

### Scope

Browser initialization.

### Functions

```
get_driver()

close_driver()
```

### Objectives

* Launch Chrome.
* Configure download directory.
* Apply browser options.
* Close browser.

### Test Cases

| Test ID | Function     | Expected Result               |
| ------- | ------------ | ----------------------------- |
| BR_001  | get_driver   | Chrome driver created         |
| BR_002  | get_driver   | Download directory configured |
| BR_003  | get_driver   | Headless mode applied         |
| BR_004  | get_driver   | Timeout configured            |
| BR_005  | close_driver | Driver closed                 |

---

# Module 4

## core/trialgen.py

### Scope

Automate Trial Generator workflow.

### Functions

```
visible()

clickable()

open()

open_clinical_study()

select_protocol()

set_subject_count()

generate_dataset()

open_results()

download_dataset()

run()
```

### Objectives

Verify every Selenium action executes correctly.

### Test Cases

| Test ID | Function            | Expected Result               |
| ------- | ------------------- | ----------------------------- |
| TG_001  | visible             | Element located               |
| TG_002  | clickable           | Clickable element returned    |
| TG_003  | open                | Trial Generator URL opened    |
| TG_004  | open_clinical_study | Clinical Study page opened    |
| TG_005  | select_protocol     | Protocol selected             |
| TG_006  | set_subject_count   | Subject count updated         |
| TG_007  | generate_dataset    | Generate button clicked       |
| TG_008  | open_results        | Results opened                |
| TG_009  | download_dataset    | Download initiated            |
| TG_010  | run                 | Workflow executed in sequence |

---

# Module 5

## core/downloader.py

### Scope

Handle dataset download.

### Functions

```
wait_for_download()

rename_download()

extract()

verify()

cleanup()

process()
```

### Objectives

Manage downloaded ZIP file.

### Test Cases

| Test ID | Function          | Expected Result            |
| ------- | ----------------- | -------------------------- |
| DL_001  | wait_for_download | ZIP detected               |
| DL_002  | wait_for_download | Timeout handled            |
| DL_003  | rename_download   | ZIP renamed                |
| DL_004  | extract           | Files extracted            |
| DL_005  | verify            | CSV verified               |
| DL_006  | cleanup           | ZIP deleted                |
| DL_007  | process           | Complete workflow executed |

---

# Module 6

## core/logger.py

### Scope

Logging.

### Functions

```
separator()

section()

subitem()

blank()

info()

success()

warning()

error()

start_run()

end_run()
```

### Objectives

Verify logging functions execute correctly.

### Test Cases

| Test ID | Function  | Expected Result        |
| ------- | --------- | ---------------------- |
| LG_001  | info      | Log written            |
| LG_002  | success   | Success logged         |
| LG_003  | warning   | Warning logged         |
| LG_004  | error     | Error logged           |
| LG_005  | separator | Separator written      |
| LG_006  | section   | Section written        |
| LG_007  | start_run | Execution ID generated |
| LG_008  | end_run   | Completion logged      |
| LG_009  | blank     | Blank line logged      |
| LG_010  | subitem   | Subitem formatted correctly |

---

# Module 7

## core/timer.py

### Scope

Execution timing.

### Functions

```
StepTimer.start()

StepTimer.stop()

Timer.reset()

Timer.elapsed

Timer.elapsed_str
```

### Objectives

Measure execution time.

### Test Cases

| Test ID | Function          | Expected Result       |
| ------- | ----------------- | --------------------- |
| TM_001  | start             | Timer starts          |
| TM_002  | stop              | Elapsed time returned |
| TM_003  | stop before start | Returns 0             |
| TM_004  | reset             | Timer reset           |
| TM_005  | elapsed_str       | Correct format        |

---

# Module 8

## locators/trialgen_locators.py

### Scope

Validate Selenium locators.

### Objectives

Ensure all required locators are defined correctly.

### Test Cases

| Test ID | Test Case                          | Expected Result |
| ------- | ---------------------------------- | --------------- |
| LOC_001 | Clinical Study locator exists      | PASS            |
| LOC_002 | Search box locator exists          | PASS            |
| LOC_003 | Subject Count locator exists       | PASS            |
| LOC_004 | Generate button locator exists     | PASS            |
| LOC_005 | View Results locator exists        | PASS            |
| LOC_006 | Download Complete Dataset button exists | PASS    |
| LOC_007 | Download button locator exists     | PASS            |

> **Note:** Since this file contains only locator constants, unit tests should verify that each locator is defined and has the expected `(By, value)` tuple format rather than interacting with the UI.

---

# Module 9

## main.py

### Scope

Project orchestration.

### Objectives

Coordinate complete TrialGen automation.

### Test Cases

| Test ID  | Test Case                 | Expected Result |
| -------- | ------------------------- | --------------- |
| MAIN_001 | BatchManager initialized  | PASS            |
| MAIN_002 | Browser created           | PASS            |
| MAIN_003 | TrialGen executed         | PASS            |
| MAIN_004 | Downloader executed       | PASS            |
| MAIN_005 | Browser closed            | PASS            |
| MAIN_006 | Success count updated     | PASS            |
| MAIN_007 | Failure count updated     | PASS            |
| MAIN_008 | Continue on failure works | PASS            |
| MAIN_009 | Summary displayed         | PASS            |

---

# Test Folder Structure

Create the following files under the `tests` folder:

```
tests/
│
├── test_config.py
├── test_batch_manager.py
├── test_browser.py
├── test_trialgen.py
├── test_downloader.py
├── test_logger.py
├── test_timer.py
├── test_locators.py
└── test_main.py
```

---

# Overall Test Coverage

| Module               | No. of Functions         | Priority |
| -------------------- | ------------------------ | -------- |
| config.py            | Configuration constants  | Medium   |
| batch_manager.py     | 3                        | High     |
| browser.py           | 2                        | High     |
| trialgen.py          | 10                       | Critical |
| downloader.py        | 6                        | Critical |
| logger.py            | 10                       | Medium   |
| timer.py             | 5                        | Low      |
| trialgen_locators.py | Locator constants        | Low      |
| main.py              | 1 orchestration workflow | Critical |

---

# Negative Test Cases (Error Scenarios)

These test cases validate error handling and edge cases:

| Test ID | Module | Scenario | Expected Result |
| ------- | ------ | -------- | --------------- |
| NEG_001 | batch_manager.py | Invalid batch name provided | ValueError raised with descriptive message |
| NEG_002 | batch_manager.py | Workbook file not found | FileNotFoundError raised |
| NEG_003 | batch_manager.py | Excel sheet name invalid | KeyError or ValueError raised |
| NEG_004 | downloader.py | Download timeout exceeded | TimeoutError raised |
| NEG_005 | downloader.py | ZIP file corrupted | ZipFile exception raised |
| NEG_006 | downloader.py | No CSV files in extracted ZIP | Exception raised |
| NEG_007 | trialgen.py | Element not found on page | TimeoutException from Selenium |
| NEG_008 | trialgen.py | Clickable element not available | TimeoutException from Selenium |
| NEG_009 | main.py | Batch processing fails, CONTINUE_ON_BATCH_FAILURE=False | Exception propagates and execution stops |
| NEG_010 | main.py | Batch processing fails, CONTINUE_ON_BATCH_FAILURE=True | Error logged but execution continues |
| NEG_011 | config.py | Download folder cannot be created | Exception during folder creation |
| NEG_012 | config.py | Logs folder cannot be created | Exception during folder creation |

---

# Mock Strategy & Testing Approach

## Overview
Unit tests mock external dependencies to isolate functionality. This enables fast, reliable, and repeatable tests without requiring actual Trial Generator access or file operations.

## Components to Mock

### 1. **Selenium WebDriver (trialgen.py, browser.py)**
```python
from unittest.mock import Mock, MagicMock, patch

# Mock the WebDriver
mock_driver = MagicMock()
mock_driver.get = Mock()
mock_driver.execute_script = Mock(return_value=None)
mock_driver.quit = Mock()
```

**When to use:**
- Test all TrialGen methods without touching real browser
- Test element wait conditions (visible, clickable)
- Verify correct JavaScript execution

### 2. **Excel File Reading (batch_manager.py)**
```python
import pandas as pd
from unittest.mock import patch

mock_excel_data = pd.DataFrame({
    'Batch': ['B00_Demo', 'B01_Test'],
    'Host Generator Key': ['DEMO-KEY-001', 'TEST-KEY-001'],
    'Rule ID': ['R001', 'R002']
})

@patch('pandas.read_excel')
def test_batch_manager(mock_read_excel):
    mock_read_excel.return_value = mock_excel_data
    # Test code here
```

**When to use:**
- Test batch reading without actual Excel files
- Test invalid batch name scenarios
- Test batch filtering logic

### 3. **File System Operations (downloader.py)**
```python
from pathlib import Path
import tempfile
from unittest.mock import patch

# Use pytest tmpdir fixture for temporary folders
@pytest.fixture
def temp_batch_folder(tmpdir):
    return Path(tmpdir) / "batch_folder"

# Or mock file operations
@patch('pathlib.Path.glob')
@patch('zipfile.ZipFile')
def test_downloader(mock_zipfile, mock_glob):
    # Test code here
```

**When to use:**
- Test ZIP extraction without real files
- Test file cleanup
- Test download wait logic

### 4. **Logging (logger.py)**
```python
from unittest.mock import patch, call
import logging

@patch('logging.Logger.info')
def test_logger_info(mock_logger_info):
    from core.logger import info
    info("Test message")
    mock_logger_info.assert_called()
```

**When to use:**
- Verify logging calls are made
- Verify log message format
- Test log level handling

## Testing Tools & Libraries

| Tool | Purpose | Installation |
|------|---------|--------------|
| **pytest** | Test framework | `pip install pytest` |
| **pytest-mock** | Enhanced mocking | `pip install pytest-mock` |
| **pytest-cov** | Coverage reporting | `pip install pytest-cov` |
| **unittest.mock** | Built-in mocking (Python 3.3+) | Built-in |
| **pandas** | Data manipulation (for fixtures) | `pip install pandas` |
| **openpyxl** | Excel file handling | `pip install openpyxl` |

## Fixture Strategy

Common fixtures should be defined in `conftest.py`:

```python
# tests/conftest.py

import pytest
from unittest.mock import MagicMock
from pathlib import Path
import pandas as pd

@pytest.fixture
def mock_driver():
    """Mock Selenium WebDriver"""
    driver = MagicMock()
    driver.get = MagicMock()
    driver.execute_script = MagicMock(return_value=None)
    driver.quit = MagicMock()
    return driver

@pytest.fixture
def mock_excel_data():
    """Sample Excel data for batch_manager tests"""
    return pd.DataFrame({
        'Batch': ['B00_Demo', 'B01_Test'],
        'Host Generator Key': ['DEMO-KEY', 'TEST-KEY'],
        'Rule ID': ['R1', 'R2']
    })

@pytest.fixture
def temp_batch_folder(tmpdir):
    """Temporary folder for file operations"""
    batch_folder = Path(tmpdir) / "batch"
    batch_folder.mkdir(parents=True, exist_ok=True)
    return batch_folder
```

## Test Execution Commands

```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ -v --cov=core --cov=config --cov-report=html

# Run specific test file
pytest tests/test_config.py -v

# Run with markers
pytest tests/ -v -m "not integration"

# Show print statements
pytest tests/ -v -s
```

## Expected Coverage Targets

- **Target:** >90% code coverage
- **config.py:** 100% (simple constants)
- **logger.py:** 95%+ (some internal helper functions may not be directly tested)
- **timer.py:** 100% (simple utilities)
- **batch_manager.py:** 90%+ (requires mocking pandas)
- **trialgen.py:** 85%+ (extensive Selenium mocking required)
- **downloader.py:** 90%+ (requires file system mocking)
- **main.py:** 85%+ (requires mocking all dependencies)

---

# Implementation Priorities

## Phase 2: Setup Infrastructure
1. Create `conftest.py` with shared fixtures
2. Install test dependencies
3. Create test utility functions

## Phase 3: Implementation Order (by complexity)

### Simple (Start Here)
1. test_config.py - Configuration validation
2. test_timer.py - Simple timing utilities
3. test_locators.py - Locator constants validation
4. test_logger.py - Logging function validation

### Medium Complexity
5. test_browser.py - Browser initialization
6. test_downloader.py - File operations

### High Complexity (Critical Path)
7. test_batch_manager.py - Batch reading logic
8. test_trialgen.py - Selenium workflow
9. test_main.py - Integration orchestration

---

# Phase 4: Validation & Reporting (8-10 hours)
1. Run full test suite with coverage reporting
2. Verify >90% code coverage
3. Document test patterns and results

---

# Installation & Setup

## Virtual Environment

**IMPORTANT:** You already have a virtual environment for the Test Automation project. **Use that same one** for TrialGen_Auto tests. No separate virtual environment needed.

```
Test Automation/
├─ venv/                    ← Use this for ALL projects
├─ TrialGen_Auto/
├─ Error_Injection_Auto/
└─ ... (other projects)
```

### Activate Existing Virtual Environment

**On Windows (PowerShell):**
```bash
cd e:\Care2Data\Test Automation
.\venv\Scripts\Activate.ps1
```

**On Windows (CMD):**
```bash
cd e:\Care2Data\Test Automation
venv\Scripts\activate.bat
```

**On Linux/Mac:**
```bash
cd /path/to/Test\ Automation
source venv/bin/activate
```

You'll see `(venv)` in your prompt when activated.

## Dependencies

Install all required packages in the activated virtual environment:

```bash
pip install pytest pytest-mock pytest-cov pandas openpyxl selenium
```

Or split into two commands:
```bash
pip install pytest pytest-mock pytest-cov
pip install pandas openpyxl selenium
```

### Package Details
| Package | Purpose | Version |
|---------|---------|---------|
| pytest | Test framework and discovery | 7.0+ |
| pytest-mock | Enhanced mocking integration with pytest | 3.0+ |
| pytest-cov | Code coverage reporting | 3.0+ |
| pandas | Excel file reading and data fixtures | 1.0+ |
| openpyxl | Excel workbook handling | 3.0+ |
| selenium | WebDriver for browser automation testing | 4.0+ |
| unittest.mock | Built-in Python mocking (included) | - |

## Verify Installation

```bash
# Check pytest is installed
pytest --version

# Verify imports work
python -c "import pytest; import pandas; print('✅ OK')"

# List available tests (before creating conftest.py)
pytest tests/ --collect-only
```

---

# Mock Strategy & Testing Approach

## Components to Mock

### 1. Selenium WebDriver (trialgen.py, browser.py)
Mock the browser automation to avoid actual browser launching:

```python
from unittest.mock import MagicMock, patch

# Mock WebDriver
mock_driver = MagicMock()
mock_driver.get = MagicMock()
mock_driver.execute_script = MagicMock(return_value=None)
mock_driver.quit = MagicMock()
```

**When to use:**
- Test TrialGen methods without launching real browser
- Test element wait conditions (visible, clickable)
- Verify JavaScript execution
- Test navigation and clicking

### 2. Excel File Reading (batch_manager.py)
Mock pandas Excel reading to use test data:

```python
import pandas as pd
from unittest.mock import patch

mock_excel_data = pd.DataFrame({
    'Batch': ['B00_Demo', 'B01_Test'],
    'Host Generator Key': ['KEY1', 'KEY2'],
    'Rule ID': ['R1', 'R2']
})

@patch('pandas.read_excel')
def test_batch_manager(mock_read_excel):
    mock_read_excel.return_value = mock_excel_data
```

**When to use:**
- Test batch reading without Excel files
- Test invalid batch scenarios
- Test batch filtering logic

### 3. File System Operations (downloader.py)
Use temporary folders and mock file operations:

```python
from pathlib import Path
import tempfile

@pytest.fixture
def temp_batch_folder(tmpdir):
    return Path(tmpdir) / "batch"
```

**When to use:**
- Test ZIP extraction
- Test file cleanup
- Test download wait logic

### 4. Logging (logger.py)
Verify logging calls without file I/O:

```python
from unittest.mock import patch

@patch('logging.Logger.info')
def test_logger_info(mock_logger_info):
    from core.logger import info
    info("Test message")
    mock_logger_info.assert_called()
```

**When to use:**
- Verify logging calls are made
- Test log message format
- Test logging levels

---

# Shared Fixtures Template (conftest.py)

```python
# tests/conftest.py

import pytest
from unittest.mock import MagicMock
from pathlib import Path
import pandas as pd

@pytest.fixture
def mock_driver():
    """Mock Selenium WebDriver"""
    driver = MagicMock()
    driver.get = MagicMock()
    driver.execute_script = MagicMock(return_value=None)
    driver.quit = MagicMock()
    driver.set_page_load_timeout = MagicMock()
    driver.maximize_window = MagicMock()
    return driver

@pytest.fixture
def mock_excel_data():
    """Sample Excel data for batch_manager tests.

    This fixture uses realistic batch and rule patterns drawn from
    Error_Injector_Working_Rule_Batches.xlsx data.
    """
    return pd.DataFrame({
        'Batch': ['B01_DM_dates', 'B17_Mixed', 'B26_isolated'],
        'Host Generator Key': [
            'oncology_nsclc',
            'cardiovascular_hfpef',
            'infectious_disease_covid',
        ],
        'Rule ID': ['SD1001', 'SD1002', 'SD1003']
    })


@pytest.fixture
def temp_batch_folder(tmpdir):
    """Temporary batch folder for file operations"""
    batch_folder = Path(tmpdir) / "batch"
    batch_folder.mkdir(parents=True, exist_ok=True)
    (batch_folder / "Original_Data").mkdir(exist_ok=True)
    (batch_folder / "logs").mkdir(exist_ok=True)
    return batch_folder

@pytest.fixture
def mock_batch_info():
    """Sample batch info dictionary"""
    return {
        'batch_name': 'B01_DM_dates',
        'batch_folder': Path('test_batch'),
        'original_data': Path('test_batch/Original_Data'),
        'log_folder': Path('test_batch/logs'),
        'zip_file': Path('test_batch/trialgen_B01_DM_dates.zip'),
        'host_generator_key': 'oncology_nsclc',
        'rule_ids': ['SD1001', 'SD1002'],
        'rule_count': 2,
    }
```

---

# Test Execution Commands

## Run All Tests
```bash
pytest tests/ -v
```

## Run with Coverage Report
```bash
pytest tests/ -v --cov=core --cov=config --cov-report=html
```

## Run Specific Test File
```bash
pytest tests/test_config.py -v
pytest tests/test_batch_manager.py -v
```

## Run with Output
```bash
pytest tests/ -v -s
```

---

# Expected Coverage Targets

| Module | Target | Notes |
|--------|--------|-------|
| config.py | 100% | Simple constants |
| timer.py | 100% | Simple utilities |
| logger.py | 95%+ | Helper functions indirect |
| locators.py | 95%+ | Verify constants |
| batch_manager.py | 90%+ | Mock pandas |
| downloader.py | 90%+ | Mock files |
| browser.py | 90%+ | Mock Selenium |
| trialgen.py | 85%+ | Extensive mocking |
| main.py | 85%+ | Mock dependencies |
| **Overall** | **>90%** | Target minimum |

---

# Implementation Timeline

| Phase | Task | Duration | Status |
|-------|------|----------|--------|
| Phase 1 | Plan Update | 2 hours | ✅ COMPLETE |
| Phase 2 | Setup Infrastructure | 4-6 hours | ⏳ NEXT |
| Phase 3 | Implement Tests | 40-50 hours | ⏳ After Phase 2 |
| Phase 4 | Validation | 8-10 hours | ⏳ After Phase 3 |
| **Total** | **All Phases** | **54-68 hours** | **~2-3 weeks** |

---

# Success Criteria

✅ 82 test cases implemented and passing  
✅ Code coverage >90%  
✅ All edge cases tested  
✅ Mocking strategy consistent  
✅ Fixtures properly setup  
✅ No external dependencies  
✅ CI/CD ready  

---

# Next Steps

## Phase 2: Infrastructure (4-6 hours)
1. Create tests/conftest.py with fixtures
2. Install: `pip install pytest pytest-mock pytest-cov pandas openpyxl selenium`
3. Verify: `python -c "import pytest; print('OK')"`

## Phase 3: Implementation (40-50 hours)
1. Start with simple tests: config, timer, locators, logger
2. Move to medium: browser, downloader
3. Implement complex: batch_manager, trialgen, main
4. Run tests frequently

## Phase 4: Validation (8-10 hours)
1. Run: `pytest tests/ -v --cov=core --cov=config --cov-report=html`
2. Verify coverage >90%
3. Add missing tests for gaps
4. Document patterns

---

# Summary

This document contains everything needed for unit testing:

✅ **Complete Test Specifications** - 82 test cases for 9 modules  
✅ **Mock Strategy** - Detailed approach for each component  
✅ **Setup Instructions** - Dependencies and configuration  
✅ **Implementation Guide** - Phased approach with priorities  
✅ **Code Examples** - Fixture templates and patterns  
✅ **Execution Commands** - All pytest commands documented  
✅ **Coverage Targets** - Module-specific goals  

**Total Coverage:** 100% of functions and locators  
**Status:** Ready for Phase 2 Implementation  
**Effort:** 54-68 hours (~2-3 weeks)  

---

**Version:** 2.0  
**Last Updated:** 2026-07-16  
**Maintained By:** TrialGen Automation Team
