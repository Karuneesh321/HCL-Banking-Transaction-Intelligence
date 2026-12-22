
import mysql.connector

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=input("Enter your MySQL root password: "),
        database="banking_transaction_system"
    )

    if connection.is_connected():
        print("Successfully connected to MySQL!")
        print("Database:", connection.database)

    connection.close()

except mysql.connector.Error as error:
    print("MySQL connection failed:", error)
