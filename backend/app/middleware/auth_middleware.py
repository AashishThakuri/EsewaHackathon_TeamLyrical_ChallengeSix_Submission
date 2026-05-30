"""
auth_middleware.py — FastAPI dependency that authenticates requests via Bearer JWT.

Usage in any protected route:
    from app.middleware.auth_middleware import get_current_user

    @router.get("/me")
    def me(current_user: User = Depends(get_current_user)):
        ...
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database       import get_db
from app.models.user    import User
from app.utils.token    import decode_access_token

# FastAPI's built-in Bearer token extractor
_bearer_scheme = HTTPBearer(auto_error=True)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    FastAPI dependency — extract and validate the JWT, then load the user.

    Raises:
        401 UNAUTHORIZED  — token missing, expired, or tampered.
        401 UNAUTHORIZED  — user not found in DB (deleted after token issued).
        401 UNAUTHORIZED  — account is locked or suspended.
    """
    credentials_exception = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail      = "Could not validate credentials",
        headers     = {"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(credentials.credentials)
        user_id: str = payload.get("sub")
        if not user_id:
            raise credentials_exception
    except ValueError:
        raise credentials_exception

    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise credentials_exception

    if user.account_status != "active":
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = f"Account is {user.account_status}",
            headers     = {"WWW-Authenticate": "Bearer"},
        )

    return user
