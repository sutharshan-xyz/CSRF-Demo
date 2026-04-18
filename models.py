from databases import get_connection
from mysql.connector import Error as DBError


def get_user(username):
    """Fetch user record by username."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    except DBError as e:
        print(f"Error fetching user: {e}")
        return None


def get_user_by_id(user_id):
    """Fetch user record by user ID."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    except DBError as e:
        print(f"Error fetching user by ID: {e}")
        return None


def get_user_by_account(account_number):
    """Fetch user record by account number."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE account_number = %s", (account_number,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    except DBError as e:
        print(f"Error fetching user by account: {e}")
        return None


def get_transactions_for_account(account_number):
    """Get all transactions for an account (sent or received)."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM transactions WHERE sender_account = %s OR receiver_account = %s ORDER BY timestamp DESC",
            (account_number, account_number)
        )
        transactions = cursor.fetchall()
        cursor.close()
        conn.close()
        return transactions
    except DBError as e:
        print(f"Error fetching transactions: {e}")
        return []


def create_user(username, password, account_number):
    """Create new user account."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, password, account_number) VALUES (%s, %s, %s)",
        (username, password, account_number)
    )
    conn.commit()
    cursor.close()
    conn.close()


def update_balance(sender_account, receiver_account, amount):
    """Transfer funds and record the transaction."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE users SET balance = balance - %s WHERE account_number = %s",
            (amount, sender_account)
        )
        cursor.execute(
            "UPDATE users SET balance = balance + %s WHERE account_number = %s",
            (amount, receiver_account)
        )
        cursor.execute(
            "INSERT INTO transactions (sender_account, receiver_account, amount) VALUES (%s, %s, %s)",
            (sender_account, receiver_account, amount)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
