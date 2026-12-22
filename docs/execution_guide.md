
# Banking Transaction Intelligence – MySQL Execution Guide

## 1. Prerequisites

- Python 3 installed
- MySQL Server installed and running
- MySQL Workbench
- Project repository downloaded

## 2. Install Python Dependencies

Open PowerShell in the project root directory.

Run:

```bash
python -m pip install -r requirements.txt
```

## 3. Create the Database

Open MySQL Workbench and connect to MySQL.

Execute:

```sql
SOURCE sql/01_create_database.sql;
SOURCE sql/02_create_tables.sql;
```

## 4. Import Banking Data

Run this command from the project root:

```bash
python src/import_banking_data.py
```

Enter your MySQL root password when prompted.

The importer loads:

| Table | Expected Records |
|---|---:|
| Customers | 1,000 |
| Branches | 20 |
| Accounts | 1,190 |
| Transactions | 29,561 |
| **Total** | **31,771** |

## 5. Validate the Database

Run:

```bash
python src/validate_database.py
```

This checks expected record counts and foreign-key relationships.

## 6. Perform Final Database Audit

Run:

```bash
python src/final_database_audit.py
```

This checks:

- Individual table record counts
- Primary keys
- Foreign keys

## 7. Run SQL Validation Queries

Open MySQL Workbench and execute:

```sql
SOURCE sql/05_validation_queries.sql;
```

## 8. Expected Result

All four tables should contain their expected records.

All primary keys and foreign keys should be present, and relationship checks should report zero orphan records.

## 9. Troubleshooting

- **Access denied:** Check your MySQL username and password.
- **Connection refused:** Ensure MySQL Server is running.
- **Module not found:** Run `python -m pip install -r requirements.txt`.
- **CSV not found:** Check that cleaned CSV files are inside `data/cleaned/`.
- **Duplicate records:** Check existing table counts before importing again.
