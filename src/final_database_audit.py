
import mysql.connector
import getpass

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=getpass.getpass("MySQL password: "),
    database="banking_transaction_system"
)

cur = conn.cursor()

tables = ["Customers", "Branches", "Accounts", "Transactions"]

print("\n========== TABLE STRUCTURES ==========")

for table in tables:
    print(f"\n--- {table} ---")
    cur.execute(f"DESCRIBE `{table}`")
    for row in cur.fetchall():
        print(row)

print("\n========== PRIMARY KEYS ==========")

cur.execute("""
    SELECT TABLE_NAME, COLUMN_NAME
    FROM information_schema.KEY_COLUMN_USAGE
    WHERE TABLE_SCHEMA = DATABASE()
      AND CONSTRAINT_NAME = 'PRIMARY'
    ORDER BY TABLE_NAME
""")

for row in cur.fetchall():
    print(row)

print("\n========== FOREIGN KEYS ==========")

cur.execute("""
    SELECT TABLE_NAME, COLUMN_NAME,
           REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
    FROM information_schema.KEY_COLUMN_USAGE
    WHERE TABLE_SCHEMA = DATABASE()
      AND REFERENCED_TABLE_NAME IS NOT NULL
    ORDER BY TABLE_NAME
""")

for row in cur.fetchall():
    print(row)

print("\n========== RECORD COUNTS ==========")

total = 0

for table in tables:
    cur.execute(f"SELECT COUNT(*) FROM `{table}`")
    count = cur.fetchone()[0]
    total += count
    print(f"{table}: {count}")

print(f"TOTAL RECORDS: {total}")

print("\n========== AUDIT RESULT ==========")

expected = {
    "Customers": 1000,
    "Branches": 20,
    "Accounts": 1190,
    "Transactions": 29561
}

passed = total == sum(expected.values())

for table, expected_count in expected.items():
    cur.execute(f"SELECT COUNT(*) FROM `{table}`")
    actual = cur.fetchone()[0]
    status = "PASS" if actual == expected_count else "FAIL"
    print(f"{table}: {status}")

print("OVERALL:", "PASS" if passed else "FAIL")

cur.close()
conn.close()
