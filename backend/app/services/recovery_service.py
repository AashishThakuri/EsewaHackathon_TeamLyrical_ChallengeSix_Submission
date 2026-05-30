"""
recovery_service.py — Business logic for the full Forgot-MPIN recovery flow.

Covers:
  start_recovery()       — create session
  verify_layer_1()       — KYC security question
  verify_layer_2()       — device biometric / credential
  verify_layer_3()       — identity document upload
"""

import json
import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.config import settings
from app.models.user     import User
from app.models.auth     import KycQuestion
from app.models.recovery import (
    RecoverySession, RecoveryStatus,
    RecoveryLayerVerification, LayerVerificationStatus,
    IdentityVerificationUpload, IdentityVerificationStatus, IdentityVerificationType,
)
from app.models.audit    import AuditLog
from app.utils.security  import verify_password


# ---------------------------------------------------------------------------
# Helper — load + guard session
# ---------------------------------------------------------------------------

def _get_active_session(session_token: str, db: Session) -> RecoverySession:
    """Load session by token; raise ValueError if missing, expired or blocked."""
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
        raise ValueError("This session is blocked. Please contact support.")

    return session


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode((value + padding).encode("ascii"))


def _sign_payload(payload: dict[str, Any]) -> str:
    body = _b64url_encode(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    sig = hmac.new(settings.JWT_SECRET_KEY.encode("utf-8"), body.encode("ascii"), hashlib.sha256).digest()
    return f"{body}.{_b64url_encode(sig)}"


def _verify_signed_payload(token: str) -> dict[str, Any]:
    try:
        body, sig = token.split(".", 1)
    except ValueError as exc:
        raise ValueError("Invalid device challenge.") from exc

    expected = _b64url_encode(
        hmac.new(settings.JWT_SECRET_KEY.encode("utf-8"), body.encode("ascii"), hashlib.sha256).digest()
    )
    if not hmac.compare_digest(sig, expected):
        raise ValueError("Invalid device challenge.")

    try:
        return json.loads(_b64url_decode(body).decode("utf-8"))
    except (ValueError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid device challenge.") from exc


def _require_layer_2_ready(session: RecoverySession) -> None:
    decision = session.recovery_decision or ""
    if decision not in (
        "open_layer_1_kyc_question",
        "open_layer_1_and_layer_2",
        "open_layer_1_layer_2_and_layer_3",
    ):
        raise ValueError("Layer 2 is not required for this session.")

    if session.current_step not in ("layer_1_kyc_question", "layer_2"):
        raise ValueError(
            f"Cannot verify Layer 2 at step '{session.current_step}'. "
            "Complete the previous step first."
        )


def _validate_device_assertion(
    session: RecoverySession,
    challenge_token: str | None,
    client_data_json: str | None,
    credential_id: str | None,
    attestation_object: str | None,
) -> dict[str, Any]:
    if not challenge_token or not client_data_json or not credential_id or not attestation_object:
        raise ValueError("Device credential proof is required.")

    payload = _verify_signed_payload(challenge_token)
    if payload.get("sid") != session.id:
        raise ValueError("Device challenge does not match this session.")

    exp = datetime.fromtimestamp(int(payload.get("exp", 0)), tz=timezone.utc)
    if datetime.now(timezone.utc) > exp:
        raise ValueError("Device challenge expired. Please try again.")

    try:
        client_data = json.loads(_b64url_decode(client_data_json).decode("utf-8"))
    except (ValueError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid device credential response.") from exc

    if client_data.get("challenge") != payload.get("challenge"):
        raise ValueError("Device challenge response mismatch.")

    if client_data.get("type") not in ("webauthn.create", "webauthn.get"):
        raise ValueError("Unsupported device credential response.")

    origin = str(client_data.get("origin") or "")
    if not (
        origin.startswith("http://127.0.0.1")
        or origin.startswith("http://localhost")
        or origin.startswith("https://")
    ):
        raise ValueError("Device credential origin is not trusted.")

    if len(_b64url_decode(attestation_object)) < 64:
        raise ValueError("Device credential response is incomplete.")

    return {
        "challenge": payload.get("challenge"),
        "client_type": client_data.get("type"),
        "origin": origin,
        "credential_id_prefix": credential_id[:16],
        "attestation_bytes": len(_b64url_decode(attestation_object)),
    }


def _validate_identity_evidence(
    route: str,
    upload_status: str,
    file_name: str | None,
    file_size: int | None,
    mime_type: str | None,
    file_sha256: str | None,
) -> dict[str, Any]:
    if upload_status not in ("uploaded", "passed"):
        raise ValueError("Identity verification was not completed.")

    name = (file_name or "").strip()
    mime = (mime_type or "").strip().lower()
    digest = (file_sha256 or "").strip().lower()
    size = int(file_size or 0)

    if not name:
        raise ValueError("Identity image file name is required.")
    if mime not in {"image/jpeg", "image/png", "image/webp"}:
        raise ValueError("Identity image must be JPG, PNG, or WebP.")
    if size < 10_000 or size > 8_000_000:
        raise ValueError("Identity image size is outside the allowed range.")
    if not digest or len(digest) != 64:
        raise ValueError("Identity image checksum is required.")

    if route == "selfie_liveness_verification":
        evidence_type = "selfie_liveness_image"
    else:
        evidence_type = "citizenship_image"

    return {
        "route": route,
        "evidence_type": evidence_type,
        "file_name": name[:120],
        "file_size": size,
        "mime_type": mime,
        "file_sha256": digest,
    }


def _next_step_after_layer_1(decision: str) -> str:
    return "risk_evaluation"


def _next_step_after_layer_2(session: RecoverySession) -> str:
    return "risk_evaluation"


# ---------------------------------------------------------------------------
# start_recovery
# ---------------------------------------------------------------------------

def start_recovery(phone_number: str, db: Session) -> dict:
    """
    Initiate a Forgot-MPIN recovery session.
    Returns session_token, status, expires_at.
    """
    user: User | None = (
        db.query(User)
        .filter(User.phone_number == phone_number.strip())
        .first()
    )

    if not user:
        raise ValueError(
            "If this number is registered, a recovery session has been created."
        )

    token      = secrets.token_urlsafe(48)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)

    session = RecoverySession(
        user_id                = user.id,
        session_token          = token,
        phone_number           = phone_number.strip(),
        status                 = RecoveryStatus.started,
        selected_layer_3_route = "none",
        current_step           = "risk_evaluation",
        expires_at             = expires_at,
    )
    db.add(session)
    db.flush()

    db.add(AuditLog(
        user_id     = user.id,
        action      = "RECOVERY_STARTED",
        entity_type = "recovery_session",
        entity_id   = session.id,
    ))
    db.commit()
    db.refresh(session)

    return {
        "session_token": token,
        "status":        session.status.value,
        "expires_at":    expires_at.isoformat(),
    }


# ---------------------------------------------------------------------------
# verify_layer_1 — KYC security question
# ---------------------------------------------------------------------------

def verify_layer_1(session_token: str, answer: str, db: Session) -> dict:
    """
    Verify the user's KYC security-question answer.

    Decision must require layer 1 (anything except sms_otp_only / blocked).
    """
    session = _get_active_session(session_token, db)

    decision = session.recovery_decision or ""
    if decision in ("", "sms_otp_only"):
        raise ValueError(
            "Layer 1 is not required for this session. "
            "Proceed to OTP verification."
        )

    # Guard: must be at the right step
    if session.current_step not in ("layer_1_kyc_question",):
        raise ValueError(
            f"Cannot verify Layer 1 at step '{session.current_step}'. "
            "Complete the previous step first."
        )

    # Get active KYC question for this user
    kyc: KycQuestion | None = (
        db.query(KycQuestion)
        .filter(
            KycQuestion.user_id  == session.user_id,
            KycQuestion.is_active == True,
        )
        .first()
    )
    if not kyc:
        raise ValueError("No active KYC question found for this user.")

    is_correct = verify_password(answer.strip().lower(), kyc.answer_hash)

    # ── Persist layer verification row ───────────────────────────────────
    lv_status = (
        LayerVerificationStatus.passed
        if is_correct
        else LayerVerificationStatus.failed
    )
    layer_row = RecoveryLayerVerification(
        recovery_session_id = session.id,
        layer_name          = "kyc_question",
        verification_type   = "kyc_answer",
        status              = lv_status,
        attempt_count       = 1,
        verified_at         = datetime.now(timezone.utc) if is_correct else None,
    )
    db.add(layer_row)

    if is_correct:
        next_step        = _next_step_after_layer_1(decision)
        session.status   = RecoveryStatus.layer_1_passed
        session.current_step = next_step

        db.add(AuditLog(
            user_id     = session.user_id,
            action      = "LAYER_1_PASSED",
            entity_type = "recovery_session",
            entity_id   = session.id,
        ))
        db.commit()
        return {
            "success":      True,
            "status":       session.status.value,
            "current_step": next_step,
            "message":      "KYC question answered correctly. Re-evaluating risk.",
        }
    else:
        db.commit()
        return {
            "success":      False,
            "status":       session.status.value,
            "current_step": session.current_step,
            "message":      "Incorrect answer. Please try again.",
        }


# ---------------------------------------------------------------------------
# begin_layer_2_credential — Device biometric / credential challenge
# ---------------------------------------------------------------------------

def begin_layer_2_credential(session_token: str, db: Session) -> dict:
    session = _get_active_session(session_token, db)
    _require_layer_2_ready(session)

    challenge = _b64url_encode(secrets.token_bytes(32))
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=2)
    challenge_token = _sign_payload({
        "sid": session.id,
        "uid": session.user_id,
        "challenge": challenge,
        "exp": int(expires_at.timestamp()),
    })

    return {
        "challenge": challenge,
        "challenge_token": challenge_token,
        "timeout_ms": 60_000,
    }


# ---------------------------------------------------------------------------
# verify_layer_2 — Device biometric / credential
# ---------------------------------------------------------------------------

def verify_layer_2(
    session_token: str,
    device_credential_passed: bool | None,
    challenge_token: str | None,
    client_data_json: str | None,
    credential_id: str | None,
    attestation_object: str | None,
    db: Session,
) -> dict:
    """
    Verify a device biometric / credential response.
    """
    session = _get_active_session(session_token, db)
    _require_layer_2_ready(session)

    proof_metadata: dict[str, Any] | None = None
    if device_credential_passed is False:
        lv_status = LayerVerificationStatus.failed
    else:
        proof_metadata = _validate_device_assertion(
            session,
            challenge_token,
            client_data_json,
            credential_id,
            attestation_object,
        )
        lv_status = LayerVerificationStatus.passed

    layer_row = RecoveryLayerVerification(
        recovery_session_id = session.id,
        layer_name          = "biometric_or_device_credential",
        verification_type   = "device_credential",
        status              = lv_status,
        attempt_count       = 1,
        metadata_json       = json.dumps(proof_metadata) if proof_metadata else None,
        verified_at         = datetime.now(timezone.utc) if lv_status == LayerVerificationStatus.passed else None,
    )
    db.add(layer_row)

    if lv_status == LayerVerificationStatus.passed:
        next_step            = _next_step_after_layer_2(session)
        session.status       = RecoveryStatus.layer_2_passed
        session.current_step = next_step

        db.add(AuditLog(
            user_id     = session.user_id,
            action      = "LAYER_2_PASSED",
            entity_type = "recovery_session",
            entity_id   = session.id,
        ))
        db.commit()
        return {
            "success":      True,
            "status":       session.status.value,
            "current_step": next_step,
            "message":      "Device credential verified. Re-evaluating risk.",
        }
    else:
        db.commit()
        return {
            "success":      False,
            "status":       session.status.value,
            "current_step": session.current_step,
            "message":      "Device credential check failed.",
        }


# ---------------------------------------------------------------------------
# verify_layer_3 — Identity document upload
# ---------------------------------------------------------------------------

def verify_layer_3(
    session_token: str,
    route:         str,
    upload_status: str,
    file_name:     str | None,
    file_size:     int | None,
    mime_type:     str | None,
    file_sha256:   str | None,
    db:            Session,
) -> dict:
    """
    Handle Layer 3 identity-document verification result.

    `route`         — must match session.selected_layer_3_route
                      (manual_review is always accepted as a valid route).
    `upload_status` — "passed" | "failed" | "uploaded"
    """
    session = _get_active_session(session_token, db)

    decision = session.recovery_decision or ""
    if decision in ("", "sms_otp_only"):
        raise ValueError("Layer 3 is not required for this session.")

    if session.current_step not in ("layer_1_kyc_question", "layer_2", "layer_3"):
        raise ValueError(
            f"Cannot verify Layer 3 at step '{session.current_step}'. "
            "Complete previous layers first."
        )

    expected_route = session.selected_layer_3_route or "none"
    valid_identity_routes = {
        IdentityVerificationType.nagarikta_verification.value,
        IdentityVerificationType.selfie_liveness_verification.value,
    }
    if route not in valid_identity_routes:
        raise ValueError("Choose either citizenship verification or live photo.")
    if expected_route == "manual_review":
        raise ValueError(
            "This recovery request needs support assistance."
        )

    try:
        evidence = _validate_identity_evidence(
            route,
            upload_status,
            file_name,
            file_size,
            mime_type,
            file_sha256,
        )
        is_passed = True
    except ValueError:
        if upload_status == "failed":
            evidence = {
                "route": route,
                "upload_status": upload_status,
                "file_name": file_name,
                "file_size": file_size,
                "mime_type": mime_type,
            }
            is_passed = False
        else:
            raise

    lv_status = (
        LayerVerificationStatus.passed
        if is_passed
        else LayerVerificationStatus.failed
    )
    layer_row = RecoveryLayerVerification(
        recovery_session_id = session.id,
        layer_name          = "strong_identity_verification",
        verification_type   = route,
        status              = lv_status,
        attempt_count       = 1,
        metadata_json       = json.dumps(evidence),
        verified_at         = datetime.now(timezone.utc) if is_passed else None,
    )
    db.add(layer_row)

    if route in (
        IdentityVerificationType.nagarikta_verification.value,
        IdentityVerificationType.selfie_liveness_verification.value,
    ):
        db.add(IdentityVerificationUpload(
            recovery_session_id = session.id,
            user_id             = session.user_id,
            verification_type   = IdentityVerificationType(route),
            file_path           = evidence.get("file_name"),
            status              = (
                IdentityVerificationStatus.passed
                if is_passed
                else IdentityVerificationStatus.failed
            ),
            metadata_json       = json.dumps(evidence),
        ))

    if is_passed:
        session.status       = RecoveryStatus.layer_3_passed
        session.current_step = "risk_evaluation"

        db.add(AuditLog(
            user_id     = session.user_id,
            action      = "LAYER_3_PASSED",
            entity_type = "recovery_session",
            entity_id   = session.id,
        ))
        db.commit()
        return {
            "success":      True,
            "status":       session.status.value,
            "current_step": "risk_evaluation",
            "message":      "Identity verified. Re-evaluating risk.",
        }
    else:
        db.commit()
        return {
            "success":      False,
            "status":       session.status.value,
            "current_step": session.current_step,
            "message":      "Identity verification failed. Please retry.",
        }
