# TrialGen_Auto Development Plan

## Objective

Automatically generate original SDTM datasets from Trial Generator for every configured batch.

---

# Current Workflow

Read Batch Configuration

↓

Open Trial Generator

↓

Clinical Study Data

↓

Search Host Generator Key

↓

Select Protocol

↓

Enter Subject Count

↓

Generate Dataset

↓

View Results

↓

Download Complete Dataset

↓

Save ZIP inside Batch Folder

↓

Extract ZIP to Original_Data

↓

Delete ZIP

↓

Proceed to Next Batch

---

## Components

### config.py

Stores

- URLs
- Folder paths
- Subject Count
- Browser settings
- Timeouts
- Execution mode

---

### batch_manager.py

Responsibilities

- Read batch workbook
- Read Host Generator Key
- Read Rule IDs
- Create folder structure

---

### browser.py

Responsibilities

- Configure Chrome
- Configure download directory
- Configure download behaviour
- Launch browser

---

### trialgen.py

Responsibilities

- Navigate Trial Generator
- Generate dataset
- Download dataset

---

### downloader.py

Responsibilities

- Wait for ZIP download
- Rename ZIP
- Extract ZIP
- Verify CSV extraction
- Delete ZIP

---

### main.py

Responsibilities

- Batch loop
- Logging
- Error handling
- Timing
- Browser lifecycle

---

## Folder Structure

```
Batch

├── Original_Data

├── logs

└── (temporary TrialGen ZIP)
```

---

## Design Principles

- One responsibility per module
- Batch-oriented execution
- Simple logging
- Config-driven execution
- Easy maintenance
- Independent execution

---

## Integration

TrialGen_Auto becomes Step 1 of VR3 Automation

```
TrialGen_Auto

↓

Error_Injection_Auto

↓

P21_Run_Auto

↓

TD_Val_Auto

↓

Kwalify_Run_Auto

↓

K_P21_Comparison
```

---

## Completed

- Modular architecture
- Batch manager
- Browser manager
- Selenium workflow
- ZIP download
- ZIP extraction
- Automatic cleanup
- Batch execution
- Logging
- Configuration

---

## Planned Improvements

### High Priority

- Resume from failed batch
- Retry failed Selenium actions
- Screenshot on failure

### Medium Priority

- Progress indicator
- Batch summary report
- Browser reuse between batches

### Low Priority

- Parallel execution
- Email notification
- Dashboard integration

---

## Current Version

Version 1.0