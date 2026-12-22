# Python Integration Handover

## 1. Contributor Information

- Contributor: Deekshith R
- Project: Banking Transaction Intelligence
- Branch: feature/python-etl-detection
- Responsibility: Python ETL, suspicious activity detection,
  risk scoring and Python validation

## 2. MySQL Integration - Ankith

Import the cleaned datasets instead of the raw datasets.

| Dataset | File | Expected Records |
|---|---|---:|
| Customers | data/cleaned/Customers.csv | 1000 |
| Branches | data/cleaned/Branches.csv | 20 |
| Accounts | data/cleaned/Accounts.csv | 1190 |
| Transactions | data/cleaned/Transactions.csv | 29561 |
| Total | | 31771 |

Recommended import order:

1. Customers
2. Branches
3. Accounts
4. Transactions

Integration requirements:

- Preserve primary and foreign key relationships.
- Preserve customer phone numbers as strings.
- Use DECIMAL for monetary values.
- Use DATE and TIME for transaction dates and times.
- Retain Failed and Pending transaction statuses.
- Retain Inactive and Blocked account statuses.
- Accounts.csv contains the additional branch_id field.
- Verify database record counts against the cleaned CSV files.

## 3. SQL Detection Integration - Karunesh

The SQL detection implementation should use the same
thresholds and semantics as the Python detection engine.

| Rule | Detection Condition | Risk | Score | Expected Alerts |
|---|---|---|---:|---:|
| R01 | Amount >= INR 200000 | High | 70 | 1 |
| R02 | At least 5 attempts within 10 minutes | Medium | 40 | 1 |
| R03 | More than 10 attempts per account per day | Medium | 40 | 15 |
| R04 | Distance >= 300 km within 30 minutes | High | 80 | 1 |
| R05 | At least 3 consecutive failures followed by success within 30 minutes | High | 80 | 1 |
| R06 | Transaction attempt from inactive or blocked account | High | 90 | 1 |
| R07 | Successful debit greater than 5x prior average with at least 10 prior successful debits | Medium | 50 | 188 |

Expected total rule alerts: 208.

### Detection Semantics

- Process transactions chronologically per account.
- Sort by transaction date, time and transaction ID.
- R02 flags the fifth and subsequent qualifying attempts.
- R03 flags the eleventh and subsequent daily attempts.
- R02 and R03 include all transaction statuses.
- R04 uses approximate city-center Haversine distances.
- R04 flags the current transaction when a qualifying
  earlier transaction exists in the preceding 30 minutes.
- R05 uses consecutive failures within the preceding
  30 minutes; success or pending status resets the sequence.
- R06 uses the current account status snapshot.
- R07 excludes the current transaction from its historical
  average and uses only prior successful debit transactions.
- Deduplicate alerts using transaction_id and rule_id.

### Risk Scoring

Sum the scores of distinct triggered rules for each
transaction and cap the total at 100.

| Score Range | Risk Category |
|---|---|
| 0-29 | Low |
| 30-69 | Medium |
| 70-100 | High |

Unflagged transactions receive a score of zero.

Python reference outputs:

- data/reports/suspicious_activity_alerts.csv
- data/reports/transaction_risk_scores.csv
- data/reports/rule_detection_summary.csv

Compare SQL and Python results using transaction_id
and rule_id pairs, not only total alert counts.

## 4. Power BI Integration - Kushi

Recommended primary transaction-level dataset:

data/reports/transaction_risk_scores.csv

Supporting datasets:

- data/cleaned/Customers.csv
- data/cleaned/Accounts.csv
- data/cleaned/Branches.csv
- data/reports/suspicious_activity_alerts.csv
- data/reports/account_risk_summary.csv
- data/reports/rule_detection_summary.csv
- data/reports/processing_summary.csv

### Expected Dashboard Values

| KPI | Expected Value |
|---|---:|
| Raw transactions | 30000 |
| Cleaned transactions | 29561 |
| Rejected transactions | 439 |
| Customers | 1000 |
| Accounts | 1190 |
| Branches | 20 |
| Rule alerts | 208 |
| High-risk transactions | 4 |
| Total attempted transaction amount (INR) | 371809718.18 |

### Recommended DAX Measures

Total Transactions =
DISTINCTCOUNT(transaction_risk_scores[transaction_id])

Suspicious Transactions =
CALCULATE(
    DISTINCTCOUNT(transaction_risk_scores[transaction_id]),
    transaction_risk_scores[is_suspicious] = 1
)

Total Rule Alerts =
COUNTROWS(suspicious_activity_alerts)

Total Attempted Amount =
SUM(transaction_risk_scores[transaction_amount])

Use the transaction-level risk dataset for transaction
counts and monetary totals to prevent double counting.

Rule alerts and unique suspicious transactions are
different measures.

The attempted transaction amount includes all statuses
and must not be described as settled transaction volume.

## 5. Testing Integration - Prajana

Python validation scripts:

- tests/test_python_etl.py
- tests/test_python_detection.py
- tests/test_python_incidents.py
- tests/test_python_recovery.py
- tests/test_python_reconciliation.py
- tests/python_false_positive_analysis.py

Automated validation results:

| Test Suite | Passed |
|---|---:|
| ETL validation | 20 |
| Detection validation | 20 |
| Live incident simulation | 4 |
| Failure and recovery | 1 |
| Dashboard source reconciliation | 6 |
| Total | 51 |

All 51 automated tests passed in individual executions.

The false-positive analysis is a separate analytical
exercise and is not included in the 51-test count.

## 6. Integration Status

- Python ETL implementation: Completed
- Python detection implementation: Completed
- Risk scoring and reporting: Completed
- Python automated validation: Completed
- Dashboard source reconciliation: Completed
- SQL and Python alert comparison: Pending
- MySQL import verification: Pending
- Actual Power BI dashboard verification: Pending
- End-to-end team integration: Pending

## 7. Known Limitations

- Datasets are synthetic.
- Suspicious activity alerts are not confirmed fraud.
- Detection thresholds are configurable project assumptions.
- Fraud ground-truth labels are unavailable.
- Actual false-positive rate and fraud accuracy cannot
  be established from the available data.
- R07 sensitivity analysis does not justify changing
  the production baseline without further evaluation.
- SQL and Power BI integration require team verification.

