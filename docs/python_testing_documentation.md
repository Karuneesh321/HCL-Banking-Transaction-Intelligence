# Python Testing and Validation Documentation

## 1. Contributor Information

- Contributor: Deekshith R
- Project: Banking Transaction Intelligence
- Date: 22 December 2026
- Branch: feature/python-etl-detection
- Scope: Individual Python implementation validation
- Framework: Python unittest

## 2. Testing Objectives

- Verify dataset integrity and ETL output correctness.
- Validate suspicious activity detection rules.
- Verify transaction-level risk scoring.
- Confirm dataset reproducibility and ETL idempotency.
- Simulate controlled operational incidents.
- Verify pipeline failure detection and restart recovery.
- Reconcile dashboard source data.
- Investigate detection threshold sensitivity.

## 3. Automated Testing Results

| Test Suite | Executed | Passed | Failed |
|---|---:|---:|---:|
| ETL validation | 20 | 20 | 0 |
| Detection validation | 20 | 20 | 0 |
| Live incident testing | 4 | 4 | 0 |
| Failure and recovery | 1 | 1 | 0 |
| Dashboard source reconciliation | 6 | 6 | 0 |
| Total | 51 | 51 | 0 |

- Combined execution time: 2.369 seconds
- Automated test pass rate: 100%
- Final result: PASS

### Test Scripts

- tests/test_python_etl.py
- tests/test_python_detection.py
- tests/test_python_incidents.py
- tests/test_python_recovery.py
- tests/test_python_reconciliation.py

### Execution Command

    python -m unittest discover -s tests -p "test_python_*.py" -v

## 4. Dataset Reproducibility

The synthetic dataset generator was executed again using
the original random seed of 42.

SHA-256 checksums were compared before and after generation.

| Dataset | Result |
|---|---|
| Customers.csv | PASS |
| Branches.csv | PASS |
| Accounts.csv | PASS |
| Transactions.csv | PASS |

All four datasets were reproduced with identical contents
in the current execution environment.

## 5. ETL Idempotency

The ETL pipeline was executed twice using identical inputs.

| Output | Result |
|---|---|
| Customers.csv | PASS |
| Branches.csv | PASS |
| Accounts.csv | PASS |
| Transactions.csv | PASS |
| data_quality_report.csv | PASS |
| processing_summary.csv | PASS |
| quarantined_records.csv | PASS |

All seven output files produced identical SHA-256 checksums.

Timestamp-dependent execution logs and summaries were
excluded from the checksum comparison.

## 6. Live Incident Validation

| Incident | Observed Result | Status |
|---|---|---|
| INC-01 Duplicate transaction | 1 retained and 2 quarantined | PASS |
| INC-02 Missing account ID | 1 incomplete record quarantined | PASS |
| INC-03 Negative amount | 1 invalid record quarantined | PASS |
| INC-04 Excessive daily transactions | 15 alerts from 25 attempts | PASS |
| INC-05 ETL failure | Missing input detected and pipeline restarted | PASS |
| INC-06 Dashboard mismatch | Source data reconciliation successful | PASS |
| INC-07 False-positive review | Threshold sensitivity analysis completed | COMPLETED |

Controlled incident simulations were conducted using
isolated data without modifying the original datasets.

## 7. ETL Failure and Recovery

A temporary execution environment was created to simulate
a missing Transactions.csv input file.

The pipeline detected the failure and returned a nonzero
exit code. The missing input file was restored and the
pipeline was restarted successfully.

| Recovery Parameter | Result |
|---|---:|
| Raw records | 32220 |
| Valid records | 31771 |
| Rejected records | 449 |
| Duplicate primary keys | 0 |

All four recovered datasets matched the original cleaned
datasets byte for byte.

Recovery test execution time: 1.520 seconds.

## 8. Dashboard Source Reconciliation

| Parameter | Verified Value |
|---|---:|
| Raw transactions | 30000 |
| Cleaned transactions | 29561 |
| Rejected transactions | 439 |
| Dashboard source records | 29561 |
| Simulated incorrect count | 29571 |
| Corrected count | 29561 |
| Total rule alerts | 208 |
| High-risk transactions | 4 |
| Cleaned attempted amount (INR) | 371809718.18 |
| Dashboard attempted amount (INR) | 371809718.18 |
| Amount difference | 0.00 |

The six dashboard source reconciliation tests passed.

This validates Python-generated dashboard inputs,
not the actual Power BI dashboard.

## 9. False-Positive Review and R07 Sensitivity

R07 identifies unusually large successful debit
transactions relative to prior successful debit history.

| Multiplier | Alerts | Accounts | Alert Reduction (%) | Controlled Scenario Detected |
|---|---:|---:|---:|---|
| 3x | 578 | 440 | -207.45 | Yes |
| 5x | 188 | 172 | 0.00 | Yes |
| 7x | 50 | 48 | 73.40 | Yes |
| 10x | 4 | 4 | 97.87 | Yes |

The original 5x threshold remains unchanged.

A higher threshold reduces alert volume, but this does
not establish improved fraud detection accuracy.

All 208 baseline rule alerts were prepared for manual
investigation. Confirmed fraud and false-positive labels
are unavailable.

Analysis script:

- tests/python_false_positive_analysis.py

## 10. Generated Testing Reports

All reports are available under data/reports/.

| Report | Purpose |
|---|---|
| etl_automated_test_report.txt | ETL validation |
| detection_automated_test_report.txt | Detection validation |
| dataset_reproducibility_report.txt | Dataset checksum comparison |
| etl_idempotency_report.txt | ETL output checksum comparison |
| live_incident_test_report.txt | Incident simulation results |
| etl_recovery_test_report.txt | Failure and recovery validation |
| dashboard_reconciliation_report.txt | Dashboard source validation |
| false_positive_analysis_report.txt | Threshold sensitivity analysis |
| false_positive_review.csv | Alert investigation register |
| r07_threshold_sensitivity.csv | Threshold comparison |
| consolidated_python_test_report.txt | Combined automated test results |

## 11. Execution Evidence

Refer to python_execution_evidence.md for the screenshot
index and supporting execution evidence.

## 12. Testing Limitations

- The tests use synthetic banking datasets.
- Automated test pass rate is not fraud detection accuracy.
- The validation suite is not exhaustive.
- Dataset reproducibility is verified in the current environment.
- Idempotency is verified at the CSV output level.
- Recovery requires a complete pipeline restart.
- Automatic checkpoint recovery has not been demonstrated.
- False-positive rate cannot be calculated without verified labels.
- Actual MySQL, SQL detection and Power BI integration
  remain dependent on team-level verification.

## 13. Conclusion

All 51 automated Python validation tests passed.

Dataset reproducibility, ETL idempotency, controlled
incident handling, restart recovery and dashboard source
reconciliation were successfully demonstrated.

The individual Python implementation is ready for team
integration, subject to the documented limitations.

