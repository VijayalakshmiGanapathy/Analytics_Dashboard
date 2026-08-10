# Kwalify Run Automation

## Overview

Kwalify Run Automation automates the complete validation workflow for Kwalify studies.

The automation performs the following tasks:

1. Login to Backend API
2. Detect available study batches
3. Create study (if required)
4. Configure study domains
5. Upload SDTM datasets
6. Run conversion
7. Run validation
8. Download Validation Report
9. Rename and organize reports
10. Generate execution logs

The objective is to reduce manual intervention during validation runs while producing consistent outputs and execution logs.

---

# Project Structure

```
Kwalify_Run_Auto
│
├── core/
│   ├── api_client.py
│   ├── auth.py
│   ├── logger.py
│   ├── timer.py
│   ├── study_manager.py
│   ├── upload_manager.py
│   ├── validation_manager.py
│   ├── report_downloader.py
│   └── ...
│
├── config/
│
├── Data/
│   └── Batches/
│       └── Demo/
│           ├── AE.csv
│           ├── DM.csv
│           ├── ...
│           └── Kwalify Report/
│
├── logs/
│   └── automation.log
│
├── main.py
└── README.md
```

---

# Workflow

```
Detect Batch
      │
      ▼
Study Exists?
      │
 ┌────┴────┐
 │         │
Yes       No
 │         │
 │     Create Study
 │         │
 └────┬────┘
      │
Upload Files
      │
Conversion
      │
Validation
      │
Download Report
      │
Rename Report
      │
Execution Complete
```

---

# Report Naming

Downloaded report

```
Validation_Report_Demo_Run21.xlsx
```

is automatically renamed to

```
K_Dem_Run21.xlsx
```

and stored under

```
Data/
└── Batches/
    └── Demo/
        └── Kwalify Report/
```

---

# Logging

Execution logs are written to

```
logs/
```

using rotating log files.

Each execution has a unique Execution ID.

Example

```
RUN-20260623-103241-A2F1
```

This ID appears in both the console and log file for easy tracking.

---

# Current Features

- Backend login
- Automatic study creation
- Domain configuration
- Dataset upload
- Validation execution
- Selenium frontend login
- Automatic report download
- Automatic report renaming
- Structured logging
- Rotating log files
- Step timing support

---

# Requirements

- Python 3.13+
- Google Chrome
- ChromeDriver (webdriver-manager)
- Selenium
- Requests

Install

```
pip install -r requirements.txt
```

---

# Running

```
py main.py
```

---

# Current Status

Project Status:

✔ Stable

Automation currently performs an end-to-end validation run with minimal manual intervention.