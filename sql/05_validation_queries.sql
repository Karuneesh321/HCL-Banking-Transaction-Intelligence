
USE banking_transaction_system;

-- 1. Validate expected record counts
SELECT 'Customers' AS table_name,
       COUNT(*) AS actual_records,
       1000 AS expected_records,
       IF(COUNT(*) = 1000, 'PASS', 'FAIL') AS validation
FROM Customers

UNION ALL

SELECT 'Branches', COUNT(*), 20,
       IF(COUNT(*) = 20, 'PASS', 'FAIL')
FROM Branches

UNION ALL

SELECT 'Accounts', COUNT(*), 1190,
       IF(COUNT(*) = 1190, 'PASS', 'FAIL')
FROM Accounts

UNION ALL

SELECT 'Transactions', COUNT(*), 29561,
       IF(COUNT(*) = 29561, 'PASS', 'FAIL')
FROM Transactions;


-- 2. Display primary and foreign key relationships
SELECT TABLE_NAME,
       COLUMN_NAME,
       CONSTRAINT_NAME,
       REFERENCED_TABLE_NAME,
       REFERENCED_COLUMN_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = DATABASE()
ORDER BY TABLE_NAME, CONSTRAINT_NAME;


-- 3. Check accounts without customers
SELECT COUNT(*) AS accounts_without_customers
FROM Accounts a
LEFT JOIN Customers c
ON a.customer_id = c.customer_id
WHERE c.customer_id IS NULL;


-- 4. Check accounts without branches
SELECT COUNT(*) AS accounts_without_branches
FROM Accounts a
LEFT JOIN Branches b
ON a.branch_id = b.branch_id
WHERE a.branch_id IS NOT NULL
AND b.branch_id IS NULL;


-- 5. Check transactions without accounts
SELECT COUNT(*) AS transactions_without_accounts
FROM Transactions t
LEFT JOIN Accounts a
ON t.account_id = a.account_id
WHERE a.account_id IS NULL;
