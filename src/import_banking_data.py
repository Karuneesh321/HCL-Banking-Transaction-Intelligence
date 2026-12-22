
import mysql.connector
import pandas as pd
from pathlib import Path
import getpass

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "cleaned"

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password=getpass.getpass("MySQL password: "),
    database="banking_transaction_system"
)

cursor = connection.cursor()

# Import order is important because of foreign keys.
tables = {
    "Branches": "Branches.csv",
    "Customers": "Customers.csv",
    "Accounts": "Accounts.csv",
    "Transactions": "Transactions.csv"
}

columns = {
    "Branches": [
        "branch_id", "branch_name", "city", "state", "branch_manager"
    ],
    "Customers": [
        "customer_id", "customer_name", "email", "phone_number",
        "city", "state", "registration_date"
    ],
    "Accounts": [
        "account_id", "customer_id", "branch_id", "account_type",
        "account_open_date", "account_status", "available_balance"
    ],
    "Transactions": [
        "transaction_id", "account_id", "transaction_date",
        "transaction_time", "transaction_type", "transaction_amount",
        "transaction_mode", "merchant_name", "transaction_location",
        "transaction_status"
    ]
}

try:
    for table, filename in tables.items():
        file_path = DATA_DIR / filename
        df = pd.read_csv(file_path)

        # Ignore branch_name in Accounts.csv because the
        # database stores branch_id as its foreign key.
        if table == "Accounts":
            df = df.drop(columns=["branch_name"])

        selected_columns = columns[table]
        df = df[selected_columns]

        placeholders = ", ".join(["%s"] * len(selected_columns))
        column_names = ", ".join(f"`{col}`" for col in selected_columns)

        query = (
            f"INSERT INTO `{table}` ({column_names}) "
            f"VALUES ({placeholders})"
        )

        values = [
            tuple(None if pd.isna(value) else value for value in row)
            for row in df.itertuples(index=False, name=None)
        ]

        cursor.executemany(query, values)
        connection.commit()

        print(f"{table}: {cursor.rowcount} rows imported")

    print("\nAll CSV files imported successfully!")

except Exception as error:
    connection.rollback()
    print("Import failed:", error)

finally:
    cursor.close()
    connection.close()
