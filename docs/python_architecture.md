# Python System Architecture

**Project:** Banking Transaction Intelligence  
**Contributor:** Deekshith R  
**Date:** 22 December 2026  
**Module:** Python ETL and Suspicious Activity Detection

## 1. Architecture Overview

The system follows a modular data processing architecture
that integrates synthetic dataset generation, data
validation, suspicious activity detection, risk scoring
and investigation reporting.

The Python implementation provides validated datasets
and analytical reports for downstream MySQL, SQL and
Power BI integration.

## 2. End-to-End System Architecture

```mermaid
flowchart TD
    A[Synthetic Dataset Generator] --> B[Raw CSV Datasets]
    B --> C[Data Extraction and Profiling]
    C --> D[Cleaning and Standardization]
    D --> E[Business Rule Validation]
    E --> F{Record Classification}
    F -->|Valid| G[Cleaned Datasets]
    F -->|Invalid or Incomplete| H[Quarantine]
    E --> I[Data Quality Reports]
    G --> J[Python Detection Engine]
    G --> K[MySQL Database]
    J --> L[Seven Detection Rules]
    L --> M[Risk Scoring]
    M --> N[Investigation Reports]
    K -.-> O[SQL Investigation]
    O -.-> P[Power BI Dashboard]
    N -.-> P
```

Solid connections within the Python workflow represent
implemented processing stages.

Downstream MySQL, SQL and Power BI integration requires
team-level verification.

## 3. Architectural Layers

| Layer | Component | Responsibility |
|---|---|---|
| 1 | Data Generation | Generate synthetic banking datasets |
| 2 | Raw Data Storage | Store original CSV datasets |
| 3 | Extraction | Load, inspect and validate schemas |
| 4 | Transformation | Clean and standardize records |
| 5 | Validation | Enforce business rules and references |
| 6 | Cleaned Data Storage | Store validated datasets |
| 7 | Detection | Execute suspicious activity rules |
| 8 | Risk Scoring | Aggregate and classify transaction risk |
| 9 | Reporting | Generate investigation and audit reports |
| 10 | Integration | Support MySQL, SQL and Power BI |

## 4. Python Module Architecture

```mermaid
flowchart LR
    A[generate_data.py] --> B[data/raw]
    B --> C[load_data.py]
    C --> D[clean_data.py]
    E[pipeline.py] --> C
    E --> D
    D --> F[data/cleaned]
    E --> G[ETL Reports]
    F --> H[detection_rules.py]
    H --> I[risk_scoring.py]
    I --> J[Detection Reports]
```

## 5. Dataset Relationships

```mermaid
erDiagram
    CUSTOMERS ||--o{ ACCOUNTS : owns
    BRANCHES ||--o{ ACCOUNTS : manages
    ACCOUNTS ||--o{ TRANSACTIONS : records

    CUSTOMERS {
        string customer_id PK
        string customer_name
        string email
        string phone_number
        string city
        string state
        date registration_date
    }

    BRANCHES {
        string branch_id PK
        string branch_name
        string city
        string state
        string branch_manager
    }

    ACCOUNTS {
        string account_id PK
        string customer_id FK
        string branch_id FK
        string branch_name
        string account_type
        date account_open_date
        string account_status
        decimal available_balance
    }

    TRANSACTIONS {
        string transaction_id PK
        string account_id FK
        date transaction_date
        time transaction_time
        string transaction_type
        decimal transaction_amount
        string transaction_mode
        string merchant_name
        string transaction_location
        string transaction_status
    }
```

This diagram represents the intended logical relationships
of the validated datasets. Physical MySQL constraints
are implemented by the database integration module.

## 6. Detection Engine Architecture

```mermaid
flowchart TD
    A[Validated Transactions and Accounts] --> B[Chronological Sorting]
    B --> R1[R01 High Value]
    B --> R2[R02 Rapid Transactions]
    B --> R3[R03 Daily Frequency]
    B --> R4[R04 Geographical Inconsistency]
    B --> R5[R05 Failure Followed by Success]
    B --> R6[R06 Restricted Account]
    B --> R7[R07 Historical Debit Deviation]
    R1 --> C[Rule Alerts]
    R2 --> C
    R3 --> C
    R4 --> C
    R5 --> C
    R6 --> C
    R7 --> C
    C --> D[Remove Duplicate Transaction Rule Pairs]
    D --> E[Aggregate Risk Scores]
    E --> F[Cap Score at 100]
    F --> G{Risk Classification}
    G --> H[Low Risk]
    G --> I[Medium Risk]
    G --> J[High Risk]
    H --> K[Transaction Risk Report]
    I --> K
    J --> K
    K --> L[Investigation and Dashboard Integration]
```

## 7. Data Processing Reconciliation

```mermaid
flowchart TD
    A[Raw Records: 32220] --> B[Valid Records: 31771]
    A --> C[Rejected Records: 449]
    C --> D[Invalid Records: 394]
    C --> E[Incomplete Records: 55]
    B --> F[Customers: 1000]
    B --> G[Branches: 20]
    B --> H[Accounts: 1190]
    B --> I[Transactions: 29561]
    I --> J[Detection Engine]
    J --> K[Rule-Level Alerts: 208]
    J --> L[Controlled Scenarios Passed: 7 of 7]
```

## 8. Directory Architecture

    HCL-Banking-Transaction-Intelligence/
    |
    |-- data/
    |   |-- raw/
    |   |-- cleaned/
    |   |-- reports/
    |
    |-- src/
    |   |-- etl/
    |   |   |-- generate_data.py
    |   |   |-- load_data.py
    |   |   |-- clean_data.py
    |   |   |-- pipeline.py
    |   |
    |   |-- detection/
    |       |-- detection_rules.py
    |       |-- risk_scoring.py
    |
    |-- docs/
    |-- sql/
    |-- tests/
    |-- requirements.txt
    |-- README.md

The directory structure includes shared team modules.
This document focuses on the Python contribution.

## 9. Integration Interfaces

| Source | Destination | Interface |
|---|---|---|
| Dataset Generator | ETL Pipeline | Raw CSV files |
| ETL Pipeline | Detection Engine | Cleaned CSV files |
| ETL Pipeline | MySQL | Validated CSV files |
| Detection Engine | Risk Scoring | Rule-level alert records |
| Risk Scoring | Dashboard | Transaction risk reports |
| Detection Engine | Investigation | Rule-level alert reports |
| MySQL | SQL Investigation | Relational database |

## 10. Architectural Design Principles

- Modular separation of responsibilities.
- Preservation of original raw datasets.
- Referential integrity validation.
- Traceable data-quality reporting.
- Explainable rule-based detection.
- Transaction-level risk aggregation.
- Separation of alerts from confirmed fraud.
- Reproducible synthetic data generation using a fixed seed.
- Independent feature-branch development.

## 11. Architecture Limitations

- Current processing uses batch CSV files.
- Real-time banking transaction streaming is not implemented.
- Detection thresholds are project-specific.
- Complete multi-file exports are not atomic.
- Formal failure recovery testing remains pending.
- MySQL and dashboard integration require team verification.
- Production-level security and scalability are outside
  the current Python implementation scope.

## 12. Conclusion

The modular architecture connects data generation,
ETL processing, suspicious activity detection and
risk scoring through well-defined processing stages.

The Python implementation produces validated datasets
and investigation-ready reports for downstream
database and dashboard integration.

