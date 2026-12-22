# Python Execution Evidence

**Project:** Banking Transaction Intelligence  
**Contributor:** Deekshith R  
**Date:** 22 December 2026  
**Module:** Python ETL and Suspicious Activity Detection

## 1. Objective

This document provides screenshot-based evidence
of the Python implementation, dataset generation,
ETL processing, suspicious activity detection,
risk scoring and GitHub contributions.

## 2. Execution Evidence

### Evidence 01 - Project Setup

Development environment, project directory,
Python configuration and Git feature branch.

![Project Setup](python_execution_evidence/01_Project_Setup.png)

### Evidence 02 - Dataset Generation

Successful execution of the synthetic banking
dataset generation module.

![Dataset Generation](python_execution_evidence/02_Dataset_Generation.png)

### Evidence 03 - Raw Datasets

Verification of four raw CSV datasets containing
32,220 records.

![Raw Datasets](python_execution_evidence/03_Raw_Datasets.png)

### Evidence 04 - Dataset Exploration

Dataset loading, schema inspection, missing values
and duplicate record identification.

![Dataset Exploration](python_execution_evidence/04_Dataset_Exploration.png)

### Evidence 05 - ETL Execution

Execution of the integrated Python ETL pipeline.

![ETL Execution](python_execution_evidence/05_ETL_Execution.png)

### Evidence 06 - Processing Summary

Record reconciliation and acceptance statistics.

- Raw records: 32,220
- Valid records: 31,771
- Rejected records: 449
- Acceptance rate: 98.61%

![Processing Summary](python_execution_evidence/06_Processing_Summary.png)

### Evidence 07 - Data Quality Report

Identification and reporting of 494 data quality
issues and associated corrective actions.

![Data Quality Report](python_execution_evidence/07_Data_Quality_Report.png)

### Evidence 08 - Quarantined Records

Verification of 449 rejected records.

- Invalid records: 394
- Incomplete records: 55

![Quarantined Records](python_execution_evidence/08_Quarantined_Records.png)

### Evidence 09 - Cleaned Datasets

Verification of validated customer, branch,
account and transaction datasets.

![Cleaned Datasets](python_execution_evidence/09_Cleaned_Datasets.png)

### Evidence 10 - Detection Execution

Execution of all seven suspicious activity
detection rules.

![Detection Execution](python_execution_evidence/10_Detection_Execution.png)

### Evidence 11 - Risk Scoring

Transaction-level risk score aggregation,
risk classification and suspicious activity analysis.

![Risk Scoring](python_execution_evidence/11_Risk_Scoring.png)

### Evidence 12 - Rule Detection Summary

Verification of 208 rule-level alerts.

![Rule Detection Summary](python_execution_evidence/12_Rule_Detection_Summary.png)

### Evidence 13 - Controlled Scenario Validation

All seven injected suspicious activity scenarios
were successfully detected.

![Scenario Validation](python_execution_evidence/13_Scenario_Validation.png)

### Evidence 14 - Generated Reports

Verification of generated ETL reports,
execution logs and detection reports.

![Generated Reports](python_execution_evidence/14_Generated_Reports.png)

### Evidence 15 - GitHub Contribution

Feature branch, implementation commits and
repository synchronization evidence.

![GitHub Contribution](python_execution_evidence/15_GitHub_Contribution.png)

## 3. Execution Results Summary

| Metric | Result |
|---|---:|
| Raw datasets | 4 |
| Raw records | 32220 |
| Cleaned datasets | 4 |
| Valid records | 31771 |
| Rejected records | 449 |
| Data quality issues | 494 |
| Record acceptance rate | 98.61% |
| Valid transactions | 29561 |
| Detection rules | 7 |
| Rule-level alerts | 208 |
| Controlled scenarios passed | 7/7 |
| Generated reports and logs | 12 |
| Python implementation scripts | 6 |
| Execution screenshots | 15 |

## 4. GitHub Implementation History

Feature branch:

    feature/python-etl-detection

| Commit | Contribution |
|---|---|
| 7bd61f7 | Synthetic dataset generation |
| 6da902e | Python ETL implementation |
| 5aa9067 | Detection and risk scoring implementation |

## 5. Pending Execution Evidence

Additional screenshots will be collected for:

- Formal automated ETL testing.
- Formal detection rule testing.
- Dataset reproducibility testing.
- ETL idempotency verification.
- Live incident handling.
- Failure recovery testing.
- False-positive analysis.
- Technical documentation verification.
- Final GitHub synchronization.
- Pull request submission.

## 6. Evidence Limitations

The screenshots demonstrate completed implementation
and execution activities.

Controlled scenario validation does not establish
real-world fraud detection accuracy.

Formal testing and downstream integration verification
remain pending.

## Additional Python Testing and Documentation Evidence

| No. | Execution Evidence | Screenshot |
|---:|---|---|
| 16 | ETL Automated Testing | [View screenshot](python_execution_evidence/16_ETL_Automated_Testing.png) |
| 17 | ETL Test Report Verification | [View screenshot](python_execution_evidence/17_ETL_Test_Report_Verification.png) |
| 18 | Detection Automated Testing | [View screenshot](python_execution_evidence/18_Detection_Automated_Testing.png) |
| 19 | Detection Test Report Verification | [View screenshot](python_execution_evidence/19_Detection_Test_Report_Verification.png) |
| 20 | Dataset Reproducibility Test | [View screenshot](python_execution_evidence/20_Dataset_Reproducibility_Test.png) |
| 21 | ETL Idempotency Test | [View screenshot](python_execution_evidence/21_ETL_Idempotency_Test.png) |
| 22 | Live Incident Testing | [View screenshot](python_execution_evidence/22_Live_Incident_Testing.png) |
| 23 | ETL Failure Recovery Test | [View screenshot](python_execution_evidence/23_ETL_Failure_Recovery_Test.png) |
| 24 | Dashboard Reconciliation Test | [View screenshot](python_execution_evidence/24_Dashboard_Reconciliation_Test.png) |
| 25 | False Positive Analysis | [View screenshot](python_execution_evidence/25_False_Positive_Analysis.png) |
| 26 | R07 Threshold Sensitivity | [View screenshot](python_execution_evidence/26_R07_Threshold_Sensitivity.png) |
| 27 | Python Integration Handover | [View screenshot](python_execution_evidence/27_Python_Integration_Handover.png) |
| 28 | Consolidated Automated Testing | [View screenshot](python_execution_evidence/28_Consolidated_Automated_Testing.png) |
| 29 | Consolidated Testing Summary | [View screenshot](python_execution_evidence/29_Consolidated_Testing_Summary.png) |
| 30 | Python Testing Documentation | [View screenshot](python_execution_evidence/30_Python_Testing_Documentation.png) |

## Final Python Validation Status

- Automated tests: 51/51 passed.
- Dataset reproducibility: 4/4 passed.
- ETL idempotency: 7/7 passed.
- Controlled detection scenarios: 7/7 passed.
- Individual execution screenshots: 30.
- SQL and Power BI integration: Pending team verification.

## Post-Review Validation Evidence

All 52 automated tests passed in 19.080 seconds.

![Post-review evidence](python_execution_evidence/31_Post_Review_Regression_Testing.png)

![Post-review evidence](python_execution_evidence/32_Post_Review_Test_Report.png)
