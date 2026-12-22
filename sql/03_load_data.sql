
-- BANKING TRANSACTION SYSTEM

--
-- The loads data in this order:
-- 1. Branches
-- 2. Customers
-- 3. Accounts
-- 4. Transactions
--
-- It validates CSV row counts and uses one transaction.
-- If an import fails, the transaction is rolled back.

USE banking_transaction_system;

SELECT DATABASE() AS current_database;
