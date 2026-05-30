"""
dashboard_service.py — Aggregates user data for the dashboard endpoint.
"""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.models.user  import User
from app.models.auth  import LoginAttempt, LoginStatus


def get_dashboard_data(user: User, db: Session) -> dict[str, Any]:
    """
    Build the full dashboard payload for the authenticated user.
    Returns wallet, security snapshot, and recent activity.
    """

    # ── 1. Wallet (static demo values — replace with real wallet table later)
    wallet = {
        "balance":  20000.00,
        "currency": "NPR",
    }

    # ── 2. Security snapshot ──────────────────────────────────────────────
    profile       = user.profile          # UserProfile or None
    trusted_device = False
    last_login_city = "Unknown"

    if profile:
        last_login_city = profile.usual_city or "Unknown"

    # Check if user has at least one trusted device
    if user.devices:
        trusted_device = any(d.is_trusted for d in user.devices)

    security = {
        "risklock_enabled": True,
        "trusted_device":   trusted_device,
        "last_login_city":  last_login_city,
        "mpin_status":      "active" if user.account_status == "active" else "locked",
    }

    # ── 3. Recent activity (last 10 login attempts + static security note)
    recent_logins = (
        db.query(LoginAttempt)
        .filter(LoginAttempt.user_id == user.id)
        .order_by(LoginAttempt.created_at.desc())
        .limit(9)
        .all()
    )

    activity = []
    for attempt in recent_logins:
        ts = attempt.created_at
        if ts and ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)

        if attempt.login_status == LoginStatus.success:
            msg = f"Successful login from {attempt.location_city or 'unknown location'}"
            kind = "login"
        else:
            reason = attempt.failed_reason or "unknown reason"
            msg    = f"Failed login attempt ({reason})"
            kind   = "warning"

        activity.append({
            "type":    kind,
            "message": msg,
            "time":    ts.isoformat() if ts else None,
        })

    # Always add RiskLock active notice at the top
    activity.insert(0, {
        "type":    "security",
        "message": "RiskLock AI protection active",
        "time":    datetime.now(timezone.utc).isoformat(),
    })

    # ── 4. User payload
    user_data = {
        "id":             user.id,
        "full_name":      user.full_name,
        "phone_number":   user.phone_number,
        "email":          user.email,
        "kyc_status":     user.kyc_status.value if hasattr(user.kyc_status, "value") else str(user.kyc_status),
        "account_status": user.account_status.value if hasattr(user.account_status, "value") else str(user.account_status),
    }

    return {
        "user":            user_data,
        "wallet":          wallet,
        "security":        security,
        "recent_activity": activity,
    }
