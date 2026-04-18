#!/usr/bin/env python3
"""
Run this once to create the database and tables on your MySQL server.
Make sure MySQL is running on port 3389 and the user/password in config.py are correct.
"""
import mysql.connector
from mysql.connector import Error
from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT

def setup():
    # First connect without a database to create it if needed
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT,
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci")
        conn.commit()
        cursor.close()
        conn.close()
        print(f"✓ Database '{DB_NAME}' ready.")
    except Error as e:
        print(f"✗ Could not create database: {e}")
        return

    # Now connect to the database and create tables
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            port=DB_PORT,
        )
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) UNIQUE NOT NULL,
            password VARBINARY(255) NOT NULL,
            account_number INT UNIQUE NOT NULL,
            balance INT DEFAULT 1000,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            sender_account INT NOT NULL,
            receiver_account INT NOT NULL,
            amount INT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (sender_account) REFERENCES users(account_number),
            FOREIGN KEY (receiver_account) REFERENCES users(account_number)
        )
        """)

        conn.commit()
        cursor.close()
        conn.close()
        print("✓ Tables created: users, transactions")
        print("\nSetup complete! You can now run the apps:")
        print("  python3 app_vulnerable.py   (port 5000)")
        print("  python3 app_secure.py       (port 5001)")
    except Error as e:
        print(f"✗ Error creating tables: {e}")

if __name__ == "__main__":
    setup()
