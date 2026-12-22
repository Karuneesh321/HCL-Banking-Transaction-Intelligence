
import mysql.connector
import getpass

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password=getpass.getpass("MySQL password: "),
    database="banking_transaction_system"
)

cursor = connection.cursor()

tables = ["Customers", "Branches", "Accounts", "Transactions"]

print("\nDATABASE VALIDATION RESULTS")
print("-" * 40)

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
    count = cursor.fetchone()[0]
    print(f"{table}: {count} records")

print("-" * 40)

checks = [
    ("Accounts without customers",
     """SELECT COUNT(*) FROM Accounts a
        LEFT JOIN Customers c ON a.customer_id = c.customer_id
        WHERE c.customer_id IS NULL"""),

    ("Accounts without branches",
     """SELECT COUNT(*) FROM Accounts a
        LEFT JOIN Branches b ON a.branch_id = b.branch_id
        WHERE b.branch_id IS NULL"""),

    ("Transactions without accounts",
     """SELECT COUNT(*) FROM Transactions t
        LEFT JOIN Accounts a ON t.account_id = a.account_id
        WHERE a.account_id IS NULL""")
]

print("\nRELATIONSHIP VALIDATION")

for label, query in checks:
    cursor.execute(query)
    count = cursor.fetchone()[0]
    print(f"{label}: {count}")

cursor.close()
connection.close()
