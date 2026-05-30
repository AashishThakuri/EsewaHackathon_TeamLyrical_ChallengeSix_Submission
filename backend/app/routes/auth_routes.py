"""
auth_routes.py — Authentication endpoints.

POST /api/auth/register       — Create new account
POST /api/auth/login          — Login with phone + password → JWT
POST /api/auth/verify-mpin    — Verify MPIN (protected, requires Bearer token)
GET  /api/auth/me             — Return current user info (protected)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database                       import get_db
from app.middleware.auth_middleware     import get_current_user
from app.models.user                    import User
from app.schemas.auth_schema            import (
    LoginRequest, RegisterRequest, TokenResponse,
    UserResponse, VerifyMpinRequest,
)
from app.schemas.common_schema          import ErrorResponse, SuccessResponse
from app.services.auth_service          import login_user, register_user, verify_mpin

router = APIRouter(tags=["Authentication"])


# ---------------------------------------------------------------------------
# POST /api/auth/register
# ---------------------------------------------------------------------------

@router.post(
    "/register",
    response_model     = UserResponse,
    status_code        = status.HTTP_201_CREATED,
    summary            = "Register a new user",
    responses          = {409: {"model": ErrorResponse}},
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new RiskLock account.

    - Checks for duplicate phone numbers.
    - Hashes password and MPIN with bcrypt.
    - Creates default profile, device baseline, and KYC question.
    - Logs `USER_REGISTERED` audit event.
    """
    try:
        user = register_user(payload, db)
    except ValueError as exc:
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail      = str(exc),
        )
    return UserResponse.model_validate(user)


# ---------------------------------------------------------------------------
# POST /api/auth/login
# ---------------------------------------------------------------------------

@router.post(
    "/login",
    response_model = TokenResponse,
    summary        = "Login with phone number and password",
    responses      = {401: {"model": ErrorResponse}},
)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate with phone number and password.

    - Records every attempt (success or failure) in `login_attempts`.
    - Returns a signed JWT and user info on success.
    """
    try:
        result = login_user(payload, db)
    except ValueError as exc:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = str(exc),
            headers     = {"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(
        access_token = result["access_token"],
        token_type   = result["token_type"],
        user         = UserResponse.model_validate(result["user"]),
    )


# ---------------------------------------------------------------------------
# POST /api/auth/verify-mpin   (protected)
# ---------------------------------------------------------------------------

@router.post(
    "/verify-mpin",
    response_model = SuccessResponse,
    summary        = "Verify MPIN (requires Bearer token)",
    responses      = {401: {"model": ErrorResponse}},
)
def verify_mpin_endpoint(
    payload:      VerifyMpinRequest,
    current_user: User    = Depends(get_current_user),
    db:           Session = Depends(get_db),
):
    """
    Verify the authenticated user's MPIN.

    - Records attempt in `mpin_attempts`.
    - Returns `success: true` or raises 401 on mismatch.
    """
    is_valid = verify_mpin(payload.mpin, current_user, db)
    if not is_valid:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "Incorrect MPIN",
            headers     = {"WWW-Authenticate": "Bearer"},
        )
    return SuccessResponse(message="MPIN verified successfully")


# ---------------------------------------------------------------------------
# GET /api/auth/me   (protected)
# ---------------------------------------------------------------------------

@router.get(
    "/me",
    response_model = UserResponse,
    summary        = "Get current authenticated user",
    responses      = {401: {"model": ErrorResponse}},
)
def get_me(current_user: User = Depends(get_current_user)):
    """Return the currently authenticated user's profile."""
    return UserResponse.model_validate(current_user)
