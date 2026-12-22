# Dataset Validation Report

## Banking Transaction Intelligence
**Module:** Dataset Validation  
**Responsible Member:** Prajna BR  
**Project:** Banking Transaction Intelligence – Transaction Monitoring and Suspicious Activity Detection  
**Status:** Preparation in Progress

---

## 1. Objective

The objective of dataset validation is to verify the quality, consistency, completeness and accuracy of the banking datasets before they are processed through the Python ETL pipeline and loaded into MySQL.

## 2. Dataset Overview

The project uses four banking datasets.

| No. | Dataset | Purpose | Validation Status |
|---|---|---|---|
| 1 | Customers | Customer information | Pending |
| 2 | Accounts | Account information | Pending |
| 3 | Branches | Branch information | Pending |
| 4 | Transactions | Banking transaction records | Pending |

*Note: Confirm the actual dataset filenames and column names when the files are received.*

## 3. Validation Checklist

### 3.1 Missing Value Validation

**Objective:** Identify empty or NULL values in important columns.

Checks:
- Customer ID should not be missing.
- Account ID should not be missing.
- Branch ID should not be missing where required.
- Transaction date should not be missing.
- Transaction amount should not be missing.
- Transaction type should not be missing.

Expected Result: Missing values should be identified and documented. Required fields should be handled according to the agreed ETL rules.

### 3.2 Duplicate Record Validation

**Objective:** Identify duplicate records in the datasets.

Checks:
- Duplicate customer records.
- Duplicate account records.
- Duplicate branch records.
- Duplicate transaction records.

Expected Result: Duplicate records should be identified using the agreed unique identifiers and business rules.

### 3.3 Data Format Validation

**Objective:** Verify that dataset values follow consistent formats.

Checks:
- Transaction dates follow the expected date format.
- Time values follow a consistent format where available.
- Customer and account identifiers follow expected formats.
- Text fields do not contain unexpected formatting issues.

Expected Result: Invalid formats should be identified and reported.

### 3.4 Transaction Amount Validation

**Objective:** Verify that transaction amounts contain valid numeric values.

Checks:
- Transaction amount must be numeric.
- Invalid text values should be identified.
- Zero and negative values should be checked against business rules.
- Unusually large amounts should be reviewed where relevant.

Expected Result: Invalid transaction amounts should be reported and handled according to the project requirements.

### 3.5 Referential Integrity Validation

**Objective:** Verify relationships between banking datasets.

Checks:
- Every transaction references an existing account.
- Every account references an existing customer.
- Every account or transaction branch reference resolves to a valid branch, where applicable.

Expected Result: Missing or invalid references should be identified and reported.

---

## 4. Validation Results

Actual results will be recorded after receiving and examining all four datasets.

| Validation Check | Expected Result | Actual Result | Status |
|---|---|---|---|
| Dataset availability | Four datasets available | Pending | Not Run |
| Missing values | Identified and counted | Pending | Not Run |
| Duplicate records | Identified and counted | Pending | Not Run |
| Date format | Valid and consistent | Pending | Not Run |
| Transaction amounts | Valid numeric values | Pending | Not Run |
| Referential integrity | References resolve correctly | Pending | Not Run |

## 5. Data Quality Summary

The following metrics will be recorded:

- Total records in each dataset.
- Number of missing values.
- Number of duplicate records.
- Number of invalid records.
- Number of invalid references.
- Number of records requiring correction or rejection.

## 6. Evidence and Screenshots

Screenshots of validation outputs, Python execution results and data-quality reports will be added here after testing.

## 7. Conclusion

Dataset validation is an important step in ensuring the reliability of the Banking Transaction Intelligence system.

All four datasets will be examined before ETL processing. Identified data-quality issues will be documented and shared with the responsible team members for correction or appropriate handling.

**Final validation status:** Pending actual dataset testing.