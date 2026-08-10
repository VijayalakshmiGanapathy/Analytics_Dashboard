# Error_Injection_Auto

## Overview

Error_Injection_Auto automates the SDTM Error Injection Harness using Selenium.

The automation uploads the original SDTM datasets, injects validation errors based on the configured rule list, downloads all generated outputs, and organizes them into the batch folder.

This program is part of the VR3 Automation Framework.

```
TrialGen_Auto
        ↓
Error_Injection_Auto
        ↓
TD_Val_Auto
        ↓
P21_Run_Auto
        ↓
Kwalify_Run_Auto
        ↓
K_P21_Comparison
```

---

# Features

- Batch-based execution
- Reads rule configuration from Excel
- Uploads Original Data automatically
- Searches and selects all target rules
- Runs Error Injection
- Downloads:
  - Manifest
  - Imputed Dataset
  - Summary Report
  - Audit Report
- Automatically renames downloaded reports
- Automatically extracts the imputed dataset
- Produces organized batch folders

---

# Folder Structure

```
Error_Injection_Auto/

│
├── core/
│   ├── batch_manager.py
│   ├── browser.py
│   ├── downloader.py
│   ├── injector.py
│   ├── logger.py
│   └── timer.py
│
├── locators/
│   └── injection_locators.py
│
├── config.py
├── main.py
├── README.md
└── PLAN.md
```

---

# Input

## Original Data

```
Data/
└── Batches/
    └── B00_Demo/
        └── Original_Data/
            *.csv
```

---

## Rule Workbook

```
Static/
└── Error_Injector_Working_Rule_Batches.xlsx
```

Current sheet used

```
Batches_Demo
```

When production batches are ready update

```
Batches_Demo

↓

Batches
```

inside

```
config.py
```

---

# Output

For batch

```
B00_Demo
```

the generated files are

```
B00_Demo/

│
├── Original_Data/
├── imputed/
│     *.csv
│
├── manifest_B00.json
├── export_summary_B00.csv
├── export_audit_report_B00.csv
```

---

# Workflow

1. Open SDTM Error Injection Harness
2. Open Upload page
3. Upload Original Data
4. Search each Rule ID
5. Select matching rules
6. Open Run page
7. Run Error Injection
8. Wait for completion
9. Download Manifest
10. Download Imputed Dataset
11. Extract Imputed Dataset
12. Download Summary Report
13. Open Audit page
14. Download Audit Report

---

# Configuration

Important settings are stored in

```
config.py
```

Examples

- Batch workbook
- Batch sheet
- Run mode
- Browser download location
- URLs

---

# Run

```
py main.py
```

---

# Current Status

✔ Stable

✔ Selenium Automation Complete

✔ Automatic Downloads

✔ Automatic Extraction

✔ Automatic File Renaming

✔ Batch Based Execution