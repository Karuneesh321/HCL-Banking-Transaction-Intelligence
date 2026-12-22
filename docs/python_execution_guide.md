# Python Execution Guide

**Project:** Banking Transaction Intelligence  
**Contributor:** Deekshith R  
**Date:** 22 December 2026  
**Module:** Python ETL and Suspicious Activity Detection

## 1. Prerequisites

- Python 3
- Git
- Visual Studio Code or another code editor
- Internet connection for initial dependency installation
- Access to the GitHub repository

## 2. Clone the Repository

    git clone https://github.com/Karuneesh321/HCL-Banking-Transaction-Intelligence.git

    cd HCL-Banking-Transaction-Intelligence

## 3. Switch to the Python Feature Branch

    git fetch origin

    git switch feature/python-etl-detection

    git pull --ff-only origin feature/python-etl-detection

Verify the current branch:

    git branch --show-current

Expected branch:

    feature/python-etl-detection

## 4. Configure the Python Environment

### macOS and Linux

    python3 -m venv venv

    source venv/bin/activate

### Windows PowerShell

    python -m venv venv

    .\venv\Scripts\Activate.ps1

### Install Dependencies

    python -m pip install -r requirements.txt

Verify the environment:

    python --version

    python -m pip list

    python -c "import pandas; print(pandas.__version__)"

## 5. Execution Sequence

Execute all Python commands from the repository root.

### Step 1 - Generate Synthetic Datasets

    python src/etl/generate_data.py

Expected raw dataset counts:

| Dataset | Records |
|---|---:|
| Customers.csv | 1000 |
| Branches.csv | 20 |
| Accounts.csv | 1200 |
| Transactions.csv | 30000 |
| Total | 32220 |

Output directory:

    data/raw/

The generator uses a fixed random seed of 42.

Running the generator replaces the existing synthetic
raw datasets. Do not run it against a directory
containing manually modified or external raw data
without first preserving those files.

### Step 2 - Explore Raw Datasets

    python src/etl/load_data.py

Expected operations:

- Dataset loading
- Schema validation
- Column inspection
- Record count inspection
- Missing value identification
- Duplicate record identification

### Step 3 - Execute the ETL Pipeline

    python src/etl/pipeline.py

Expected results for the original synthetic dataset:

| Metric | Expected Value |
|---|---:|
| Raw records | 32220 |
| Valid records | 31771 |
| Invalid records | 394 |
| Incomplete records | 55 |
| Rejected records | 449 |
| Data quality issues | 494 |
| Acceptance rate | 98.61% |

Cleaned datasets:

    data/cleaned/Customers.csv
    data/cleaned/Branches.csv
    data/cleaned/Accounts.csv
    data/cleaned/Transactions.csv

ETL reports:

    data/reports/data_quality_report.csv
    data/reports/processing_summary.csv
    data/reports/quarantined_records.csv
    data/reports/etl_execution_summary.txt
    data/reports/etl_execution.log

### Step 4 - Execute Suspicious Activity Detection

    python src/detection/detection_rules.py

Expected rule-level alerts:

| Rule | Alerts |
|---|---:|
| R01 | 1 |
| R02 | 1 |
| R03 | 15 |
| R04 | 1 |
| R05 | 1 |
| R06 | 1 |
| R07 | 188 |
| Total | 208 |

Expected controlled scenario validation:

    7 of 7 scenarios passed

### Step 5 - Execute Risk Scoring

    python src/detection/risk_scoring.py

This module executes the detection rules,
aggregates transaction-level risk scores,
classifies risk and exports investigation reports.

Generated reports:

    data/reports/suspicious_activity_alerts.csv
    data/reports/transaction_risk_scores.csv
    data/reports/suspicious_transactions.csv
    data/reports/account_risk_summary.csv
    data/reports/rule_detection_summary.csv
    data/reports/detection_test_results.csv
    data/reports/detection_execution_summary.txt

## 6. Complete Pipeline Execution

For macOS, Linux or a compatible shell:

    python src/etl/generate_data.py && \
    python src/etl/load_data.py && \
    python src/etl/pipeline.py && \
    python src/detection/risk_scoring.py

The chained commands stop if an earlier command fails.

The standalone detection_rules.py execution is optional
because risk_scoring.py already executes the rules.

## 7. Output Verification

For macOS and Linux:

    ls -lh data/raw/
    ls -lh data/cleaned/
    ls -lh data/reports/

Verify ETL results:

    cat data/reports/processing_summary.csv

    cat data/reports/etl_execution_summary.txt

Verify detection results:

    cat data/reports/rule_detection_summary.csv

    cat data/reports/detection_test_results.csv

    cat data/reports/detection_execution_summary.txt

## 8. Expected Deliverables

| Deliverable | Count |
|---|---:|
| Python implementation scripts | 6 |
| Raw CSV datasets | 4 |
| Cleaned CSV datasets | 4 |
| ETL reports and logs | 5 |
| Detection reports | 7 |
| Total generated reports and logs | 12 |

## 9. Team Integration

### MySQL Database Integration

Use the four validated CSV files available in:

    data/cleaned/

Expected database record counts:

| Table | Records |
|---|---:|
| Customers | 1000 |
| Branches | 20 |
| Accounts | 1190 |
| Transactions | 29561 |

Recommended import order:

1. Customers
2. Branches
3. Accounts
4. Transactions

This order respects foreign key dependencies.

### SQL Investigation and Detection

Use the same detection thresholds and chronological
rule definitions documented in:

    docs/detection_documentation.md

Python and SQL detection consistency must be
verified before final submission.

### Power BI Dashboard

Recommended sources:

    data/cleaned/Customers.csv
    data/cleaned/Branches.csv
    data/cleaned/Accounts.csv
    data/cleaned/Transactions.csv
    data/reports/transaction_risk_scores.csv
    data/reports/suspicious_activity_alerts.csv
    data/reports/account_risk_summary.csv
    data/reports/rule_detection_summary.csv

Use transaction_risk_scores.csv for transaction-level
risk analysis and distinct suspicious transaction counts.

Use suspicious_activity_alerts.csv for rule-level analysis.

Avoid double counting transactions that trigger
multiple detection rules.

## 10. Troubleshooting

### Python Command Not Found

Activate the virtual environment:

    source venv/bin/activate

On Windows, use the activation command in Section 4.

### Pandas Module Not Found

    python -m pip install -r requirements.txt

### Raw Dataset Not Found

Verify that the terminal is at the repository root.

Execute:

    python src/etl/generate_data.py

### Cleaned Dataset Not Found

Execute the ETL pipeline before running detection:

    python src/etl/pipeline.py

### Schema Validation Failure

Verify that raw dataset filenames and column names
match the documented schema.

Do not bypass schema validation to force execution.

### Unexpected Record Counts

Review:

    data/reports/processing_summary.csv

    data/reports/data_quality_report.csv

    data/reports/quarantined_records.csv

### Unexpected Detection Results

Verify the input datasets, rule thresholds,
transaction ordering and account references.

Review:

    data/reports/rule_detection_summary.csv

    data/reports/detection_test_results.csv

### Execution Interrupted

Inspect the execution log and resolve the error
before rerunning the affected stage.

Individual CSV exports use temporary-file replacement,
but the complete pipeline is not a single atomic
transaction.

After an interrupted run, rerun the affected pipeline
and verify all output counts before downstream use.

Formal recovery testing remains pending.

## 11. GitHub Contribution Guidelines

- Work on the assigned feature branch.
- Do not commit directly to main.
- Avoid modifying unrelated team files.
- Do not commit the virtual environment.
- Review changes before committing.
- Submit changes through a pull request.

Useful verification commands:

    git status

    git diff

    git log --oneline -5

Execution summaries may contain changing timestamps.
Review generated report changes before committing.

## 12. Reopening the Project

For an existing macOS or Linux installation:

    cd ~/HCL-Banking-Transaction-Intelligence

    source venv/bin/activate

    git branch --show-current

The virtual environment does not need to be recreated
each time the project is reopened.

## 13. Execution Status

- Dataset generation: Successfully executed
- ETL pipeline: Successfully executed
- Detection rules: Successfully executed
- Risk scoring: Successfully executed
- Controlled scenario validation: 7 of 7 passed
- Formal automated testing: Pending
- Reproducibility testing: Pending
- Failure recovery testing: Pending
- Team integration verification: Pending

The expected results in this guide refer to the
original generated synthetic dataset and current
implementation. Modified datasets or thresholds
may produce different results.

