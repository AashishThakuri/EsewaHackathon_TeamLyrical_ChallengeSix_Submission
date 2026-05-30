"""
security.py — Password / MPIN / OTP / KYC-answer hashing with bcrypt.

All secrets in RiskLock pass through these two functions.
Never store or compare plain-text secrets anywhere else.
"""

import bcrypt


def hash_password(value: str) -> str:
    """
    Hash any secret string (password, MPIN, OTP, KYC answer) with bcrypt.

    Returns the hashed string ready to store in the database.
    """
    return bcrypt.hashpw(value.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """
    Compare a plain-text value against a stored bcrypt hash.

    Returns True if they match, False otherwise.
    Safe against timing attacks (bcrypt constant-time compare).
    """
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False
