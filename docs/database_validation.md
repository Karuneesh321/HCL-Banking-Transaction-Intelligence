# MySQL Database Validation Report

## Banking Transaction Intelligence

**Module:** MySQL Database Testing  
**Responsible Member:** Prajna BR  
**Database Developer:** Ankith  
**Status:** Preparation in Progress

---

## 1. Objective

The objective of database validation is to verify that the Banking_Transaction_System database is created correctly, tables are properly structured, relationships are maintained, and cleaned banking records are loaded accurately.

## 2. Database Components

The database is expected to contain the following tables:

| Table | Purpose |
|---|---|
| Customers | Stores customer information |
| Accounts | Stores customer account information |
| Branches | Stores bank branch information |
| Transactions | Stores banking transaction records |

*The actual schema will be checked against Ankith's implementation.*

## 3. Database Test Cases

| Test ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| DB01 | Verify database creation | Database exists successfully | Not Run |
| DB02 | Verify Customers table | Table exists with expected columns | Not Run |
| DB03 | Verify Accounts table | Table exists with expected columns | Not Run |
| DB04 | Verify Branches table | Table exists with expected columns | Not Run |
| DB05 | Verify Transactions table | Table exists with expected columns | Not Run |
| DB06 | Verify primary keys | Primary keys are correctly defined | Not Run |
| DB07 | Verify foreign keys | Relationships are correctly maintained | Not Run |
| DB08 | Check duplicate primary keys | Duplicate keys are rejected | Not Run |
| DB09 | Check orphan records | Invalid references are identified | Not Run |
| DB10 | Verify data loading | Cleaned records are loaded correctly | Not Run |
| DB11 | Compare CSV and database counts | Counts match after reconciliation | Not Run |
| DB12 | Verify indexes and constraints | Expected indexes and constraints exist | Not Run |

## 4. Record Count Validation

The following record counts will be compared:

| Table | Cleaned CSV Count | MySQL Count | Status |
|---|---|---|---|
| Customers | Pending | Pending | Not Run |
| Accounts | Pending | Pending | Not Run |
| Branches | Pending | Pending | Not Run |
| Transactions | Pending | Pending | Not Run |

## 5. Referential Integrity Testing

The following relationships will be verified:

1. Accounts should reference valid customers.
2. Transactions should reference valid accounts.
3. Branch references should point to valid branches wherever applicable.

Expected Result: No unexpected orphan records should exist.

## 6. SQL Validation Queries

The following queries can be adapted after confirming the actual table and column names.

### Check database tables

SHOW TABLES;

### Check customer record count

SELECT COUNT(*) FROM Customers;

### Check account record count

SELECT COUNT(*) FROM Accounts;

### Check branch record count

SELECT COUNT(*) FROM Branches;

### Check transaction record count

SELECT COUNT(*) FROM Transactions;

### Check duplicate primary key values

SELECT account_id, COUNT(*)
FROM Accounts
GROUP BY account_id
HAVING COUNT(*) > 1;

### Check transactions with invalid account references

SELECT t.*
FROM Transactions t
LEFT JOIN Accounts a ON t.account_id = a.account_id
WHERE a.account_id IS NULL;

*Note: Adjust identifiers and table names to match the final database schema.*

## 7. Validation Evidence

The following evidence will be collected:

- Database creation screenshot.
- Table structure screenshots.
- Record count query outputs.
- Primary and foreign key validation results.
- CSV versus MySQL comparison results.

## 8. Final Testing Summary

| Metric | Result |
|---|---|
| Total database test cases | 12 |
| Passed | Pending |
| Failed | Pending |
| Blocked | Pending |
| Not Run | 12 |

## 9. Conclusion

Database validation ensures that banking information is stored accurately and relationships between customers, accounts, branches and transactions are maintained correctly.

Final testing results will be recorded after examining Ankith's actual database implementation.

**Final Status:** Pending actual execution.