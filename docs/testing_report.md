
# MySQL Database Testing Report
## Banking Transaction Intelligence Hackathon 2026

### 1. Objective
To verify MySQL database connectivity, table structures, primary keys, indexes and record counts.

### 2. Database Information
- Database Name: banking_transaction_system
- Database Version: MySQL 8.0
- Tool: MySQL Command Line

### 3. Tables Verified
1. Customers
2. Branches
3. Accounts
4. Transactions

### 4. Record Count Validation

| Table | Records |
|---|---:|
| Customers | 1000 |
| Branches | 20 |
| Accounts | 1190 |
| Transactions | 29561 |

### 5. Testing Performed

| Test | Description | Result |
|---|---|---|
| TC01 | Database connectivity | Passed |
| TC02 | Verify database tables | Passed |
| TC03 | Check Customers structure | Passed |
| TC04 | Check Branches structure | Passed |
| TC05 | Check Accounts structure | Passed |
| TC06 | Check Transactions structure | Passed |
| TC07 | Verify primary keys | Passed |
| TC08 | Validate record counts | Passed |

### 6. SQL Commands Used

```sql
SHOW DATABASES;
USE banking_transaction_system;
SHOW TABLES;

DESCRIBE customers;
DESCRIBE branches;
DESCRIBE accounts;
DESCRIBE transactions;

SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM branches;
SELECT COUNT(*) FROM accounts;
SELECT COUNT(*) FROM transactions;
```

### 7. Conclusion
Successfully verified the MySQL database, all four table structures, primary keys, indexes and record counts. The database contains 31,771 records across the four tables.
