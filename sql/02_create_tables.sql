
USE banking_transaction_system;

-- 1. CUSTOMER MASTER
CREATE TABLE IF NOT EXISTS Customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone_number VARCHAR(20),
    city VARCHAR(50),
    state VARCHAR(50),
    registration_date DATE
);

-- 2. BRANCH MASTER
CREATE TABLE IF NOT EXISTS Branches (
    branch_id VARCHAR(20) PRIMARY KEY,
    branch_name VARCHAR(100) NOT NULL,
    city VARCHAR(50),
    state VARCHAR(50),
    branch_manager VARCHAR(100)
);

-- 3. ACCOUNT MASTER
CREATE TABLE IF NOT EXISTS Accounts (
    account_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL,
    branch_id VARCHAR(20),
    account_type VARCHAR(20),
    account_open_date DATE,
    account_status VARCHAR(20),
    available_balance DECIMAL(15,2),

    CONSTRAINT fk_account_customer
        FOREIGN KEY (customer_id)
        REFERENCES Customers(customer_id),

    CONSTRAINT fk_account_branch
        FOREIGN KEY (branch_id)
        REFERENCES Branches(branch_id)
);

-- 4. TRANSACTION LOGS
CREATE TABLE IF NOT EXISTS Transactions (
    transaction_id VARCHAR(30) PRIMARY KEY,
    account_id VARCHAR(20) NOT NULL,
    transaction_date DATE,
    transaction_time TIME,
    transaction_type VARCHAR(20),
    transaction_amount DECIMAL(15,2),
    transaction_mode VARCHAR(20),
    merchant_name VARCHAR(100),
    transaction_location VARCHAR(100),
    transaction_status VARCHAR(20),

    CONSTRAINT fk_transaction_account
        FOREIGN KEY (account_id)
        REFERENCES Accounts(account_id)
);

-- Verify tables
SHOW TABLES;



USE banking_transaction_system;

-- Account type validation
ALTER TABLE Accounts
ADD CONSTRAINT chk_account_type
CHECK (account_type IN ('Savings', 'Current'));

-- Account status validation
ALTER TABLE Accounts
ADD CONSTRAINT chk_account_status
CHECK (account_status IN ('Active', 'Inactive', 'Blocked'));

-- Transaction type validation
ALTER TABLE Transactions
ADD CONSTRAINT chk_transaction_type
CHECK (transaction_type IN ('Credit', 'Debit'));

-- Transaction mode validation
ALTER TABLE Transactions
ADD CONSTRAINT chk_transaction_mode
CHECK (transaction_mode IN ('UPI', 'ATM', 'NEFT', 'IMPS', 'Card'));

-- Transaction status validation
ALTER TABLE Transactions
ADD CONSTRAINT chk_transaction_status
CHECK (transaction_status IN ('Success', 'Failed', 'Pending'));



-- Indexes for faster transaction investigation

CREATE INDEX idx_account_customer
ON Accounts(customer_id);

CREATE INDEX idx_account_branch
ON Accounts(branch_id);

CREATE INDEX idx_transaction_date
ON Transactions(transaction_date);

CREATE INDEX idx_transaction_account_date
ON Transactions(account_id, transaction_date);

CREATE INDEX idx_transaction_status
ON Transactions(transaction_status);

CREATE INDEX idx_transaction_mode
ON Transactions(transaction_mode);
