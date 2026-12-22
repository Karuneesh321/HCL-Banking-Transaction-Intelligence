USE banking_transaction_system;

-- 01. Expected row counts: each table reports its own PASS/FAIL.
SELECT 'Customers' AS table_name,COUNT(*) AS actual_records,1000 AS expected_records,IF(COUNT(*)=1000,'PASS','FAIL') AS validation FROM Customers
UNION ALL SELECT 'Branches',COUNT(*),20,IF(COUNT(*)=20,'PASS','FAIL') FROM Branches
UNION ALL SELECT 'Accounts',COUNT(*),1190,IF(COUNT(*)=1190,'PASS','FAIL') FROM Accounts
UNION ALL SELECT 'Transactions',COUNT(*),29561,IF(COUNT(*)=29561,'PASS','FAIL') FROM Transactions;

-- 02. Primary-key uniqueness and completeness. PKs should also be enforced by the DDL.
SELECT 'Customers.customer_id' AS key_name,COUNT(*)-COUNT(customer_id) AS null_keys,COUNT(*)-COUNT(DISTINCT customer_id) AS duplicate_keys,IF(COUNT(*)=COUNT(DISTINCT customer_id) AND SUM(customer_id IS NULL)=0,'PASS','FAIL') AS validation FROM Customers
UNION ALL SELECT 'Branches.branch_id',COUNT(*)-COUNT(branch_id),COUNT(*)-COUNT(DISTINCT branch_id),IF(COUNT(*)=COUNT(DISTINCT branch_id) AND COUNT(branch_id)=COUNT(*),'PASS','FAIL') FROM Branches
UNION ALL SELECT 'Accounts.account_id',COUNT(*)-COUNT(account_id),COUNT(*)-COUNT(DISTINCT account_id),IF(COUNT(*)=COUNT(DISTINCT account_id) AND COUNT(account_id)=COUNT(*),'PASS','FAIL') FROM Accounts
UNION ALL SELECT 'Transactions.transaction_id',COUNT(*)-COUNT(transaction_id),COUNT(*)-COUNT(DISTINCT transaction_id),IF(COUNT(*)=COUNT(DISTINCT transaction_id) AND COUNT(transaction_id)=COUNT(*),'PASS','FAIL') FROM Transactions;

-- 03. Referential integrity. NULL branch_id is permitted and excluded from branch-orphan failures.
SELECT 'Account to customer' AS relationship_name,COUNT(*) AS orphan_rows,IF(COUNT(*)=0,'PASS','FAIL') AS validation
FROM Accounts a LEFT JOIN Customers c ON c.customer_id=a.customer_id WHERE c.customer_id IS NULL
UNION ALL SELECT 'Account to non-NULL branch',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL')
FROM Accounts a LEFT JOIN Branches b ON b.branch_id=a.branch_id WHERE a.branch_id IS NOT NULL AND b.branch_id IS NULL
UNION ALL SELECT 'Transaction to account',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL')
FROM Transactions t LEFT JOIN Accounts a ON a.account_id=t.account_id WHERE a.account_id IS NULL;

-- 04. Account and transaction category validity. Details list each unexpected value.
SELECT 'Account status' AS category_name,COUNT(*) AS invalid_rows,IF(COUNT(*)=0,'PASS','FAIL') AS validation FROM Accounts WHERE account_status IS NULL OR account_status NOT IN ('Active','Inactive','Blocked')
UNION ALL SELECT 'Account type',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Accounts WHERE account_type IS NULL OR account_type NOT IN ('Savings','Current')
UNION ALL SELECT 'Transaction type',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Transactions WHERE transaction_type IS NULL OR transaction_type NOT IN ('Credit','Debit')
UNION ALL SELECT 'Transaction mode',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Transactions WHERE transaction_mode IS NULL OR transaction_mode NOT IN ('UPI','ATM','NEFT','IMPS','Card')
UNION ALL SELECT 'Transaction status',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Transactions WHERE transaction_status IS NULL OR transaction_status NOT IN ('Success','Failed','Pending');

-- 05. Important required fields: explicit zero/FAIL result for each field.
SELECT 'Customers.customer_name' AS field_name,COUNT(*) AS null_rows,IF(COUNT(*)=0,'PASS','FAIL') AS validation FROM Customers WHERE customer_name IS NULL
UNION ALL SELECT 'Branches.branch_name',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Branches WHERE branch_name IS NULL
UNION ALL SELECT 'Accounts.customer_id',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Accounts WHERE customer_id IS NULL
UNION ALL SELECT 'Accounts.account_type',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Accounts WHERE account_type IS NULL
UNION ALL SELECT 'Accounts.account_status',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Accounts WHERE account_status IS NULL
UNION ALL SELECT 'Transactions.account_id',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Transactions WHERE account_id IS NULL
UNION ALL SELECT 'Transactions.transaction_date',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Transactions WHERE transaction_date IS NULL
UNION ALL SELECT 'Transactions.transaction_time',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Transactions WHERE transaction_time IS NULL
UNION ALL SELECT 'Transactions.transaction_type',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Transactions WHERE transaction_type IS NULL
UNION ALL SELECT 'Transactions.transaction_amount',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Transactions WHERE transaction_amount IS NULL
UNION ALL SELECT 'Transactions.transaction_mode',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Transactions WHERE transaction_mode IS NULL
UNION ALL SELECT 'Transactions.transaction_status',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL') FROM Transactions WHERE transaction_status IS NULL;

-- 06. Inspect actual database structure and declared key relationships.
SELECT TABLE_NAME,COLUMN_NAME,COLUMN_TYPE,IS_NULLABLE,COLUMN_KEY,EXTRA
FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME,ORDINAL_POSITION;
SELECT TABLE_NAME,COLUMN_NAME,CONSTRAINT_NAME,REFERENCED_TABLE_NAME,REFERENCED_COLUMN_NAME
FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME,CONSTRAINT_NAME,ORDINAL_POSITION;

-- 07. Inspect primary, unique, foreign-key-supporting and secondary indexes.
SELECT TABLE_NAME,INDEX_NAME,NON_UNIQUE,SEQ_IN_INDEX,COLUMN_NAME
FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME,INDEX_NAME,SEQ_IN_INDEX;
