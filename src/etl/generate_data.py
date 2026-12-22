
import random
from pathlib import Path
from datetime import datetime, timedelta

import pandas as pd

# ==================================================
# 1. CONFIGURATION
# ==================================================

random.seed(42)

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

NUM_CUSTOMERS = 1000
NUM_BRANCHES = 20
NUM_ACCOUNTS = 1200
NUM_TRANSACTIONS = 30000

START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 11, 30, 23, 59, 59)

locations = [
    ("Bengaluru", "Karnataka"),
    ("Mysuru", "Karnataka"),
    ("Belagavi", "Karnataka"),
    ("Hubballi", "Karnataka"),
    ("Mangaluru", "Karnataka"),
    ("Mumbai", "Maharashtra"),
    ("Pune", "Maharashtra"),
    ("Nagpur", "Maharashtra"),
    ("Hyderabad", "Telangana"),
    ("Chennai", "Tamil Nadu"),
    ("Coimbatore", "Tamil Nadu"),
    ("Kochi", "Kerala"),
    ("Thiruvananthapuram", "Kerala"),
    ("Delhi", "Delhi"),
    ("Jaipur", "Rajasthan"),
    ("Ahmedabad", "Gujarat"),
    ("Surat", "Gujarat"),
    ("Kolkata", "West Bengal"),
    ("Lucknow", "Uttar Pradesh"),
    ("Patna", "Bihar")
]

first_names = [
    "Aarav", "Arjun", "Rahul", "Kiran", "Rohan",
    "Aditya", "Vikram", "Sanjay", "Varun", "Akash",
    "Priya", "Ananya", "Sneha", "Divya", "Kavya",
    "Meera", "Neha", "Pooja", "Isha", "Nisha"
]

last_names = [
    "Sharma", "Reddy", "Patel", "Rao", "Singh",
    "Gupta", "Kumar", "Shetty", "Joshi", "Nair",
    "Verma", "Das", "Yadav", "Gowda", "Shah"
]

merchants = [
    "Demo Supermarket", "Demo Electronics",
    "Demo Fuel Station", "Demo Pharmacy",
    "Demo Restaurant", "Demo Online Store",
    "Demo Clothing Store", "Demo Hospital",
    "Demo Travel Agency", "Demo Utility Services",
    "ATM Withdrawal", "Bank Transfer"
]


def random_name():
    return (
        random.choice(first_names)
        + " "
        + random.choice(last_names)
    )


def random_date(start, end):
    seconds = int((end - start).total_seconds())
    return start + timedelta(
        seconds=random.randint(0, seconds)
    )


# ==================================================
# 2. GENERATE CUSTOMERS
# ==================================================

customers = []

for i in range(1, NUM_CUSTOMERS + 1):

    city, state = random.choice(locations)

    registration_date = random_date(
        datetime(2015, 1, 1),
        datetime(2024, 12, 31)
    )

    customers.append({
        "customer_id": f"CUST{i:06d}",
        "customer_name": random_name(),
        "email": f"customer{i:06d}@example.com",
        "phone_number": f"{i:010d}",
        "city": city,
        "state": state,
        "registration_date":
            registration_date.strftime("%Y-%m-%d")
    })

customers_df = pd.DataFrame(customers)


# ==================================================
# 3. GENERATE BRANCHES
# ==================================================

branches = []

for i, (city, state) in enumerate(locations, start=1):

    branches.append({
        "branch_id": f"BR{i:03d}",
        "branch_name": f"{city} Main Branch",
        "city": city,
        "state": state,
        "branch_manager": random_name()
    })

branches_df = pd.DataFrame(branches)

branch_lookup = {
    b["city"]: b for b in branches
}


# ==================================================
# 4. GENERATE ACCOUNTS
# ==================================================

accounts = []

for i in range(1, NUM_ACCOUNTS + 1):

    if i <= NUM_CUSTOMERS:
        customer = customers[i - 1]
    else:
        customer = random.choice(customers)

    branch = branch_lookup[customer["city"]]

    registration = datetime.strptime(
        customer["registration_date"],
        "%Y-%m-%d"
    )

    open_date = random_date(
        registration,
        datetime(2025, 12, 31)
    )

    account_status = random.choices(
        ["Active", "Inactive", "Blocked"],
        weights=[96, 3, 1],
        k=1
    )[0]

    # Reserve accounts for controlled rule tests.
    if i <= 7:
        account_status = "Active"

    if i == 6:
        account_status = "Blocked"

    accounts.append({
        "account_id": f"ACC{i:06d}",
        "customer_id": customer["customer_id"],
        "branch_name": branch["branch_name"],
        "branch_id": branch["branch_id"],
        "account_type": random.choices(
            ["Savings", "Current"],
            weights=[80, 20],
            k=1
        )[0],
        "account_open_date":
            open_date.strftime("%Y-%m-%d"),
        "account_status": account_status,
        "available_balance":
            round(random.uniform(1000, 500000), 2)
    })

accounts_df = pd.DataFrame(accounts)

active_accounts = [
    a for a in accounts
    if a["account_status"] == "Active"
    and int(a["account_id"][3:]) > 7
]

branch_city = {
    b["branch_id"]: b["city"]
    for b in branches
}


# ==================================================
# 5. TRANSACTION GENERATION FUNCTION
# ==================================================

transactions = []


def add_transaction(
    account_id,
    timestamp,
    amount,
    transaction_type="Debit",
    status="Success",
    location="Bengaluru",
    mode="UPI"
):

    transactions.append({
        "transaction_id":
            f"TXN{len(transactions) + 1:06d}",
        "account_id": account_id,
        "transaction_date":
            timestamp.strftime("%Y-%m-%d"),
        "transaction_time":
            timestamp.strftime("%H:%M:%S"),
        "transaction_type": transaction_type,
        "transaction_amount": round(amount, 2),
        "transaction_mode": mode,
        "merchant_name": random.choice(merchants),
        "transaction_location": location,
        "transaction_status": status
    })


# ==================================================
# 6. CONTROLLED SUSPICIOUS ACTIVITY SCENARIOS
# ==================================================

# R01: High-value transaction

add_transaction(
    "ACC000001",
    datetime(2026, 11, 15, 10, 0),
    250000,
    mode="NEFT"
)


# R02: Multiple transactions within 10 minutes

for i in range(5):
    add_transaction(
        "ACC000002",
        datetime(2026, 11, 16, 10, 0)
        + timedelta(minutes=i * 2),
        1500 + i * 100
    )


# R03: More than 10 transactions in one day

for i in range(25):
    add_transaction(
        "ACC000003",
        datetime(2026, 11, 17, 8, 0)
        + timedelta(minutes=i * 20),
        500 + i * 50
    )


# R04: Distant locations within a short interval

add_transaction(
    "ACC000004",
    datetime(2026, 11, 18, 10, 0),
    5000,
    location="Bengaluru",
    mode="ATM"
)

add_transaction(
    "ACC000004",
    datetime(2026, 11, 18, 10, 15),
    7000,
    location="Delhi",
    mode="ATM"
)


# R05: Repeated failures followed by success

for i in range(3):
    add_transaction(
        "ACC000005",
        datetime(2026, 11, 19, 14, 0)
        + timedelta(minutes=i * 2),
        10000,
        status="Failed"
    )

add_transaction(
    "ACC000005",
    datetime(2026, 11, 19, 14, 7),
    10000,
    status="Success"
)


# R06: Transaction from blocked account

add_transaction(
    "ACC000006",
    datetime(2026, 11, 20, 11, 0),
    15000
)


# R07: Unusual historical debit behaviour

for i in range(60):
    add_transaction(
        "ACC000007",
        datetime(2026, 9, 1, 12, 0)
        + timedelta(days=i),
        random.uniform(300, 800)
    )

add_transaction(
    "ACC000007",
    datetime(2026, 11, 21, 12, 0),
    45000
)


# ==================================================
# 7. GENERATE NORMAL TRANSACTION RECORDS
# ==================================================

# Reserve 50 rows for exact duplicate test records.

while len(transactions) < NUM_TRANSACTIONS - 50:

    account = random.choice(active_accounts)

    timestamp = random_date(
        START_DATE,
        END_DATE
    )

    transaction_type = random.choices(
        ["Debit", "Credit"],
        weights=[70, 30],
        k=1
    )[0]

    transaction_mode = random.choices(
        ["UPI", "ATM", "NEFT", "IMPS", "Card"],
        weights=[45, 15, 10, 10, 20],
        k=1
    )[0]

    transaction_status = random.choices(
        ["Success", "Failed", "Pending"],
        weights=[92, 6, 2],
        k=1
    )[0]

    if transaction_mode == "UPI":
        amount = random.uniform(10, 10000)

    elif transaction_mode == "ATM":
        amount = random.randrange(500, 20001, 500)

    elif transaction_mode == "NEFT":
        amount = random.uniform(1000, 75000)

    elif transaction_mode == "IMPS":
        amount = random.uniform(100, 50000)

    else:
        amount = random.uniform(100, 25000)

    add_transaction(
        account["account_id"],
        timestamp,
        amount,
        transaction_type=transaction_type,
        status=transaction_status,
        location=branch_city[account["branch_id"]],
        mode=transaction_mode
    )

transactions_df = pd.DataFrame(transactions)


# ==================================================
# 8. INTRODUCE DATA-QUALITY ISSUES
# ==================================================

# Avoid modifying controlled suspicious scenarios.

error_indices = random.sample(
    range(1000, len(transactions_df)),
    200
)

# 30 missing account references
transactions_df.loc[
    error_indices[0:30], "account_id"
] = ""

# 30 nonexistent account references
transactions_df.loc[
    error_indices[30:60], "account_id"
] = "ACC999999"

# 40 negative transaction amounts
transactions_df.loc[
    error_indices[60:100], "transaction_amount"
] *= -1

# 20 invalid transaction types
transactions_df.loc[
    error_indices[100:120], "transaction_type"
] = "Unknown"

# 20 missing transaction amounts
transactions_df.loc[
    error_indices[120:140], "transaction_amount"
] = float("nan")

# 20 inconsistent date formats
for index in error_indices[140:160]:

    original_date = transactions_df.loc[
        index, "transaction_date"
    ]

    transactions_df.loc[
        index, "transaction_date"
    ] = datetime.strptime(
        original_date, "%Y-%m-%d"
    ).strftime("%d/%m/%Y")

# 20 inconsistent time formats
for index in error_indices[160:180]:

    original_time = transactions_df.loc[
        index, "transaction_time"
    ]

    transactions_df.loc[
        index, "transaction_time"
    ] = datetime.strptime(
        original_time, "%H:%M:%S"
    ).strftime("%I:%M:%S %p")

# 20 invalid transaction statuses
transactions_df.loc[
    error_indices[180:200], "transaction_status"
] = "Unknown"

# Missing customer references
accounts_df.loc[1190:1194, "customer_id"] = ""

# Nonexistent customer references
accounts_df.loc[1195:1199, "customer_id"] = "CUST999999"

# Inconsistent branch information
accounts_df.loc[1180:1184, "branch_name"] = "Unknown Branch"

# Add 50 exact duplicate transaction records
duplicates = transactions_df.iloc[500:550].copy()

transactions_df = pd.concat(
    [transactions_df, duplicates],
    ignore_index=True
)

# Shuffle transaction records
transactions_df = transactions_df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)


# ==================================================
# 9. VERIFY DATASET STRUCTURE
# ==================================================

assert customers_df.shape == (1000, 7)
assert branches_df.shape == (20, 5)
assert accounts_df.shape == (1200, 8)
assert transactions_df.shape == (30000, 10)


# ==================================================
# 10. EXPORT CSV FILES
# ==================================================

customers_df.to_csv(
    RAW_DIR / "Customers.csv",
    index=False
)

branches_df.to_csv(
    RAW_DIR / "Branches.csv",
    index=False
)

accounts_df.to_csv(
    RAW_DIR / "Accounts.csv",
    index=False,
    float_format="%.2f"
)

transactions_df.to_csv(
    RAW_DIR / "Transactions.csv",
    index=False,
    float_format="%.2f"
)


# ==================================================
# 11. GENERATION SUMMARY
# ==================================================

print("\n" + "=" * 55)
print("BANKING DATASET GENERATION COMPLETED")
print("=" * 55)

print(f"Customers    : {len(customers_df):,}")
print(f"Branches     : {len(branches_df):,}")
print(f"Accounts     : {len(accounts_df):,}")
print(f"Transactions : {len(transactions_df):,}")

print("-" * 55)

print("Duplicate transaction rows:",
      transactions_df.duplicated(
          subset=["transaction_id"]
      ).sum())

print("Negative transaction amounts:",
      (transactions_df["transaction_amount"] < 0).sum())

print("Missing transaction amounts:",
      transactions_df["transaction_amount"].isna().sum())

print("\nAll seven suspicious scenarios included.")
print(f"Dataset location: {RAW_DIR}")
print("=" * 55)
