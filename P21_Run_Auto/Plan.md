# P21_Run_Auto Development Plan

## Project Objective

Automate Pinnacle21 Community CLI validation for SDTM studies and generate standardized validation reports for benchmarking against Kwalify.

---

# Phase 1 — Core Framework

## Completed

- Project structure created
- Configuration module
- Logging framework
- Execution timer
- Batch discovery
- Single / All execution mode

Status

✅ Complete

---

# Phase 2 — Batch Management

## Completed

- Discover batches
- Validate dirty folder
- Count datasets
- Generate next Run ID
- Create P21 Report folder
- Generate output filename

Status

✅ Complete

---

# Phase 3 — Pinnacle21 CLI Execution

## Completed

- Build CLI command
- Execute Java process
- Generate report
- Capture execution time
- Detect validation completion
- Save report directly to destination

Status

✅ Complete

---

# Phase 4 — Logging

## Completed

- Execution logging
- Configuration validation logging
- Dataset listing
- Report information
- Automation summary
- CLI console logging on failure

Status

✅ Complete

---

# Phase 5 — Error Handling

## Completed

- Missing configuration detection
- Missing batch detection
- Missing dirty folder detection
- Continue processing remaining batches
- CLI failure logging

Status

✅ Complete

---

# Phase 6 — Integration

## Planned

Integrate into the complete validation pipeline.

```
Dirty Folder

↓

P21_Run_Auto

↓

Kwalify_Run_Auto

↓

K_P21_Comparison
```

Status

⏳ Planned

---

# Phase 7 — Future Enhancements

## Planned

### Automatic Pinnacle21 Detection

Automatically locate the installed Pinnacle21 Community version instead of using fixed paths.

---

### Parallel Batch Execution

Execute independent studies simultaneously to reduce total processing time.

---

### Dashboard

Generate an execution dashboard summarizing

- Total studies
- Reports generated
- Processing time
- Validation statistics

---

### Master Automation

Execute the complete workflow from a single entry point.

```
Study Queue

↓

P21 Validation

↓

Kwalify Validation

↓

Benchmark Comparison

↓

Archive Results

↓

Execution Summary
```

---

# Current Status

| Module | Status |
|---------|--------|
| Configuration | ✅ |
| Batch Manager | ✅ |
| Validator | ✅ |
| Logging | ✅ |
| Timer | ✅ |
| Error Handling | ✅ |
| Multi Batch Support | ✅ |
| Documentation | ✅ |
| Pipeline Integration | ⏳ |

---

# Version

Current Version

**v1.0**

Project Status

**Production Ready**

The project is stable for standalone execution and ready to be integrated into the complete automation pipeline.