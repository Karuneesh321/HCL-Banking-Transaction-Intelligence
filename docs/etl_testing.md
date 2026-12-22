# ETL Testing Report

## Banking Transaction Intelligence
**Module:** Python ETL Testing  
**Responsible Member:** Prajna BR  
**ETL Developer:** Deekshith  
**Status:** Preparation in Progress

---

## 1. Objective

The objective of ETL testing is to verify that the Python ETL pipeline correctly extracts banking datasets, cleans and transforms the records, and generates reliable output files for MySQL database loading.

## 2. Testing Scope

The following ETL operations will be tested:

1. Dataset extraction and loading.
2. Missing value identification and handling.
3. Duplicate record identification and handling.
4. Date and time standardisation.
5. Transaction amount validation.
6. Transaction type validation.
7. Cleaned dataset generation.
8. Input and output record count reconciliation.

## 3. ETL Test Cases

| Test ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| ETL01 | Execute ETL pipeline | Pipeline executes successfully | Not Run |
| ETL02 | Load all four datasets | All datasets are loaded correctly | Not Run |
| ETL03 | Check missing values | Missing values are handled according to rules | Not Run |
| ETL04 | Check duplicate records | Duplicates are handled correctly | Not Run |
| ETL05 | Validate date formats | Dates are standardised | Not Run |
| ETL06 | Validate time formats | Time values are standardised where available | Not Run |
| ETL07 | Validate transaction amounts | Invalid amounts are identified | Not Run |
| ETL08 | Validate transaction types | Unsupported transaction types are identified | Not Run |
| ETL09 | Generate cleaned CSV files | Expected output files are generated | Not Run |
| ETL10 | Compare input and output counts | Records are reconciled correctly | Not Run |

## 4. Input and Output Validation

The following values will be compared after ETL execution:

| Metric | Input Dataset | Cleaned Dataset |
|---|---|---|
| Total records | Pending | Pending |
| Missing values | Pending | Pending |
| Duplicate records | Pending | Pending |
| Invalid records | Pending | Pending |
| Valid records | Pending | Pending |

Record counts must be reconciled by considering removed duplicates, rejected records and any documented transformations.

## 5. Error Handling Validation

The ETL pipeline will be checked for:

- Missing or unavailable input files.
- Incorrect column names.
- Invalid data formats.
- Non-numeric transaction amounts.
- Unexpected null values.
- Invalid customer, account and branch references.

Expected Result: The pipeline should handle errors appropriately and provide useful error messages or validation reports.

## 6. Testing Evidence

The following evidence will be collected:

1. ETL execution screenshots.
2. Cleaned CSV files.
3. Data-quality report.
4. Input and output record count comparison.
5. Error handling results.

## 7. Final Testing Results

| Metric | Result |
|---|---|
| Total ETL test cases | 10 |
| Passed | Pending |
| Failed | Pending |
| Blocked | Pending |
| Not Run | 10 |

## 8. Conclusion

ETL testing will confirm whether the Python pipeline correctly processes banking datasets and produces reliable cleaned data for database loading.

Final results will be recorded after receiving and executing the actual ETL implementation.

**Final Status:** Pending actual execution.