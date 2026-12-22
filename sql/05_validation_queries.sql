
USE banking_transaction_system;

-- Record counts
SELECT 'Customers' AS table_name, COUNT(*) AS total_records
FROM Customers
UNION ALL
SELECT 'Branches', COUNT(*) FROM Branches
UNION ALL
SELECT 'Accounts', COUNT(*) FROM Accounts
UNION ALL
SELECT 'Transactions', COUNT(*) FROM Transactions;

-- Verify primary and foreign key relationships
SELECT
    TABLE_NAME,
    COLUMN_NAME,
    CONSTRAINT_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = DATABASE()
ORDER BY TABLE_NAME, CONSTRAINT_NAME;

-- Check orphan account customers
SELECT COUNT(*) AS orphan_customers
FROM Accounts a
LEFT JOIN Customers c ON a.customer_id = c.customer_id
WHERE c.customer_id IS NULL;

-- Check orphan account branches
SELECT COUNT(*) AS orphan_branches
FROM Accounts a
LEFT JOIN Branches b ON a.branch_id = b.branch_id
WHERE b.branch_id IS NULL;

-- Check orphan transactions
SELECT COUNT(*) AS orphan_transactions
FROM Transactions t
LEFT JOIN Accounts a ON t.account_id = a.account_id
WHERE a.account_id IS NULL;
