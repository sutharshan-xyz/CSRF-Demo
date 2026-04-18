# CSRF Demo App — Fixed for MySQL on Port 3389

A Flask-based banking demo that shows the difference between a **CSRF-vulnerable** app
and a **CSRF-protected** app, backed by MySQL.

## What Was Fixed

| File | Problem | Fix |
|------|---------|-----|
| `config.py` | Port was 3306 (standard MySQL) | Changed to **3389** |
| `databases.py` | SQLite fallback logic; would silently switch DB | Removed SQLite; MySQL-only |
| `models.py` | `cursor(dictionary=True)` only conditionally applied; broke dict-style access | Always `dictionary=True` for all cursors |
| `auth.py` | `token.decode()` call was for PyJWT <2.0 (returns bytes); v2+ returns str | Removed `.decode()` guard; clean encode/decode |
| `requirements.txt` | Was missing `mysql-connector-python` as explicit dep | Updated |

## Prerequisites

- Python 3.9+
- MySQL/MariaDB running on **port 3389**
- A database user with CREATE/INSERT/UPDATE privileges

## Database Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create the database and tables
python3 setup_database.py
```

The setup script connects to MySQL at `127.0.0.1:3389` using the credentials in
`config.py` (default: user `mrx`, password `mrxz`) and creates the `csrf_demo_db`
database plus the `users` and `transactions` tables.

To change credentials, edit `config.py`:
```python
DB_HOST = "127.0.0.1"
DB_USER = "username"
DB_PASSWORD = "password"
DB_NAME = "csrf_demo_db"
DB_PORT = 3389
```

## Running the Apps

Open **three** terminals:

```bash
# Terminal 1 — Vulnerable app (no CSRF protection)
python3 app_vulnerable.py
# → http://localhost:5000

# Terminal 2 — Secure app (CSRF token protection)
python3 app_secure.py
# → http://localhost:5001

# Terminal 3 — Attacker server (demonstrates CSRF attack)
python3 attacker_server.py
# → http://localhost:8000
```

## Demo Flow

1. **Sign up** two users on the vulnerable app (port 5000) with different account numbers.
2. Log in as User A.
3. Visit the **attacker page** at `http://localhost:8000` — fill in User B's account and an amount, hit "Send Attack".
4. The POST goes directly to `/transfer` on port 5000. Because there's no CSRF token check, the transfer succeeds.
5. Repeat the signup/login on the **secure app** (port 5001). The attacker page's form targets port 5000 only, so it cannot forge a request to the secure app (and even if it pointed to 5001, the missing `csrf_token` in the form would cause `"Blocked: CSRF detected"`).

## App Architecture

```
csrf_app/
├── app_vulnerable.py   # Flask app — no CSRF checks
├── app_secure.py       # Flask app — double-submit CSRF cookie pattern
├── attacker_server.py  # Flask attacker demo page
├── auth.py             # bcrypt + PyJWT helpers
├── config.py           # DB & JWT config (edit credentials here)
├── databases.py        # MySQL connection + table creation
├── models.py           # All SQL queries
├── utils.py            # CSRF token generator
├── requirements.txt
├── setup_database.py   # One-time DB/table creation script
├── templates/          # Jinja2 HTML templates
└── static/             # CSS
```
