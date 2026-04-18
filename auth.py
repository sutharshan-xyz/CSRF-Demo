import bcrypt
import jwt
from config import JWT_SECRET, JWT_ALGO


def hash_password(password: str) -> bytes:
    """Secure password hashing using bcrypt."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())


def verify_password(password: str, hashed) -> bool:
    """Compare plaintext password with stored bcrypt hash."""
    if isinstance(hashed, str):
        hashed = hashed.encode()
    return bcrypt.checkpw(password.encode(), hashed)


def generate_token(user_id: int) -> str:
    """Generate signed JWT token. PyJWT >=2.0 returns str directly."""
    return jwt.encode({"user_id": user_id}, JWT_SECRET, algorithm=JWT_ALGO)


def decode_token(token: str) -> dict:
    """Decode JWT token and return the payload dict."""
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
