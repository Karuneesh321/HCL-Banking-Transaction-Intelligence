
# Banking Transaction Intelligence
## MySQL Database Testing Report

### 1. Objective
To verify the database structure, table creation, relationships, data integrity, and SQL query execution.

### 2. Tables Tested
1. Customers
2. Branches
3. Accounts
4. Transactions

### 3. Test Cases

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC01 | Verify Customers table | Table exists |
| TC02 | Verify Branches table | Table exists |
| TC03 | Verify Accounts table | Table exists |
| TC04 | Verify Transactions table | Table exists |
| TC05 | Check customer_id | Correct customer references |
| TC06 | Check branch_id | Correct branch references |
| TC07 | Check account_id | Correct account references |
| TC08 | Execute SELECT queries | Records retrieved successfully |
| TC09 | Check duplicate primary keys | Duplicate entries rejected |
| TC10 | Verify table relationships | Foreign key constraints work |

### 4. SQL Queries Used

```sql
SHOW TABLES;

DESCRIBE Customers;
DESCRIBE Branches;
DESCRIBE Accounts;
DESCRIBE Transactions;

SELECT * FROM Customers LIMIT 10;
SELECT * FROM Branches LIMIT 10;
SELECT * FROM Accounts LIMIT 10;
SELECT * FROM Transactions LIMIT 10;

SELECT COUNT(*) FROM Customers;
SELECT COUNT(*) FROM Branches;
SELECT COUNT(*) FROM Accounts;
SELECT COUNT(*) FROM Transactions;
```

### 5. Testing Results

Testing was performed to verify table structures, database connectivity, SQL query execution, and data relationships.

Actual test results should be recorded after executing the queries in MySQL Workbench.

### 6. Conclusion

The testing report documents the validation process for the MySQL database used in the Banking Transaction Intelligence project.
