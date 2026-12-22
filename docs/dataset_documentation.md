# Banking Transaction Intelligence
## Synthetic Dataset Documentation

**Contributor:** Deekshith R  
**Date:** 22 December 2026  
**Module:** Python Data Engineering

## 1. Dataset Overview

Synthetic banking datasets were generated using Python
to simulate banking operations, data-quality issues
and suspicious transaction patterns.

| Dataset | Records | Columns |
|---|---:|---:|
| Customers.csv | 1,000 | 7 |
| Branches.csv | 20 | 5 |
| Accounts.csv | 1,200 | 8 |
| Transactions.csv | 30,000 | 10 |
| Total | 32,220 | 30 |

## 2. Data Dictionary

### Customers.csv

| Column | Data Type | Description |
|---|---|---|
| customer_id | String | Unique customer identifier |
| customer_name | String | Synthetic customer name |
| email | String | Customer email address |
| phone_number | String | Customer contact number |
| city | String | Customer city |
| state | String | Customer state |
| registration_date | Date | Customer registration date |

Primary Key: customer_id

### Branches.csv

| Column | Data Type | Description |
|---|---|---|
| branch_id | String | Unique branch identifier |
| branch_name | String | Bank branch name |
| city | String | Branch city |
| state | String | Branch state |
| branch_manager | String | Synthetic branch manager name |

Primary Key: branch_id

### Accounts.csv

| Column | Data Type | Description |
|---|---|---|
| account_id | String | Unique account identifier |
| customer_id | String | Associated customer |
| branch_name | String | Associated branch name |
| branch_id | String | Associated branch identifier |
| account_type | String | Savings or Current |
| account_open_date | Date | Account opening date |
| account_status | String | Active, Inactive or Blocked |
| available_balance | Decimal | Available balance in INR |

Primary Key: account_id

Foreign Keys:
- customer_id references Customers
- branch_id references Branches

### Transactions.csv

| Column | Data Type | Description |
|---|---|---|
| transaction_id | String | Unique transaction identifier |
| account_id | String | Associated bank account |
| transaction_date | Date | Transaction date |
| transaction_time | Time | Transaction time |
| transaction_type | String | Credit or Debit |
| transaction_amount | Decimal | Transaction amount in INR |
| transaction_mode | String | UPI, ATM, NEFT, IMPS or Card |
| merchant_name | String | Merchant information |
| transaction_location | String | Transaction city |
| transaction_status | String | Success, Failed or Pending |

Primary Key: transaction_id

Foreign Key: account_id references Accounts

The primary and foreign keys describe the intended
cleaned-data schema. Raw data intentionally contains
duplicate identifiers and invalid references.

## 3. Dataset Generation Methodology

- Programming language: Python
- Data processing library: Pandas
- Random seed: 42
- Transaction period: January to November 2026
- Currency: INR
- Geographic coverage: 20 Indian cities
- Storage format: CSV
- Customer and banking records are synthetic.

## 4. Intentional Data Quality Issues

| Issue | Injected Count |
|---|---:|
| Duplicate transaction records | 50 |
| Missing transaction account ID | 30 |
| Invalid transaction account ID | 30 |
| Negative transaction amount | 40 |
| Invalid transaction type | 20 |
| Missing transaction amount | 20 |
| Alternative date format | 20 |
| Alternative time format | 20 |
| Invalid transaction status | 20 |
| Missing customer reference in accounts | 5 |
| Invalid customer reference in accounts | 5 |
| Incorrect branch name in accounts | 5 |

Alternative date and time formats are standardization
cases rather than necessarily invalid records.

## 5. Injected Suspicious Activity Scenarios

| Account | Scenario |
|---|---|
| ACC000001 | High-value transaction |
| ACC000002 | Multiple transactions within 10 minutes |
| ACC000003 | Excessive daily transaction frequency |
| ACC000004 | Geographically distant transactions |
| ACC000005 | Repeated failures followed by success |
| ACC000006 | Transaction on a blocked account |
| ACC000007 | Unusual debit relative to historical activity |

These controlled scenarios support functional validation
of the suspicious activity detection engine.

## 6. Dataset Generation Execution

Run from the repository root:

    source venv/bin/activate
    python src/etl/generate_data.py

Generated files:

    data/raw/Customers.csv
    data/raw/Branches.csv
    data/raw/Accounts.csv
    data/raw/Transactions.csv

## 7. Data Privacy and Limitations

All records are artificially generated for educational
and hackathon purposes. No actual banking customer data
is used.

Synthetic transaction patterns do not fully represent
real-world banking behaviour. Detection results should
not be interpreted as confirmed fraudulent activity.

## 8. Implementation Status

- Dataset generation: Completed
- Dataset schema definition: Completed
- Data quality issue injection: Completed
- Suspicious scenario injection: Completed
- GitHub contribution: Completed
- Formal reproducibility testing: Pending

