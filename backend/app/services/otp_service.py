"""
otp_service.py — OTP generation, delivery hook, verification, and MPIN reset.

Endpoints served:
  POST /api/recovery/send-otp     — generate & "send" OTP
  POST /api/recovery/verify-otp   — verify OTP code
  POST /api/recovery/set-new-mpin — set new MPIN (final step)
"""

import json
import logging
import random
import string
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.auth     import OtpCode
from app.models.recovery import RecoverySession, RecoveryStatus
from app.models.audit    import AuditLog
from app.models.user     import User
from app.utils.security  import hash_password, verify_password


logger = logging.getLogger("risklock.otp_service")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_active_session(session_token: str, db: Session) -> RecoverySession:
    session = (
        db.query(RecoverySession)
        .filter(RecoverySession.session_token == session_token)
        .first()
    )
    if not session:
        raise ValueError("Invalid session_token")

    now = datetime.now(timezone.utc)
    if session.expires_at:
        exp = session.expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if now > exp:
            raise ValueError("Recovery session has expired. Please start again.")

    if session.status == RecoveryStatus.blocked:
        raise ValueError("This session is blocked. Contact support.")

    return session


def _generate_otp(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))


# ---------------------------------------------------------------------------
# send_otp
# ---------------------------------------------------------------------------

def send_otp(session_token: str, db: Session) -> dict:
    """
    Generate a 6-digit OTP, hash it, store it in otp_codes.
    A production SMS gateway can be attached at the delivery hook below.
    OTP expires in 10 minutes.
    """
    session = _get_active_session(session_token, db)

    if not session.recovery_decision:
        raise ValueError("Risk evaluation must complete before OTP can be sent.")

    if session.current_step != "otp_verification":
        raise ValueError(
            f"Cannot send OTP at step '{session.current_step}'. "
            "Complete all required verification layers first."
        )

    # Invalidate any existing unused OTPs for this session
    existing = (
        db.query(OtpCode)
        .filter(
            OtpCode.recovery_session_id == session.id,
            OtpCode.is_used == False,
        )
        .all()
    )
    for otp in existing:
        otp.is_used = True

    # Generate new OTP
    raw_otp    = _generate_otp(6)
    otp_hash   = hash_password(raw_otp)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

    otp_row = OtpCode(
        user_id             = session.user_id,
        recovery_session_id = session.id,
        phone_number        = session.phone_number,
        otp_hash            = otp_hash,
        purpose             = "mpin_recovery",
        is_used             = False,
        expires_at          = expires_at,
    )
    db.add(otp_row)

    # Advance step
    session.current_step = "otp_verification"

    db.add(AuditLog(
        user_id     = session.user_id,
        action      = "OTP_SENT",
        entity_type = "recovery_session",
        entity_id   = session.id,
        metadata_json = json.dumps({"phone": session.phone_number}),
    ))
    db.commit()

    # ── In production: call SMS gateway here ──────────────────────────────
    # For local testing the code is logged only in the backend terminal, never
    # exposed in the frontend response.
    logger.info("[OTP DELIVERY] phone=%s code=%s expires_in=600s", session.phone_number, raw_otp)
    return {
        "success":      True,
        "message":      f"OTP sent to {session.phone_number}",
        "expires_in":   600,       # seconds
        "current_step": "otp_verification",
    }


# ---------------------------------------------------------------------------
# verify_otp
# ---------------------------------------------------------------------------

def verify_otp(session_token: str, otp: str, db: Session) -> dict:
    """
    Verify the OTP code. Marks it used on success.
    Advances session to set_new_mpin step.
    """
    session = _get_active_session(session_token, db)

    # Get latest unused OTP for this session
    otp_row: OtpCode | None = (
        db.query(OtpCode)
        .filter(
            OtpCode.recovery_session_id == session.id,
            OtpCode.is_used             == False,
            OtpCode.purpose             == "mpin_recovery",
        )
        .order_by(OtpCode.created_at.desc())
        .first()
    )

    if not otp_row:
        raise ValueError("No active OTP found. Please request a new OTP.")

    # Check expiry
    now = datetime.now(timezone.utc)
    exp = otp_row.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if now > exp:
        otp_row.is_used = True
        db.commit()
        raise ValueError("OTP has expired. Please request a new one.")

    is_correct = verify_password(otp.strip(), otp_row.otp_hash)

    if is_correct:
        otp_row.is_used      = True
        session.status       = RecoveryStatus.otp_verified
        session.current_step = "set_new_mpin"

        db.add(AuditLog(
            user_id     = session.user_id,
            action      = "OTP_VERIFIED",
            entity_type = "recovery_session",
            entity_id   = session.id,
        ))
        db.commit()
        return {
            "success":      True,
            "status":       session.status.value,
            "current_step": "set_new_mpin",
            "message":      "OTP verified. You may now set a new MPIN.",
        }
    else:
        db.commit()
        return {
            "success":      False,
            "status":       session.status.value,
            "current_step": session.current_step,
            "message":      "Incorrect OTP. Please try again.",
        }


# ---------------------------------------------------------------------------
# set_new_mpin
# ---------------------------------------------------------------------------

def set_new_mpin(session_token: str, new_mpin: str, db: Session) -> dict:
    """
    Hash and save the new MPIN. Mark recovery session as completed.
    """
    session = _get_active_session(session_token, db)

    if session.current_step != "set_new_mpin":
        raise ValueError(
            f"Cannot set MPIN at step '{session.current_step}'. "
            "Complete OTP verification first."
        )

    if session.status != RecoveryStatus.otp_verified:
        raise ValueError("OTP must be verified before resetting MPIN.")

    # Hash and save new MPIN
    user: User = db.query(User).filter(User.id == session.user_id).first()
    if not user:
        raise ValueError("User not found.")

    user.mpin_hash = hash_password(new_mpin.strip())

    # Mark session complete
    session.status       = RecoveryStatus.completed
    session.current_step = "completed"

    db.add(AuditLog(
        user_id     = session.user_id,
        action      = "MPIN_RESET",
        entity_type = "user",
        entity_id   = session.user_id,
        metadata_json = json.dumps({"recovery_session_id": session.id}),
    ))
    db.commit()

    return {
        "success":      True,
        "status":       "completed",
        "current_step": "completed",
        "message":      "MPIN successfully reset. You may now login.",
    }
