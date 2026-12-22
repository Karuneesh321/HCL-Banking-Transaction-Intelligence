# Suspicious Activity Detection and Risk Scoring

**Project:** Banking Transaction Intelligence  
**Contributor:** Deekshith R  
**Date:** 22 December 2026  
**Mission:** Mission 4 - Suspicious Activity Detection

## 1. Objective

Develop a rule-based suspicious activity detection engine
to identify potentially unusual banking transactions,
assign risk scores and generate investigation-ready reports.

The system identifies suspicious activity for further
investigation rather than confirming fraudulent activity.

## 2. Technology Stack

- Python
- Pandas
- Collections (deque)
- Mathematical distance calculation
- CSV reporting
- Git and GitHub

## 3. Module Responsibilities

| Module | Responsibility |
|---|---|
| detection_rules.py | Implementation of seven detection rules |
| risk_scoring.py | Risk aggregation, classification and reporting |

## 4. Input Datasets

The detection engine consumes validated datasets:

    data/cleaned/Transactions.csv
    data/cleaned/Accounts.csv

Input records:

- Valid transactions: 29,561
- Valid accounts: 1,190

Transactions are sorted by account identifier,
transaction timestamp and transaction identifier
before applying chronological detection rules.

## 5. Detection Architecture

```mermaid
flowchart TD
    A[Cleaned Banking Datasets] --> B[Load Transactions and Accounts]
    B --> C[Timestamp Preparation and Sorting]
    C --> D[Seven Detection Rules]
    D --> E[Transaction-Level Rule Alerts]
    E --> F[Risk Score Aggregation]
    F --> G[Risk Classification]
    G --> H[Suspicious Transaction Reports]
    G --> I[Account Risk Summary]
    G --> J[Dashboard Integration]
    H --> K[Manual Investigation]
```

## 6. Detection Rules

| Rule | Description | Threshold | Base Risk |
|---|---|---|---|
| R01 | High-value transaction | Amount >= INR 200,000 | High |
| R02 | Rapid transaction activity | At least 5 attempts within 10 minutes | Medium |
| R03 | Excessive daily frequency | More than 10 attempts per account per day | Medium |
| R04 | Geographical inconsistency | At least 300 km within 30 minutes | High |
| R05 | Repeated failures followed by success | At least 3 consecutive failures followed by success within 30 minutes | High |
| R06 | Restricted account activity | Inactive or blocked account | High |
| R07 | Unusual historical debit | More than 5 times historical average with at least 10 prior successful debits | Medium |

## 7. Rule Implementation and Threshold Justification

### R01 - High-Value Transaction

Flags transactions with an amount greater than or
equal to INR 200,000.

Purpose:
Identify unusually large transactions that may
require additional investigation.

Threshold justification:
A fixed threshold provides a transparent starting
point for monitoring large transactions in the
synthetic banking dataset.

### R02 - Rapid Transaction Activity

Uses a rolling 10-minute window for each account.

A transaction is flagged when at least five
transaction attempts occur within the window.

The fifth and subsequent qualifying transactions
are flagged.

Threshold justification:
Rapid repeated activity may indicate automated
transactions or unauthorized account usage.

### R03 - Excessive Daily Transaction Frequency

Counts transaction attempts for each account
on each calendar date.

Transactions exceeding the daily threshold of
10 attempts are flagged.

Threshold justification:
High daily transaction frequency may indicate
unusual account activity requiring investigation.

### R04 - Geographical Inconsistency

Compares transaction locations associated with
the same account within a 30-minute window.

The Haversine formula estimates geographical
distance using city-centre coordinates.

A transaction is flagged when a previous transaction
within the window occurred at least 300 km away.

Threshold justification:
Large geographical separation within a short period
may indicate inconsistent account usage.

Location estimates are approximate and remote
transactions may legitimately originate from
different cities.

### R05 - Repeated Failures Followed by Success

Identifies at least three consecutive failed
transaction attempts followed by a successful
transaction within 30 minutes.

The successful transaction is flagged.

Threshold justification:
Repeated failures followed by success may indicate
unauthorized attempts or unusual payment activity.

### R06 - Restricted Account Activity

Identifies transactions associated with accounts
classified as Inactive or Blocked.

Threshold justification:
Activity involving restricted accounts requires
additional investigation.

The rule uses the available account-status snapshot,
not historical account-status changes.

### R07 - Unusual Historical Debit

Evaluates successful debit transactions against
the account's historical successful debit average.

A minimum of 10 prior successful debit transactions
is required before evaluation.

A transaction is flagged when its amount exceeds
five times the historical average.

Only previous transactions contribute to the
historical average, avoiding future-data leakage.

Threshold justification:
Account-specific historical behaviour provides
a more personalized comparison than a fixed
transaction amount threshold.

## 8. Risk Scoring Methodology

Each detection rule contributes a predefined
risk score.

| Rule | Assigned Score |
|---|---:|
| R01 | 70 |
| R02 | 40 |
| R03 | 40 |
| R04 | 80 |
| R05 | 80 |
| R06 | 90 |
| R07 | 50 |

Multiple distinct rule scores associated with the
same transaction are aggregated.

The maximum transaction risk score is capped at 100.

    Risk Score = min(100, Sum of Triggered Rule Scores)

Duplicate transaction-rule combinations are removed
before risk aggregation.

### Risk Classification

| Risk Category | Score Range |
|---|---|
| Low | 0-29 |
| Medium | 30-69 |
| High | 70-100 |

Transactions with no triggered rules receive
a score of zero and are classified as Low risk.

Low risk does not establish that a transaction
is legitimate or free from fraud.

### Example

A transaction triggering R02 and R07 receives:

    Risk Score = 40 + 50
    Risk Score = 90
    Risk Category = High

A transaction triggering R01 and R06 receives:

    Risk Score = min(100, 70 + 90)
    Risk Score = 100
    Risk Category = High

## 9. Detection Execution Results

| Rule | Alerts | Unique Accounts per Rule |
|---|---:|---:|
| R01 | 1 | 1 |
| R02 | 1 | 1 |
| R03 | 15 | 1 |
| R04 | 1 | 1 |
| R05 | 1 | 1 |
| R06 | 1 | 1 |
| R07 | 188 | 172 |
| Total Rule Alerts | 208 | Not additive |

A transaction may trigger multiple rules.

Therefore, the total number of rule alerts must
not be interpreted as the number of unique
suspicious transactions.

## 10. Rule Alert Distribution

| Rule | Percentage of Total Alerts |
|---|---:|
| R01 | 0.48% |
| R02 | 0.48% |
| R03 | 7.21% |
| R04 | 0.48% |
| R05 | 0.48% |
| R06 | 0.48% |
| R07 | 90.38% |

R07 accounts for the majority of generated alerts.

Further investigation is required to determine
whether its threshold generates excessive
false-positive alerts.

## 11. Controlled Scenario Validation

| Account | Expected Rule | Matching Alerts | Result |
|---|---|---:|---|
| ACC000001 | R01 | 1 | PASS |
| ACC000002 | R02 | 1 | PASS |
| ACC000003 | R03 | 15 | PASS |
| ACC000004 | R04 | 1 | PASS |
| ACC000005 | R05 | 1 | PASS |
| ACC000006 | R06 | 1 | PASS |
| ACC000007 | R07 | 1 | PASS |

Total controlled scenarios: 7

Successfully detected scenarios: 7

Scenario detection coverage: 100%

This result demonstrates detection of the seven
injected scenarios. It does not represent overall
fraud detection accuracy, precision or recall.

Formal automated testing remains pending.

## 12. Alert Report Structure

Each rule-level alert contains:

- transaction_id
- account_id
- transaction_date
- transaction_time
- transaction_amount
- transaction_type
- transaction_mode
- transaction_location
- transaction_status
- rule_id
- rule_name
- risk_category
- reason

## 13. Generated Reports

| Report | Purpose |
|---|---|
| suspicious_activity_alerts.csv | Individual transaction-rule alerts |
| transaction_risk_scores.csv | Transaction-level risk scores |
| suspicious_transactions.csv | Unique flagged transactions |
| account_risk_summary.csv | Account-level suspicious activity summary |
| rule_detection_summary.csv | Rule-level alert statistics |
| detection_test_results.csv | Controlled scenario validation results |
| detection_execution_summary.txt | Human-readable detection summary |

All reports are stored in:

    data/reports/

## 14. Investigation Status

Flagged transactions are assigned:

    Pending Review

Unflagged transactions are assigned:

    Not Flagged

The system supports manual investigation and does
not automatically classify customers as fraudulent.

## 15. Dashboard Integration

The transaction_risk_scores.csv report provides
one record per valid transaction.

It is the recommended transaction-level source
for dashboard risk classification and suspicious
transaction counts.

The suspicious_activity_alerts.csv report should
be used for rule-level analysis.

Distinct transaction identifiers must be used
where necessary to prevent double counting.

## 16. Execution Instructions

Run from the repository root:

    source venv/bin/activate

Execute the detection rules:

    python src/detection/detection_rules.py

Execute risk scoring and report generation:

    python src/detection/risk_scoring.py

Verify the detection reports:

    cat data/reports/rule_detection_summary.csv
    cat data/reports/detection_test_results.csv
    cat data/reports/detection_execution_summary.txt

## 17. GitHub Contribution

Feature branch:

    feature/python-etl-detection

Implementation commit:

    5aa9067

## 18. Limitations

- Detection thresholds are project-specific assumptions.
- Thresholds are not validated banking industry standards.
- Synthetic data limits real-world generalization.
- R02 and R03 include failed and pending attempts.
- R04 uses approximate city-centre coordinates.
- R06 uses the current account-status snapshot.
- R07 requires sufficient historical debit activity.
- False-positive analysis remains pending.
- Python and SQL detection consistency remains pending.
- Detection alerts are not proof of fraud.

## 19. Implementation Status

| Component | Status |
|---|---|
| Detection rule implementation | Completed |
| Seven rule execution | Completed |
| Risk score aggregation | Completed |
| Risk classification | Completed |
| Alert report generation | Completed |
| Transaction risk reporting | Completed |
| Account risk reporting | Completed |
| Controlled scenario validation | 7 of 7 Passed |
| Formal unit testing | Pending |
| False-positive analysis | Pending |
| Live incident testing | Pending |
| SQL detection consistency | Pending |
| Dashboard integration verification | Pending |

## 20. Conclusion

The Python suspicious activity detection engine
successfully processed 29,561 validated transactions
and generated 208 rule-level alerts.

All seven controlled suspicious activity scenarios
were successfully identified.

The risk-scoring module provides explainable risk
classification and investigation-ready reports
for downstream SQL analysis and dashboard integration.

