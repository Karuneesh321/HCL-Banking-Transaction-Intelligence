
"""Import cleaned banking CSV files into MySQL safely."""

import getpass
import sys
from pathlib import Path

import mysql.connector
import pandas as pd

DATABASE = "banking_transaction_system"
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "cleaned"

TABLES = {
    "Branches": {
        "file": "Branches.csv",
        "columns": [
            "branch_id", "branch_name", "city", "state", "branch_manager"
        ],
        "expected": 20,
    },
    "Customers": {
        "file": "Customers.csv",
        "columns": [
            "customer_id", "customer_name", "email",
            "phone_number", "city", "state", "registration_date"
        ],
        "expected": 1000,
    },
    "Accounts": {
        "file": "Accounts.csv",
        "columns": [
            "account_id", "customer_id", "branch_id", "account_type",
            "account_open_date", "account_status", "available_balance"
        ],
        "expected": 1190,
    },
    "Transactions": {
        "file": "Transactions.csv",
        "columns": [
            "transaction_id", "account_id", "transaction_date",
            "transaction_time", "transaction_type", "transaction_amount",
            "transaction_mode", "merchant_name", "transaction_location",
            "transaction_status"
        ],
        "expected": 29561,
    },
}


def read_and_validate_csv(table, config):
    path = DATA_DIR / config["file"]

    if not path.is_file():
        raise FileNotFoundError(f"CSV not found: {path}")

    frame = pd.read_csv(path, dtype="string", keep_default_na=False)

    if table == "Accounts":
        frame = frame.drop(columns=["branch_name"], errors="raise")

    missing = [
        column for column in config["columns"]
        if column not in frame.columns
    ]

    if missing:
        raise ValueError(f"{path.name} is missing columns: {missing}")

    if len(frame) != config["expected"]:
        raise ValueError(
            f"{path.name}: expected {config['expected']} rows, "
            f"found {len(frame)}"
        )

    frame = frame[config["columns"]]

    return [
        tuple(
            None if value == "" or pd.isna(value) else value
            for value in row
        )
        for row in frame.itertuples(index=False, name=None)
    ]


def main():
    connection = None
    cursor = None

    try:
        # Validate all CSV files before connecting to MySQL.
        datasets = {
            table: read_and_validate_csv(table, config)
            for table, config in TABLES.items()
        }

        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=getpass.getpass("MySQL password: "),
            database=DATABASE,
        )

        cursor = connection.cursor()

        current_counts = {}

        for table in TABLES:
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            current_counts[table] = cursor.fetchone()[0]

        expected_counts = {
            table: config["expected"]
            for table, config in TABLES.items()
        }

        if current_counts == expected_counts:
            print("Import already completed. No records inserted.")
            return 0

        if any(current_counts.values()):
            raise RuntimeError(
                "Some tables already contain records. "
                f"Current counts: {current_counts}. "
                "Import stopped to avoid duplicate or partial data."
            )

        # Import all tables in one transaction.
        connection.start_transaction()

        for table, config in TABLES.items():
            columns = config["columns"]
            column_sql = ", ".join(
                f"`{column}`" for column in columns
            )
            placeholders = ", ".join(["%s"] * len(columns))

            query = (
                f"INSERT INTO `{table}` ({column_sql}) "
                f"VALUES ({placeholders})"
            )

            cursor.executemany(query, datasets[table])
            print(f"{table}: {cursor.rowcount} rows staged")

        connection.commit()
        print("\nAll four tables imported successfully.")
        return 0

    except Exception as error:
        if connection is not None and connection.is_connected():
            connection.rollback()
            print("Transaction rolled back.")

        print(f"Import failed: {error}", file=sys.stderr)
        return 1

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
