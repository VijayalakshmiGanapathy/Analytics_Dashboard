# P21_Run_Auto

## Overview

P21_Run_Auto is a Python-based automation framework developed to execute Pinnacle21 Community CLI validation for SDTM studies.

The automation automatically discovers study batches, validates the SDTM datasets present in the **dirty** folder using Pinnacle21 CLI, and stores the generated validation report in the corresponding batch folder using a standardized naming convention.

The project is designed to integrate with the Kwalify automation framework and the Kwalify vs Pinnacle21 comparison automation.

---

# Features

- Automatic batch discovery
- Single / Multiple batch execution
- Automatic Run ID generation
- Automatic report naming
- Automatic report folder creation
- Pinnacle21 CLI execution
- Execution logging
- Execution timing
- Configuration validation
- Continue processing remaining batches if one batch fails
- Save CLI console logs when validation fails

---

# Folder Structure

```
P21_Run_Auto
│
├── config.py
├── main.py
│
├── core
│   ├── batch_manager.py
│   ├── validator.py
│   ├── logger.py
│   └── timer.py
│
├── logs
│
└── README.md
```

---

# Input Folder Structure

```
Batches
│
├── B00_Demo
│   ├── dirty
│   │    ├── AE.csv
│   │    ├── DM.csv
│   │    └── ...
│   │
│   └── P21 Report
```

The automation validates every CSV dataset inside the **dirty** folder.

---

# Output

Generated report

```
P21_B00_Run1.xlsx
```

Stored inside

```
Batches
    └── B00_Demo
            └── P21 Report
```

The Run ID is automatically generated based on existing reports.

Example

```
Run1
Run2
Run3
...
```

---

# Execution

Run

```bash
py main.py
```

---

# Execution Flow

```
Read Configuration

↓

Validate Configuration

↓

Discover Batch(es)

↓

Locate dirty Folder

↓

Generate Run ID

↓

Generate Output Report Name

↓

Execute Pinnacle21 CLI

↓

Generate Validation Report

↓

Save Report

↓

Generate Logs

↓

Continue to Next Batch

↓

Automation Summary
```

---

# Configuration

The following items can be configured.

- Single / All Batch Execution
- Batch Folder
- Data Folder
- Pinnacle21 CLI Location
- Java Executable
- Engine Version
- SDTM Standard
- Configuration XML
- Timeout

---

# Logging

The automation generates

```
logs/
    automation.log
```

Logs include

- Batch Information
- Dataset List
- Validation Status
- Processing Time
- Report Location
- Automation Summary

If validation fails

```
Batch Folder
    └── logs
            RunX_console.log
```

is created containing

- CLI Standard Output
- CLI Error Output

---

# Libraries Used

- Python 3.x
- subprocess
- pathlib
- logging
- time

---

# Current Features

✔ Single Batch Processing

✔ Multiple Batch Processing

✔ Automatic Report Naming

✔ Automatic Run ID Generation

✔ Automatic Report Folder Creation

✔ Pinnacle21 CLI Execution

✔ Logging

✔ Timing

✔ Configuration Validation

✔ Continue Processing After Batch Failure

✔ CLI Failure Logging

---

# Future Enhancements

- Automatic Pinnacle21 Installation Detection
- Integration into Master Automation Pipeline
- Parallel Batch Processing
- Dashboard Reporting

---

# Integration

This project is intended to be executed after the dirty datasets are created and before the benchmarking step.

```
Dirty Folder

↓

P21_Run_Auto

↓

Kwalify_Run_Auto

↓

K_P21_Comparison
```