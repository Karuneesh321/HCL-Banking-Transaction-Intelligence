
"""Final audit of banking database structure, counts and relationships."""

import getpass
import sys

import mysql.connector

DATABASE = "banking_transaction_system"

EXPECTED_COUNTS = {
    "Customers": 1000,
    "Branches": 20,
    "Accounts": 1190,
    "Transactions": 29561,
}

EXPECTED_PRIMARY_KEYS = {
    ("customers", "customer_id"),
    ("branches", "branch_id"),
    ("accounts", "account_id"),
    ("transactions", "transaction_id"),
}

EXPECTED_FOREIGN_KEYS = {
    ("accounts", "customer_id", "customers", "customer_id"),
    ("accounts", "branch_id", "branches", "branch_id"),
    ("transactions", "account_id", "accounts", "account_id"),
}


def main():
    connection = None
    cursor = None
    failures = []

    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=getpass.getpass("MySQL password: "),
            database=DATABASE,
        )

        cursor = connection.cursor()

        print("\n1. TABLE RECORD COUNTS")

        for table, expected in EXPECTED_COUNTS.items():
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            actual = cursor.fetchone()[0]

            passed = actual == expected
            print(
                f"{table}: {'PASS' if passed else 'FAIL'} "
                f"(Expected: {expected}, Actual: {actual})"
            )

            if not passed:
                failures.append(f"{table} record count mismatch")

        print("\n2. PRIMARY KEY AUDIT")

        cursor.execute("""
            SELECT TABLE_NAME, COLUMN_NAME
            FROM information_schema.KEY_COLUMN_USAGE
            WHERE TABLE_SCHEMA = DATABASE()
              AND CONSTRAINT_NAME = 'PRIMARY'
        """)

        actual_pks = {
            (table.lower(), column.lower())
            for table, column in cursor.fetchall()
        }

        for key in sorted(EXPECTED_PRIMARY_KEYS):
            passed = key in actual_pks
            print(f"{key}: {'PASS' if passed else 'FAIL'}")

            if not passed:
                failures.append(f"Missing primary key: {key}")

        print("\n3. FOREIGN KEY AUDIT")

        cursor.execute("""
            SELECT
                TABLE_NAME,
                COLUMN_NAME,
                REFERENCED_TABLE_NAME,
                REFERENCED_COLUMN_NAME
            FROM information_schema.KEY_COLUMN_USAGE
            WHERE TABLE_SCHEMA = DATABASE()
              AND REFERENCED_TABLE_NAME IS NOT NULL
        """)

        actual_fks = {
            (
                table.lower(),
                column.lower(),
                ref_table.lower(),
                ref_column.lower()
            )
            for table, column, ref_table, ref_column
            in cursor.fetchall()
        }

        for key in sorted(EXPECTED_FOREIGN_KEYS):
            passed = key in actual_fks
            print(f"{key}: {'PASS' if passed else 'FAIL'}")

            if not passed:
                failures.append(f"Missing foreign key: {key}")

        print("\n4. FINAL RESULT")

        if failures:
            print("AUDIT FAILED")
            for failure in failures:
                print("-", failure)
            return 1

        print("ALL AUDIT CHECKS PASSED")
        return 0

    except mysql.connector.Error as error:
        print(f"Audit failed: {error}", file=sys.stderr)
        return 1

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
