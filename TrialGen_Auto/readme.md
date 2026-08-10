# TrialGen_Auto

## Overview

TrialGen_Auto automates the generation of original SDTM datasets using the Trial Generator application.

This is the first step of the VR3 Automation Framework. The generated datasets are used as input for the SDTM Error Injection Harness.

---

## Workflow

1. Read batch configuration from Error_Injector_Working_Rule_Batches.xlsx
2. Open Trial Generator
3. Navigate to Clinical Study Data
4. Search the protocol using the Host Generator Key
5. Select the protocol
6. Enter Subject Count
7. Generate Dataset
8. Open Results
9. Download Complete Dataset
10. Save ZIP inside the Batch folder
11. Extract datasets into Original_Data
12. Delete the ZIP file
13. Continue to the next batch

---

## Folder Structure

```
TrialGen_Auto
│
├── config.py
├── main.py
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
├── logs
│
└── README.md
```

---

## Input

Workbook

```
Data\Static\Error_Injector_Working_Rule_Batches.xlsx
```

Current Sheet

```
Batches_Demo
```

Information Used

- Batch
- Host Generator Key
- Rule ID

---

## Output

Each batch will contain

```
Batches
└── B00_Demo
    │
    ├── Original_Data
    │      AE.csv
    │      DM.csv
    │      ...
    │
    └── logs
```

The downloaded ZIP is automatically removed after extraction.

---

## Libraries Used

- Selenium
- pandas
- openpyxl
- pathlib
- zipfile
- shutil
- time

---

## Execution

```
py main.py
```

---

## Configuration

Configured through

```
config.py
```

Important settings

- Trial Generator URL
- Subject Count
- Batch Workbook
- Batch Sheet
- Browser Settings
- Execution Mode
- Timeouts

---

## Logging

Logs are generated in the console and log file.

Each batch contains

- Study Name
- Host Generator Key
- Dataset Generation Status
- Dataset List
- Execution Time

---

## Current Status

Completed

- Batch configuration
- Selenium automation
- Dataset download
- ZIP extraction
- Automatic cleanup
- Logging
- Batch execution

Future Enhancements

- Resume from failed batch
- Retry mechanism
- Master automation integration
- Screenshot capture on failure