# Banking Transaction Intelligence System

## HCL Model Hackathon – Day 02

**Project:** Transaction Monitoring and Suspicious Activity Investigation System

### Overview

A banking transaction intelligence solution designed to process banking data, identify unusual transaction patterns, generate suspicious activity alerts and provide transaction monitoring insights.

### Technology Stack

- Python
- Pandas
- MySQL
- SQL
- Power BI

### Project Workflow

1. Banking data ingestion
2. Data cleaning and validation using Python
3. MySQL database design and loading
4. SQL-based transaction investigation
5. Suspicious activity detection using seven rules
6. Risk classification and alert generation
7. Interactive Power BI dashboard

### Team Responsibilities

- Karunesh – Team Leadership and SQL Investigation
- Deekshith – Python ETL and Detection Engine
- Ankith – MySQL Database Design
- Kushi – Power BI Dashboard
- Prajana BR – Testing, Validation and Documentation

### Detection Rules

- R01 – High-value transactions
- R02 – Multiple transactions within 10 minutes
- R03 – More than 10 transactions per day
- R04 – Distant transaction locations within a short interval
- R05 – Repeated failed transactions followed by success
- R06 – Transactions from inactive or blocked accounts
- R07 – Unusually high debit activity compared with historical behaviour

### Final Deliverables

- Python ETL pipeline
- Cleaned datasets
- MySQL database
- SQL investigation queries
- Suspicious activity detection engine
- Risk classification report
- Power BI dashboard
- Testing and project documentation

**Note:** Suspicious activity alerts indicate transactions requiring further investigation and do not establish confirmed fraud.
