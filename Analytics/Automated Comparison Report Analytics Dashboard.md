Automated Comparison Report Analytics Dashboard

Detailed Project Plan

Project Type: Python-based Analytics AutomationPrimary Output:
Interactive HTML Analytics DashboardInput: Comparison Excel
ReportsExecution: python main.pyPrimary Analytical Dimension:
StatusAnalytics Levels: Batch-wise, Rule-wise, Domain-wise, Status-wise,
Issue Resolution

1\. Project Overview

The purpose of this project is to automate the analysis and reporting of
multiple Comparison Excel reports generated from the P21 and Kwalify
comparison process.

Currently, multiple Comparison Excel files are generated for different
batches and runs. Reviewing these files individually makes it difficult
to obtain an overall view of:

Batch performance

Rule performance

Status distribution

Failed rules

Warning conditions

Rule update status

Domain-level issues

Repeated rule issues across batches

Pending rule updates

The proposed solution will consolidate all Comparison reports
automatically and generate a single interactive HTML analytics
dashboard.

The solution will follow a file-driven architecture.

Users will only need to place new Comparison files in:

data/input/

and execute:

python main.py

The application will automatically discover the available files, process
them, calculate analytics, and regenerate the dashboard.

2\. Project Objective

2.1 Primary Objective

To develop an automated, scalable, and interactive analytics solution
that consolidates multiple Comparison Excel reports and provides
status-driven batch-wise, rule-wise, domain-wise, and issue-resolution
analytics through an HTML dashboard.

2.2 Secondary Objectives

The solution will:

Eliminate manual consolidation of Comparison reports.

Automatically detect newly added Comparison files.

Use the Status column as the primary analytical dimension.

Provide batch-level comparison analytics.

Provide rule-level comparison analytics.

Provide domain-level analytics.

Track failed and warning conditions.

Track identified, updated, and pending rule issues.

Provide interactive filtering and drill-down.

Generate a shareable HTML dashboard.

Handle invalid or incomplete input files gracefully.

Provide execution logs for traceability.

Support future growth from 35 files to hundreds of files without
redesigning the solution.

3\. Current Situation

The current process involves multiple Comparison reports such as:

Comparison_B01_Run1.xlsx

Comparison_B02_Run1.xlsx

Comparison_B03_Run3.xlsx

Comparison_B04_Run1.xlsx

\...

Comparison_B35_Run1.xlsx

Each file contains comparison results.

The major analytical information is contained in the Status column.

The current challenge is that users need to inspect multiple files
individually to understand the overall result.

This project will convert those individual reports into a consolidated
analytical view.

4\. Proposed Solution

The proposed solution will follow this process:

Comparison Excel Files

\|

v

File Discovery

\|

v

File Validation

\|

v

Excel Data Extraction

\|

v

Data Consolidation

\|

v

Status Classification

\|

+\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--+

\| \|

v v

Batch Analytics Rule Analytics

\| \|

+\-\-\-\-\-\-\--+\-\-\-\-\-\--+

\|

v

Domain Analytics

\|

v

Issue Resolution Analytics

\|

v

Interactive Dashboard

\|

v

analytics_dashboard.html

5\. Input Scope

The application will read Comparison Excel files from:

data/

└── input/

Example:

data/

└── input/

├── Comparison_B01_Run1.xlsx

├── Comparison_B02_Run1.xlsx

├── Comparison_B03_Run3.xlsx

├── Comparison_B04_Run1.xlsx

├── \...

└── Comparison_B35_Run1.xlsx

5.1 Automatic File Discovery

File names will not be hardcoded.

The application will discover files using a configurable pattern such
as:

Comparison\_\*.xlsx

Therefore, if the following file is added:

Comparison_B36_Run1.xlsx

the application will automatically include it during the next execution.

No source-code modification will be required.

6\. Status Definitions

The Status column is the core business information for this dashboard.

The application must support the following statuses.

  Status                     Business Interpretation
  -------------------------- ----------------------------------------------------------------------------------------------------------
  Pass                       All categories match
  Pass (Warning)             Present in both P21 and Kwalify, affected records match, but one or more additional data elements do not
  Fail                       Rule not present in either one of the tools or affected records mismatch
  Updated                    Issue identified and the rule has been updated
  Update Noted               Issue identified but the rule is yet to be updated
  Pass Record Count Higher   Affected records are different but the results are correct
  Pass Present in Metadata   Rule violates in Metadata in Kwalify but in the respective domain in P21
  Pass Present in Domain     Rule violates in the respective domain in P21 but Metadata in Kwalify

These values should be treated as business-defined statuses and must not
be arbitrarily converted into simple Pass/Fail values.

7\. Status Classification

For management-level analytics, exact statuses can additionally be
grouped into analytical categories.

7.1 Successful Comparison

Pass

Pass (Warning)

Pass Record Count Higher

Pass Present in Metadata

Pass Present in Domain

7.2 Rule Maintenance

Updated

Update Noted

7.3 Failed Comparison

Fail

The dashboard should retain the original status while allowing users to
view the higher-level category.

8\. Data Processing Plan

Phase 1 -- File Discovery

Responsibilities:

Identify all Excel files.

Apply filename pattern.

Ignore unrelated files.

Count discovered files.

Extract batch/run information from filenames where applicable.

Example:

Files discovered: 35

Phase 2 -- File Validation

Each file should be validated before processing.

Validation should include:

File exists.

File is readable.

Required worksheet exists.

Required columns exist.

File is not empty.

Status column exists.

Required identifiers are available.

Invalid files should not stop the complete execution.

Example:

B01 Valid

B02 Valid

B03 Valid

B04 Invalid - Status column missing

B05 Valid

9\. Data Extraction

The application will extract relevant fields from each Comparison
report.

The exact fields should be finalized after profiling all 35 files, but
the core analytical fields are expected to include:

Batch

Run

Domain

Rule ID

Status

Additional comparison fields should also be retained for detailed
analysis.

For example:

Expected Variable

P21 Variable

Kwalify Variable

Expected Message

P21 Message

Kwalify Message

Affected Record Information

Mismatch Information

Severity

The detailed columns should remain available in the consolidated dataset
even if they are not displayed in the main dashboard.

10\. Master Dataset

All valid Comparison reports will be consolidated into a common
analytical dataset.

Conceptually:

Batch \| Run \| Domain \| Rule ID \| Status \| \...

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

B01 \| Run1 \| DM \| SD0001 \| Pass

B01 \| Run1 \| DM \| SD0002 \| Fail

B02 \| Run1 \| AE \| SD0001 \| Pass

B02 \| Run1 \| AE \| SD0002 \| Pass (Warning)

B03 \| Run3 \| DM \| SD0002 \| Updated

This master dataset becomes the single source for all dashboard
calculations.

11\. Batch-wise Analytics

The Batch Analytics module will aggregate results by:

Batch

Metrics

For each batch:

Total comparison records

Total rules

Pass count

Pass Warning count

Fail count

Updated count

Update Noted count

Pass Record Count Higher

Pass Present in Metadata

Pass Present in Domain

Successful comparison count

Failed comparison count

Pending update count

Example

  Batch   Pass   Warning   Fail   Updated   Pending
  ------- ------ --------- ------ --------- ---------
  B01     100    2         1      1         0
  B02     95     5         3      2         1
  B03     90     8         5      3         2

12\. Rule-wise Analytics

The Rule Analytics module will aggregate by:

Rule ID

For every rule, calculate:

Number of batches evaluated

Total occurrences

Pass count

Warning count

Fail count

Updated count

Update Noted count

Other Pass variants

Failure rate

Warning rate

Update rate

Example:

  Rule     Pass   Warning   Fail   Updated   Pending
  -------- ------ --------- ------ --------- ---------
  SD0001   35     0         0      0         0
  SD0002   25     3         2      3         2
  SD0003   30     2         1      1         1

13\. Rule × Batch Analysis

A cross-analysis will show how individual rules behave across batches.

Example:

B01 B02 B03 B04

SD0001 Pass Pass Pass Pass

SD0002 Pass Warning Fail Updated

SD0003 Pass Pass Warning Pass

This will help identify rules that repeatedly generate issues.

14\. Domain-wise Analytics

The dashboard will aggregate results by SDTM domain.

Example:

DM

AE

LB

MH

CM

VS

\...

Metrics:

Total records

Pass

Pass Warning

Fail

Updated

Update Noted

Other Pass statuses

Example:

  Domain   Pass   Warning   Fail   Updated   Pending
  -------- ------ --------- ------ --------- ---------
  DM       150    3         2      1         0
  AE       120    15        8      4         3
  LB       180    4         2      2         1

15\. Status Analytics

The Status Analytics section will provide an exact breakdown.

Example:

Pass 3,200

Pass (Warning) 180

Pass Record Count Higher 120

Pass Present in Metadata 80

Pass Present in Domain 70

Fail 120

Updated 100

Update Noted 80

Charts:

Donut chart

Bar chart

Stacked bar chart

Status trend

Status distribution by batch

16\. Issue Resolution Analytics

Updated and Update Noted should be treated as action-oriented statuses.

The dashboard should display:

Issues Identified

\|

+\-\-\-\-\-- Updated

\|

+\-\-\-\-\-- Update Noted

Example:

Issues Identified 180

Updated 100

Update Noted 80

Resolution Rate

Resolution Rate =

Updated / (Updated + Update Noted) × 100

This provides a measurable view of rule-maintenance progress.

17\. Dashboard Design

The dashboard should contain the following major sections.

Tab 1 -- Overview

Contains:

Total files

Total batches

Total rules

Total records

Overall status distribution

Successful comparison count

Failed comparison count

Updated count

Pending update count

Tab 2 -- Batch Analytics

Contains:

Batch KPI

Batch status distribution

Batch comparison chart

Batch ranking

Batch × Status table

Batch drill-down

Tab 3 -- Rule Analytics

Contains:

Rule KPI

Rule status distribution

Top failed rules

Top warning rules

Rule × Batch matrix

Rule drill-down

Tab 4 -- Domain Analytics

Contains:

Domain distribution

Domain × Status

Domain × Batch

Domain failure analysis

Tab 5 -- Status Analytics

Contains:

Exact status distribution

Status by batch

Status by rule

Status by domain

Status trend

Tab 6 -- Issue Resolution

Contains:

Updated

Update Noted

Resolution Rate

Pending rule updates

Batch-wise pending updates

Rule-wise pending updates

Tab 7 -- Detailed Report

Contains the consolidated detailed data.

Features:

Search

Filter

Sort

Pagination

Export

18\. Interactive Filters

Global filters should include:

Batch \[All\]

Run \[All\]

Rule ID \[All\]

Domain \[All\]

Status \[All\]

The selected filters should affect relevant dashboard visualizations.

Example:

Status = Fail

\+

Batch = B03

\+

Domain = DM

will display only matching results.

19\. Drill-down Design

The dashboard should support progressive drill-down.

Overview

\|

v

Status

\|

v

Batch

\|

v

Rule

\|

v

Detailed Record

Example:

Fail

↓

B03

↓

SD0002

↓

Detailed comparison result

20\. Visualization Plan

Recommended visualizations:

  Requirement          Visualization
  -------------------- ----------------------
  Overall status       Donut chart
  Batch comparison     Bar chart
  Rule comparison      Horizontal bar chart
  Status by batch      Stacked bar
  Rule × Batch         Heatmap
  Domain status        Stacked bar
  Status trend         Line chart
  Updated vs Pending   Donut/bar
  Detailed data        Interactive table

21\. Technology Stack

Recommended implementation:

Programming

Python

Data Processing

pandas

openpyxl

Visualization

Plotly

Dashboard

Depending on the final delivery requirement:

Plotly Dash

or a static HTML generation approach using Plotly.

For your requirement of an interactive standalone HTML, the final
architecture should be selected carefully so the generated HTML can be
opened independently without requiring the Python application to remain
running.

22\. Recommended Project Structure

comparison_analytics/

│

├── data/

│ └── input/

│ ├── Comparison_B01_Run1.xlsx

│ ├── Comparison_B02_Run1.xlsx

│ └── \...

│

├── output/

│ ├── analytics_dashboard.html

│ └── consolidated_data.xlsx

│

├── logs/

│ └── dashboard.log

│

├── src/

│ ├── \_\_init\_\_.py

│ ├── config.py

│ ├── file_discovery.py

│ ├── excel_reader.py

│ ├── validator.py

│ ├── transformer.py

│ ├── status_analyzer.py

│ ├── batch_analyzer.py

│ ├── rule_analyzer.py

│ ├── domain_analyzer.py

│ ├── resolution_analyzer.py

│ ├── chart_builder.py

│ ├── dashboard_builder.py

│ └── logger.py

│

├── tests/

│ ├── conftest.py

│ ├── test_file_discovery.py

│ ├── test_excel_reader.py

│ ├── test_validator.py

│ ├── test_transformer.py

│ ├── test_status_analyzer.py

│ ├── test_batch_analyzer.py

│ ├── test_rule_analyzer.py

│ ├── test_domain_analyzer.py

│ └── test_dashboard_builder.py

│

├── main.py

├── requirements.txt

└── README.md

23\. Module Responsibilities

file_discovery.py

Responsible for:

Discovering files

Filtering supported filenames

Extracting batch/run metadata

Handling duplicate files

excel_reader.py

Responsible for:

Opening Excel files

Reading required sheets

Reading required columns

Returning structured DataFrames

validator.py

Responsible for:

Schema validation

Required column validation

Status validation

Empty data validation

File-level validation

transformer.py

Responsible for:

Standardizing column names

Cleaning data

Normalizing Status values

Adding Batch and Run metadata

Creating the master dataset

status_analyzer.py

Responsible for:

Status counts

Status percentages

Status categories

Status distribution

batch_analyzer.py

Responsible for:

Batch-level aggregation

Batch KPIs

Batch ranking

Batch × Status analytics

rule_analyzer.py

Responsible for:

Rule-level aggregation

Rule failure analysis

Rule × Batch analysis

Top problematic rules

domain_analyzer.py

Responsible for:

Domain-level aggregation

Domain status analysis

Domain × Batch analysis

resolution_analyzer.py

Responsible for:

Updated count

Update Noted count

Resolution rate

Pending update analysis

chart_builder.py

Responsible for:

Plotly charts

Heatmaps

Bar charts

Donut charts

Trend charts

dashboard_builder.py

Responsible for:

Dashboard layout

Filters

Tables

Charts

HTML generation

24\. Execution Flow

The user experience should be extremely simple.

Step 1

Place Comparison reports:

data/input/

Step 2

Run:

python main.py

Step 3

Application performs:

Discover

↓

Validate

↓

Read

↓

Consolidate

↓

Analyze

↓

Generate

Step 4

Output:

output/analytics_dashboard.html

25\. New File Automation

This is a key acceptance criterion.

Suppose the existing directory contains:

B01 → B35

Add:

Comparison_B36_Run1.xlsx

Run:

python main.py

The application should automatically report:

Files discovered: 36

Files processed: 36

Batches analyzed: 36

The dashboard should now include B36.

No code modification.

26\. Error Handling

The application must not terminate completely because of one bad file.

Example:

INFO - Discovered 36 files

INFO - B01 processed successfully

INFO - B02 processed successfully

WARNING - B03 missing required column: Status

INFO - B04 processed successfully

INFO - Valid files: 35

WARNING - Skipped files: 1

INFO - Dashboard generated successfully

27\. Logging Requirements

Logging should capture:

Information

Files discovered

Files processed

Records processed

Dashboard generated

Warning

Missing columns

Invalid status

Skipped files

Duplicate records

Error

Excel read failure

Unexpected exception

Dashboard generation failure

Logs should be stored under:

logs/

28\. Testing Strategy

The project should include automated unit and integration tests.

Unit Testing

Test:

File discovery

Filename parsing

Excel reading

Schema validation

Status normalization

Batch aggregation

Rule aggregation

Domain aggregation

Resolution calculation

Chart generation

Negative Tests

Examples:

Missing input folder

Empty input folder

Invalid Excel file

Missing worksheet

Missing Status column

Missing Rule ID

Missing Batch

Invalid Status

Empty DataFrame

Duplicate data

Integration Testing

Test the complete workflow:

Input Excel files

↓

main.py

↓

Master dataset

↓

Analytics

↓

HTML dashboard

29\. Test Coverage Target

The implementation should target:

100% line coverage

100% branch coverage where practical

Tests should follow:

Arrange

Act

Assert

and cover:

Happy paths

Negative paths

Exceptions

Boundary conditions

Empty data

Multiple files

Multiple batches

Multiple runs

All defined statuses

30\. Performance Considerations

The solution should be designed so that adding more files does not
require architectural changes.

Initial target:

35--50 files

Future target:

100+

The implementation should:

Avoid repeatedly reading the same file.

Consolidate data efficiently.

Use vectorized pandas operations.

Avoid unnecessary loops over individual records.

Separate data processing from visualization.

Avoid excessive dashboard calculations at rendering time.

31\. Configuration

Configuration should be centralized.

Example:

INPUT_DIR

OUTPUT_DIR

LOG_DIR

FILE_PATTERN

REQUIRED_SHEETS

REQUIRED_COLUMNS

OUTPUT_FILENAME

Avoid hardcoding paths throughout the application.

32\. Security and Data Integrity

The application should:

Read original reports without modifying them.

Generate outputs separately.

Preserve source information.

Record the source filename for each consolidated record.

Avoid overwriting input files.

Provide reproducible output based on the current input directory.

A useful additional field is:

Source File

Example:

Comparison_B03_Run3.xlsx

This allows every dashboard result to be traced back to its source
report.

33\. Traceability

Every analytical record should ideally retain:

Source File

Batch

Run

Domain

Rule ID

Status

This enables:

Dashboard result

↓

Batch

↓

Rule

↓

Source Excel file

This is particularly important for validation-related reporting.

34\. Deliverables

The project will deliver:

Application

main.py

Source modules

src/

Test suite

tests/

Dashboard

output/analytics_dashboard.html

Consolidated dataset

output/consolidated_data.xlsx

Logs

logs/dashboard.log

Documentation

README.md

Project Plan

Technical Design

Test Report

User Guide

35\. Development Phases

Phase 1 -- Requirement & Data Profiling

Activities:

Analyze all sample Comparison files.

Identify common worksheets.

Identify common columns.

Confirm Status values.

Identify Batch/Run naming conventions.

Identify differences between reports.

Deliverable: Data profiling document.

Phase 2 -- Input Processing

Activities:

Implement file discovery.

Implement filename parsing.

Implement Excel reader.

Implement schema validation.

Implement logging.

Deliverable: Reliable input-processing layer.

Phase 3 -- Data Consolidation

Activities:

Normalize column names.

Normalize data types.

Add Batch/Run/Source File.

Combine reports.

Handle invalid files.

Deliverable: Master dataset.

Phase 4 -- Analytics Engine

Implement:

Status analytics

Batch analytics

Rule analytics

Domain analytics

Issue resolution analytics

Rule × Batch analytics

Deliverable: Tested analytics modules.

Phase 5 -- Dashboard

Implement:

Overview

Batch page

Rule page

Domain page

Status page

Resolution page

Detailed report

Filters

Drill-down

Charts

Deliverable: Interactive dashboard.

Phase 6 -- Automation

Integrate everything into:

python main.py

The complete pipeline should execute automatically.

Phase 7 -- Testing

Perform:

Unit testing

Integration testing

Regression testing

Data validation

Dashboard validation

New-file testing

Error-handling testing

Phase 8 -- Finalization

Activities:

Performance optimization

Documentation

User guide

Code cleanup

Final test report

Demo preparation

36\. Suggested Milestone Plan

  Milestone   Deliverable
  ----------- ---------------------------------------------
  M1          Requirements and data profiling completed
  M2          Automated file discovery completed
  M3          Excel extraction and validation completed
  M4          Master dataset generation completed
  M5          Status analytics completed
  M6          Batch analytics completed
  M7          Rule analytics completed
  M8          Domain and resolution analytics completed
  M9          Interactive dashboard completed
  M10         End-to-end automation completed
  M11         Unit/integration testing completed
  M12         Final dashboard and documentation completed

37\. Acceptance Criteria

The project will be considered complete when:

The application discovers all Comparison Excel files automatically.

No input filenames are hardcoded.

New files are automatically included.

Required data is extracted successfully.

Status values are correctly interpreted.

Batch-wise analytics are available.

Rule-wise analytics are available.

Domain-wise analytics are available.

Status-wise analytics are available.

Updated and Update Noted analytics are available.

Interactive filters work correctly.

Drill-down works correctly.

Detailed results can be searched.

Invalid files are handled gracefully.

Processing is logged.

Dashboard is generated automatically.

Original Excel files remain unchanged.

Running main.py produces the complete dashboard.

Adding a new Comparison file requires no code modification.

Automated tests pass successfully.

38\. Example End-to-End Scenario

Initial state

data/input/

B01

B02

B03

\...

B35

Run:

python main.py

Output:

35 files processed

35 batches analyzed

Dashboard generated:

output/analytics_dashboard.html

New report arrives

Comparison_B36_Run1.xlsx

Copy it to:

data/input/

Run:

python main.py

Output:

36 files discovered

36 files processed

36 batches analyzed

Dashboard regenerated successfully.

The dashboard now automatically contains B36 in:

Overview

Batch Analytics

Rule Analytics

Domain Analytics

Status Analytics

Heatmap

Detailed Report

No manual changes are required.

39\. Future Enhancements

The following can be considered future scope after the first version:

Phase 2 Enhancements

Historical dashboard snapshots

Comparison between runs

Automated email distribution

Scheduled dashboard generation

PDF report generation

Excel summary generation

Trend analysis across execution dates

Rule stability score

Batch health score

Automatic anomaly detection

Dashboard deployment to internal server

Database-backed historical storage

Role-based dashboard access

These should not be required for the initial MVP.

40\. MVP Definition

The minimum viable version should include:

✓ Automatic file discovery

✓ Excel reading

✓ Data validation

✓ Data consolidation

✓ Status analytics

✓ Batch analytics

✓ Rule analytics

✓ Domain analytics

✓ Updated vs Update Noted

✓ Interactive filters

✓ Detailed report

✓ HTML dashboard

✓ Logging

✓ Automated tests

✓ New-file support

41\. Final Architecture

The final solution can be summarized as:

INPUT

│

▼

data/input/\*.xlsx

│

▼

File Discovery

│

▼

Excel Validation

│

▼

Data Extraction

│

▼

Master Data Layer

│

┌────────┼────────┐

│ │ │

▼ ▼ ▼

Status Batch Rule

Analytics Analytics Analytics

│ │ │

└────────┼────────┘

│

▼

Domain Analytics

│

▼

Resolution Analytics

│

▼

Dashboard Engine

│

▼

analytics_dashboard.html

42\. Success Definition

The project will be successful if a user can perform the following
without technical intervention:

1\. Receive a new Comparison report

↓

2\. Place it in data/input/

↓

3\. Run python main.py

↓

4\. Open analytics_dashboard.html

↓

5\. Select Batch / Rule / Status / Domain

↓

6\. Identify the issue

↓

7\. Drill down to the detailed comparison result

Final project statement

The proposed solution will transform the current manual review of
multiple Comparison Excel reports into a fully automated, status-driven
analytics pipeline. By simply adding new Comparison files to the input
directory and executing main.py, users will receive an updated
interactive HTML dashboard containing consolidated batch-wise,
rule-wise, domain-wise, status-wise, and rule-resolution analytics. The
solution will be modular, testable, scalable, traceable, and designed to
accommodate future Comparison reports without requiring source-code
changes.
