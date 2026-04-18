import os

# Base directory path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# MySQL database configuration (running locally)
DB_HOST = "127.0.0.1"
DB_USER = "username"
DB_PASSWORD = "password"
DB_NAME = "csrf_demo_db"
DB_PORT = 3306

# JWT signing configuration
JWT_SECRET = "change_this_secret"
JWT_ALGO = "HS256"

# CSRF secret seed
CSRF_SECRET = "csrf_demo_secret"