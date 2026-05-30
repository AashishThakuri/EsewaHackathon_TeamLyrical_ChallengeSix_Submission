"""
dashboard_routes.py — Dashboard endpoints.

GET /api/dashboard/me  — Full dashboard data for authenticated user.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database                   import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user                import User
from app.schemas.common_schema      import ErrorResponse
from app.services.dashboard_service import get_dashboard_data

router = APIRouter(tags=["Dashboard"])


@router.get(
    "/me",
    summary   = "Get full dashboard data for the current user",
    responses = {401: {"model": ErrorResponse}},
)
def dashboard_me(
    current_user: User    = Depends(get_current_user),
    db:           Session = Depends(get_db),
):
    """
    Returns aggregated dashboard data:
    - User profile
    - Wallet balance (NPR)
    - Security status (RiskLock, trusted device, MPIN)
    - Recent login activity (last 10 events)

    Requires: `Authorization: Bearer <token>`
    """
    return get_dashboard_data(current_user, db)
