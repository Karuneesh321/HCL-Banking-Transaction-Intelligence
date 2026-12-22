
"""Validate banking database record counts and relationships."""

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

RELATIONSHIP_CHECKS = {
    "Accounts without customers": """
        SELECT COUNT(*)
        FROM Accounts a
        LEFT JOIN Customers c ON c.customer_id = a.customer_id
        WHERE c.customer_id IS NULL
    """,
    "Accounts without branches": """
        SELECT COUNT(*)
        FROM Accounts a
        LEFT JOIN Branches b ON b.branch_id = a.branch_id
        WHERE a.branch_id IS NOT NULL
          AND b.branch_id IS NULL
    """,
    "Transactions without accounts": """
        SELECT COUNT(*)
        FROM Transactions t
        LEFT JOIN Accounts a ON a.account_id = t.account_id
        WHERE a.account_id IS NULL
    """,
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

        print("\nROW COUNT VALIDATION")

        for table, expected in EXPECTED_COUNTS.items():
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            actual = cursor.fetchone()[0]

            passed = actual == expected

            print(
                f"{table}: {'PASS' if passed else 'FAIL'} "
                f"(Expected: {expected}, Actual: {actual})"
            )

            if not passed:
                failures.append(
                    f"{table}: expected {expected}, got {actual}"
                )

        print("\nRELATIONSHIP VALIDATION")

        for label, query in RELATIONSHIP_CHECKS.items():
            cursor.execute(query)
            count = cursor.fetchone()[0]

            passed = count == 0

            print(
                f"{label}: {'PASS' if passed else 'FAIL'} "
                f"(Orphan records: {count})"
            )

            if not passed:
                failures.append(f"{label}: {count} orphan records")

        print("\nFINAL VALIDATION:", "PASS" if not failures else "FAIL")

        if failures:
            for failure in failures:
                print("-", failure)
            return 1

        return 0

    except mysql.connector.Error as error:
        print(f"Database validation failed: {error}", file=sys.stderr)
        return 1

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
