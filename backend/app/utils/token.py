"""
token.py — JWT access token creation and decoding.

Reads JWT_SECRET_KEY, JWT_ALGORITHM, and ACCESS_TOKEN_EXPIRE_MINUTES
from app.config (which loads from the .env file).
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt

from app.config import settings

# ---------------------------------------------------------------------------
# Constants (loaded from .env via config)
# ---------------------------------------------------------------------------
SECRET_KEY  = settings.JWT_SECRET_KEY
ALGORITHM   = settings.JWT_ALGORITHM
DEFAULT_EXP = int(settings.ACCESS_TOKEN_EXPIRE_MINUTES)


# ---------------------------------------------------------------------------
# Create token
# ---------------------------------------------------------------------------

def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create a signed JWT access token.

    Args:
        data:          Payload dict — must include at minimum {"sub": <user_id_str>}.
        expires_delta: Custom expiry; falls back to ACCESS_TOKEN_EXPIRE_MINUTES.

    Returns:
        Encoded JWT string.
    """
    payload = data.copy()
    expire  = datetime.now(timezone.utc) + (
        expires_delta if expires_delta else timedelta(minutes=DEFAULT_EXP)
    )
    payload.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# ---------------------------------------------------------------------------
# Decode / verify token
# ---------------------------------------------------------------------------

def decode_access_token(token: str) -> dict:
    """
    Decode and verify a JWT access token.

    Returns the full payload dict if valid.
    Raises ValueError with a human-readable message on any failure
    (expired, tampered, missing, etc.).
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as exc:
        raise ValueError(f"Invalid or expired token: {exc}") from exc
