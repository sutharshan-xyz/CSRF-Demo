import mysql.connector
from mysql.connector import Error as DBError
from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT

DB_TYPE = "mysql"

_db_initialized = False


def get_connection():
    """Return a MySQL connection. Raises on failure."""
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        port=DB_PORT,
        charset="utf8mb4",
        collation="utf8mb4_general_ci",
    )


def init_db():
    global _db_initialized
    if _db_initialized:
        return

    conn = get_connection()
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
    _db_initialized = True
    print("✓ Database initialized successfully!")
