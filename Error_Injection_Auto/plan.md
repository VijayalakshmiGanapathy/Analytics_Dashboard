# Error_Injection_Auto Plan

## Objective

Automatically generate imputed SDTM datasets from the SDTM Error Injection Harness for every configured batch.

---

# Inputs

## Original Data

```
Data/Batches/<Batch>/Original_Data/
```

## Rule Configuration

```
Error_Injector_Working_Rule_Batches.xlsx
```

Sheet

```
Batches_Demo
```

Future

```
Batches
```

---

# Outputs

For every batch

```
manifest_<BatchPrefix>.json

export_summary_<BatchPrefix>.csv

export_audit_report_<BatchPrefix>.csv

imputed/
```

---

# Automation Flow

```
Read Batch Workbook
        ↓
Create Batch Information
        ↓
Launch Browser
        ↓
Open Injection Harness
        ↓
Upload Original Dataset
        ↓
Search Rules
        ↓
Select Rules
        ↓
Run Injection
        ↓
Wait for Completion
        ↓
Download Manifest
        ↓
Rename Manifest
        ↓
Download Imputed Dataset
        ↓
Extract ZIP
        ↓
Delete ZIP
        ↓
Download Summary Report
        ↓
Rename Report
        ↓
Open Audit
        ↓
Download Audit Report
        ↓
Rename Report
        ↓
Next Batch
```

---

# Design Principles

- Modular architecture
- Single responsibility per module
- Batch driven execution
- Configuration driven
- Consistent logging
- Consistent folder structure
- Easy maintenance
- Minimal hardcoded values

---

# Current Folder Structure

```
Batch/

├── Original_Data/
├── imputed/
├── manifest_B00.json
├── export_summary_B00.csv
└── export_audit_report_B00.csv
```

---

# Future Enhancements

- Parallel batch execution
- Retry failed downloads
- Resume interrupted execution
- Progress indicator
- HTML execution report
- Screenshot capture on failures
- Email notification
- Integration with VR3 master automation

---

# Dependencies

- Selenium
- ChromeDriver
- pandas
- openpyxl

---

# Current Status

Completed

- Browser Automation
- Rule Selection
- Error Injection
- File Downloads
- File Extraction
- File Renaming
- Batch Processing