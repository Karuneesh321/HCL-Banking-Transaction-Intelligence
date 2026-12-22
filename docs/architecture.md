
# Banking Transaction Intelligence
## MySQL Database Architecture

### 1. Project Overview
This project uses MySQL to store and manage banking transaction data. The database contains four main tables: Customers, Branches, Accounts, and Transactions.

### 2. Database Tables

#### Customers
| Column | Data Type |
|---|---|
| customer_id | VARCHAR |
| customer_name | VARCHAR |
| email | VARCHAR |
| phone_number | VARCHAR |
| city | VARCHAR |
| state | VARCHAR |
| registration_date | DATE |

#### Branches
| Column | Data Type |
|---|---|
| branch_id | VARCHAR |
| branch_name | VARCHAR |
| city | VARCHAR |
| state | VARCHAR |
| branch_manager | VARCHAR |

#### Accounts
| Column | Data Type |
|---|---|
| account_id | VARCHAR |
| customer_id | VARCHAR |
| branch_name | VARCHAR |
| branch_id | VARCHAR |
| account_type | VARCHAR |
| account_open_date | DATE |
| account_status | VARCHAR |
| available_balance | DECIMAL |

#### Transactions
| Column | Data Type |
|---|---|
| transaction_id | VARCHAR |
| account_id | VARCHAR |
| transaction_date | DATE |
| transaction_time | TIME |
| transaction_type | VARCHAR |
| transaction_amount | DECIMAL |
| transaction_mode | VARCHAR |
| merchant_name | VARCHAR |
| transaction_location | VARCHAR |
| transaction_status | VARCHAR |

### 3. Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ACCOUNTS : owns
    BRANCHES ||--o{ ACCOUNTS : manages
    ACCOUNTS ||--o{ TRANSACTIONS : contains

    CUSTOMERS {
        VARCHAR customer_id PK
        VARCHAR customer_name
        VARCHAR email
        VARCHAR phone_number
        VARCHAR city
        VARCHAR state
        DATE registration_date
    }

    BRANCHES {
        VARCHAR branch_id PK
        VARCHAR branch_name
        VARCHAR city
        VARCHAR state
        VARCHAR branch_manager
    }

    ACCOUNTS {
        VARCHAR account_id PK
        VARCHAR customer_id FK
        VARCHAR branch_id FK
        VARCHAR branch_name
        VARCHAR account_type
        DATE account_open_date
        VARCHAR account_status
        DECIMAL available_balance
    }

    TRANSACTIONS {
        VARCHAR transaction_id PK
        VARCHAR account_id FK
        DATE transaction_date
        TIME transaction_time
        VARCHAR transaction_type
        DECIMAL transaction_amount
        VARCHAR transaction_mode
        VARCHAR merchant_name
        VARCHAR transaction_location
        VARCHAR transaction_status
    }
```

**Note:** The primary keys and foreign-key relationships shown above represent the proposed database design based on the CSV structure. Verify them against your actual MySQL constraints.

### 4. Relationships
- Customers to Accounts: One customer can own multiple accounts.
- Branches to Accounts: One branch can manage multiple accounts.
- Accounts to Transactions: One account can have multiple transactions.

### 5. Technology Used
- MySQL 8.0
- MySQL Workbench
- SQL
- Git and GitHub
