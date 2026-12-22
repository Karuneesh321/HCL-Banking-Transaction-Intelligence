# Banking Transaction Intelligence
## Testing, Validation and Documentation Report

**Project:** Banking Transaction Intelligence – Transaction Monitoring and Suspicious Activity Detection  
**Team Member:** Prajna BR  
**Role:** Testing, Validation + Documentation  
**Testing Status:** Preparation in Progress

---

## 1. Objective

The objective of testing is to verify that all project modules work correctly, banking data is accurate, suspicious transactions are detected properly, and dashboard figures match the database results.

## 2. Testing Scope

The following modules will be tested:

1. Banking dataset validation
2. Python ETL and data cleaning
3. MySQL database validation
4. Suspicious activity detection
5. Power BI dashboard validation
6. Final integration testing

## 3. Test Cases

### A. Dataset Validation

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC01 | Check all four input datasets | All datasets are available | Pending | Not Run |
| TC02 | Check missing values | Missing values identified | Pending | Not Run |
| TC03 | Check duplicate transactions | Duplicate records identified | Pending | Not Run |
| TC04 | Check incorrect date formats | Invalid formats identified | Pending | Not Run |
| TC05 | Check invalid transaction amounts | Invalid amounts identified | Pending | Not Run |
| TC06 | Check missing customer/account references | Invalid references identified | Pending | Not Run |

### B. Python ETL Testing

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC07 | Execute ETL pipeline | Pipeline executes successfully | Pending | Not Run |
| TC08 | Verify cleaned datasets | Cleaned CSV files generated | Pending | Not Run |
| TC09 | Verify duplicate removal | Duplicate records handled correctly | Pending | Not Run |
| TC10 | Verify date standardisation | Dates follow the expected format | Pending | Not Run |
| TC11 | Verify transaction type | Valid transaction types retained | Pending | Not Run |
| TC12 | Compare input and output counts | Record counts are reconciled | Pending | Not Run |

### C. MySQL Database Testing

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC13 | Verify database creation | Database exists | Pending | Not Run |
| TC14 | Verify table creation | Required tables exist | Pending | Not Run |
| TC15 | Verify primary keys | Primary keys are unique | Pending | Not Run |
| TC16 | Verify foreign keys | Relationships are valid | Pending | Not Run |
| TC17 | Verify data loading | Cleaned records loaded correctly | Pending | Not Run |
| TC18 | Compare MySQL and CSV counts | Record counts match after reconciliation | Pending | Not Run |

### D. Suspicious Activity Detection Testing

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC19 | Test rule R01 | Correct suspicious transactions flagged | Pending | Not Run |
| TC20 | Test rule R02 | Correct suspicious transactions flagged | Pending | Not Run |
| TC21 | Test rule R03 | Correct suspicious transactions flagged | Pending | Not Run |
| TC22 | Test rule R04 | Correct suspicious transactions flagged | Pending | Not Run |
| TC23 | Test rule R05 | Correct suspicious transactions flagged | Pending | Not Run |
| TC24 | Test rule R06 | Correct suspicious transactions flagged | Pending | Not Run |
| TC25 | Test rule R07 | Correct suspicious transactions flagged | Pending | Not Run |
| TC26 | Verify risk categories | Risk categories assigned correctly | Pending | Not Run |
| TC27 | Verify suspicious transaction report | Detection reasons are available | Pending | Not Run |

### E. Power BI Dashboard Testing

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC28 | Verify total transaction KPI | Matches SQL result | Pending | Not Run |
| TC29 | Verify debit amount | Matches SQL result | Pending | Not Run |
| TC30 | Verify credit amount | Matches SQL result | Pending | Not Run |
| TC31 | Verify daily/monthly trends | Matches database aggregation | Pending | Not Run |
| TC32 | Verify top 10 accounts | Matches SQL investigation | Pending | Not Run |
| TC33 | Verify failed transactions | Matches database result | Pending | Not Run |
| TC34 | Verify suspicious transaction count | Matches detection report | Pending | Not Run |
| TC35 | Verify risk distribution | Matches detection output | Pending | Not Run |
| TC36 | Verify dashboard filters | Filters update visuals correctly | Pending | Not Run |

## 4. Validation Methodology

The following validation methods will be used:

- **Dataset validation:** Check missing values, duplicates, invalid formats and incorrect references.
- **ETL validation:** Compare input and cleaned output records and verify cleaning operations.
- **Database validation:** Compare CSV record counts with MySQL table counts and verify relationships.
- **Detection validation:** Verify each suspicious activity rule using suitable test records and expected results.
- **Dashboard validation:** Compare Power BI KPI values and charts with SQL query results.

## 5. Defect Tracking

Any issue identified during testing will be recorded with:

| Field | Description |
|---|---|
| Defect ID | Unique issue number |
| Module | Module where issue occurred |
| Description | Details of the issue |
| Severity | High / Medium / Low |
| Expected Result | Correct behaviour |
| Actual Result | Observed behaviour |
| Status | Open / Fixed / Retest / Closed |

## 6. Final Testing Summary

To be updated after actual testing.

- Total test cases: 36
- Passed: Pending
- Failed: Pending
- Not Run: 36
- Critical issues: Pending

## 7. Conclusion

The project will be considered validated after the ETL pipeline, database, suspicious activity detection engine and Power BI dashboard have been tested successfully.

All test results, defects and supporting screenshots will be recorded before final project submission.