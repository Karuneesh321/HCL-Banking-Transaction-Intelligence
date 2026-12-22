# Python ETL Technical Documentation

**Project:** Banking Transaction Intelligence  
**Contributor:** Deekshith R  
**Date:** 22 December 2026  
**Mission:** Mission 1 - Data Processing and Validation

## 1. Objective

Develop an automated Python ETL pipeline to transform
raw banking datasets into standardized, validated and
analysis-ready datasets for MySQL integration,
suspicious activity detection and dashboard reporting.

## 2. Technology Stack

- Python
- Pandas
- CSV
- Pathlib
- Python Logging
- Git and GitHub
- Visual Studio Code

## 3. ETL Architecture

```mermaid
flowchart TD
    A[Raw Banking Datasets] --> B[Data Extraction]
    B --> C[Schema Validation]
    C --> D[Data Cleaning]
    D --> E[Data Standardization]
    E --> F[Business Rule Validation]
    F --> G[Record Classification]
    G --> H[Valid Records]
    G --> I[Invalid Records]
    G --> J[Incomplete Records]
    H --> K[Cleaned CSV Datasets]
    I --> L[Quarantined Records]
    J --> L
    G --> M[Data Quality Reports]
    K --> N[MySQL Integration]
    K --> O[Detection Engine]
```

## 4. Python Module Responsibilities

| Module | Responsibility |
|---|---|
| generate_data.py | Synthetic banking dataset generation |
| load_data.py | Dataset extraction, exploration and schema validation |
| clean_data.py | Cleaning, standardization and business rule validation |
| pipeline.py | ETL orchestration, reconciliation, logging and export |

## 5. Extract Phase

The extraction module reads four raw CSV datasets:

- Customers.csv
- Branches.csv
- Accounts.csv
- Transactions.csv

Extraction operations include:

- File loading using Pandas.
- Required column validation.
- Unexpected column detection.
- Column order standardization.
- Dataset dimension inspection.
- Missing value identification.
- Exact duplicate identification.
- Duplicate primary key identification.

Data is initially loaded as strings to preserve identifiers
and phone numbers containing leading zeros.

## 6. Transform Phase

### 6.1 Data Cleaning

- Remove unnecessary leading and trailing whitespace.
- Convert blank values into missing values.
- Remove redundant exact duplicate records.
- Quarantine conflicting primary key records.
- Identify missing mandatory attributes.
- Validate numerical values.
- Preserve original raw datasets.

### 6.2 Data Standardization

| Attribute | Standard Format |
|---|---|
| Date | YYYY-MM-DD |
| Time | HH:MM:SS |
| Transaction amount | Numeric |
| Available balance | Numeric |
| Account type | Savings or Current |
| Account status | Active, Inactive or Blocked |
| Transaction type | Credit or Debit |
| Transaction mode | UPI, ATM, NEFT, IMPS or Card |
| Transaction status | Success, Failed or Pending |

Alternative supported date and time formats are converted
into consistent formats.

### 6.3 Business Rule Validation

| Validation | Rule |
|---|---|
| Customer identifier | Required and unique |
| Branch identifier | Required and unique |
| Account identifier | Required and unique |
| Transaction identifier | Required and unique |
| Customer reference | Must exist in valid Customers data |
| Branch reference | Must exist in valid Branches data |
| Account reference | Must exist in valid Accounts data |
| Transaction amount | Must be finite and greater than zero |
| Available balance | Must be finite and non-negative |
| Transaction date | Must not precede account opening date |
| Categorical attributes | Must belong to supported categories |

Branch names are corrected using valid branch identifiers.

Failed and pending transactions are retained when otherwise
valid because they are relevant to suspicious activity
investigations.

Transactions involving inactive or blocked accounts are
also retained for detection and investigation.

Negative transaction amounts are quarantined pending
verification of refund or reversal semantics.

## 7. Record Classification

### Valid Records

Records satisfying mandatory schema, data type,
referential integrity and business rule requirements.

### Invalid Records

Records containing invalid references, conflicting
identifiers, unsupported categories, invalid numerical
values or other business rule violations.

Redundant duplicate records are included in invalid counts.

### Incomplete Records

Records missing mandatory information without a
higher-priority invalid classification.

Invalid and incomplete records are quarantined rather
than silently discarded.

## 8. Load and Export Phase

The ETL pipeline exports validated datasets to:

    data/cleaned/Customers.csv
    data/cleaned/Branches.csv
    data/cleaned/Accounts.csv
    data/cleaned/Transactions.csv

The cleaned datasets serve as inputs for:

- MySQL database integration.
- Python suspicious activity detection.
- SQL investigations.
- Dashboard development.

Direct MySQL loading is handled separately by the
database integration module.

## 9. ETL Execution Results

| Dataset | Raw | Valid | Invalid | Incomplete | Rejected |
|---|---:|---:|---:|---:|---:|
| Customers | 1000 | 1000 | 0 | 0 | 0 |
| Branches | 20 | 20 | 0 | 0 | 0 |
| Accounts | 1200 | 1190 | 5 | 5 | 10 |
| Transactions | 30000 | 29561 | 389 | 50 | 439 |
| Total | 32220 | 31771 | 394 | 55 | 449 |

### Key Performance Indicators

- Total input records: 32,220
- Total accepted records: 31,771
- Total rejected records: 449
- Invalid records: 394
- Incomplete records: 55
- Exact duplicate transaction records: 50
- Recorded data quality issues: 494
- Record acceptance rate: 98.61%
- Record rejection rate: 1.39%

The duplicate count is included in the invalid record
count and must not be added again.

The quality issue count can exceed the rejected record
count because a record may have multiple issues or
may be successfully corrected.

## 10. Record Reconciliation

    Raw Records = Valid Records + Rejected Records

    32,220 = 31,771 + 449

    Rejected Records = Invalid Records + Incomplete Records

    449 = 394 + 55

Record reconciliation confirms that all input records
are accounted for in the processing summary.

## 11. Generated Reports

| Report | Purpose |
|---|---|
| data_quality_report.csv | Detailed data quality issues and corrective actions |
| processing_summary.csv | Dataset-level record reconciliation |
| quarantined_records.csv | Invalid and incomplete records |
| etl_execution_summary.txt | Human-readable execution summary |
| etl_execution.log | Pipeline execution and processing logs |

Reports are stored in:

    data/reports/

## 12. Data Quality Audit

The data quality report contains:

- dataset
- record_id
- column
- original_value
- issue
- action

Quarantined records include dataset identification,
record identifiers, classification and rejection reasons.

This provides traceability for investigation and
subsequent data correction.

## 13. Error Handling and Integrity

The pipeline performs checks for:

- Required schema compliance.
- Missing primary keys.
- Duplicate primary keys.
- Invalid foreign key references.
- Non-positive transaction amounts.
- Record count reconciliation.

Temporary-file replacement is used when exporting
individual CSV files to reduce partial-file risks.

The complete multi-file export is not a single atomic
transaction. Full interruption and recovery testing
remains pending.

## 14. Execution Instructions

Run from the project root:

    source venv/bin/activate

Generate the raw datasets:

    python src/etl/generate_data.py

Inspect the raw datasets:

    python src/etl/load_data.py

Execute the integrated ETL pipeline:

    python src/etl/pipeline.py

Verify generated files:

    ls -lh data/cleaned/
    ls -lh data/reports/

## 15. GitHub Contributions

Feature branch:

    feature/python-etl-detection

Completed commits:

- 7bd61f7 - Synthetic dataset generation
- 6da902e - Python ETL implementation

## 16. Limitations

- Datasets are synthetic rather than real banking data.
- Business validation rules are project-specific.
- Negative refunds and reversals require further review.
- Record acceptance does not establish real-world accuracy.
- Direct database integration requires team verification.
- Formal unit testing and recovery testing remain pending.

## 17. Implementation Status

| Component | Status |
|---|---|
| Data extraction | Completed |
| Dataset exploration | Completed |
| Data cleaning | Completed |
| Data standardization | Completed |
| Business rule validation | Completed |
| Referential integrity validation | Completed |
| Record classification | Completed |
| Quarantine mechanism | Completed |
| Data quality reporting | Completed |
| Integrated ETL execution | Completed |
| Record reconciliation | Passed |
| Formal automated unit testing | Pending |
| Idempotency verification | Pending |
| Failure recovery testing | Pending |
| MySQL integration verification | Pending |

## 18. Conclusion

The Python ETL pipeline successfully processed 32,220
synthetic banking records and produced 31,771 validated
records for downstream analysis.

The pipeline provides standardized datasets, traceable
data quality reports, quarantined records and execution
logs, establishing the data engineering foundation for
the Banking Transaction Intelligence system.

