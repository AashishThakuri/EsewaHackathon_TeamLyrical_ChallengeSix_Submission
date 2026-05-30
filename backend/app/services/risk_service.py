"""
risk_service.py - Qwen-driven recovery risk orchestration.

The browser sends live device/behavior signals, Qwen scores the session, and
the backend decides which recovery layer is unlocked next. Qwen failures are
returned as errors instead of silently falling back to generated decisions.
"""

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.models.audit import AuditLog
from app.models.auth import AttemptStatus, KycQuestion, LoginAttempt, LoginStatus, MpinAttempt
from app.models.recovery import (
    LayerVerificationStatus,
    RecoveryLayerVerification,
    RecoverySession,
    RecoveryStatus,
)
from app.models.risk import RiskSignalLog
from app.schemas.risk_schema import PreloginRiskRequest
from app.utils.validators import REQUIRED_LAYERS, SCORE_RANGES, validate_decision_output

logger = logging.getLogger("risklock.risk_service")


_DECISION_ACTIONS: dict[str, str] = {
    "sms_otp_only": "send_sms_otp_only",
    "open_layer_1_kyc_question": "open_layer_1",
    "open_layer_1_and_layer_2": "open_layer_1_and_layer_2",
    "open_layer_1_layer_2_and_layer_3": "open_all_layers",
    "block_otp_only_reset_and_manual_review": "block_and_manual_review",
}


def _call_engine(signals: dict[str, Any]) -> dict[str, Any]:
    logger.info("Engine: Qwen3 LoRA")
    try:
        from app.services.qwen_service import evaluate_with_qwen

        result = evaluate_with_qwen(signals)
        return result
    except Exception as exc:
        logger.exception("Qwen engine error; recovery scoring cannot continue")
        raise RuntimeError(f"Qwen engine failed: {exc}") from exc


def _passed_layers(session_id: int, db: Session) -> set[str]:
    rows = (
        db.query(RecoveryLayerVerification)
        .filter(
            RecoveryLayerVerification.recovery_session_id == session_id,
            RecoveryLayerVerification.status == LayerVerificationStatus.passed,
        )
        .all()
    )
    return {row.layer_name for row in rows if row.layer_name}


def _next_step_for_decision(decision: str, passed: set[str]) -> str:
    if decision == "block_otp_only_reset_and_manual_review":
        return "blocked"

    effective_passed = set(passed)
    if "strong_identity_verification" in passed:
        effective_passed.update({"kyc_question", "biometric_or_device_credential"})
    elif "biometric_or_device_credential" in passed:
        effective_passed.add("kyc_question")

    for layer in REQUIRED_LAYERS[decision]:
        if layer not in effective_passed:
            if layer == "kyc_question":
                return "layer_1_kyc_question"
            if layer == "biometric_or_device_credential":
                return "layer_2"
            if layer == "strong_identity_verification":
                return "layer_3"

    return "otp_verification"


def _safe_log_signals(signals: dict[str, Any]) -> dict[str, Any]:
    safe = dict(signals)
    token = str(safe.get("session_token", ""))
    if token:
        safe["session_token"] = f"...{token[-8:]}"
    return safe


def _kyc_question_for(session: RecoverySession, db: Session) -> str | None:
    kyc = (
        db.query(KycQuestion)
        .filter(
            KycQuestion.user_id == session.user_id,
            KycQuestion.is_active == True,
        )
        .first()
    )
    return kyc.question if kyc else None


def _recent_failed_attempts(session: RecoverySession, db: Session) -> int:
    since = datetime.now(timezone.utc) - timedelta(hours=1)
    login_failures = (
        db.query(LoginAttempt)
        .filter(
            LoginAttempt.user_id == session.user_id,
            LoginAttempt.login_status == LoginStatus.failed,
            LoginAttempt.created_at >= since,
        )
        .count()
    )
    mpin_failures = (
        db.query(MpinAttempt)
        .filter(
            MpinAttempt.user_id == session.user_id,
            MpinAttempt.attempt_status == AttemptStatus.failed,
            MpinAttempt.created_at >= since,
        )
        .count()
    )
    return int(login_failures + mpin_failures)


def _feature_risk_score(signals: dict[str, Any], session: RecoverySession) -> tuple[int, list[dict[str, str]]]:
    score = 0
    breakdown: list[dict[str, str]] = []
    flags = signals.get("behavior_flags") or {}
    context = signals.get("recovery_context") or {}
    profile = context.get("known_profile") or {}

    def add(signal: str, points: int, why: str) -> None:
        nonlocal score
        if points <= 0:
            return
        score += points
        breakdown.append({"signal": signal, "impact": f"+{points}", "why": why})

    attempts = int(signals.get("failed_mpin_attempts") or 0)
    add("failed_mpin_attempts", min(attempts * 18, 54), f"{attempts} failed attempt(s) were reported for this recovery.")

    recent_failures = int(context.get("recent_failed_attempts") or 0)
    add("recent_failed_attempts", min(recent_failures * 12, 36), f"{recent_failures} failed login/MPIN attempt(s) were found in the last hour.")

    if flags.get("new_device") is True:
        add("behavior_flags.new_device", 18, "The browser reported a new or untrusted device.")

    if flags.get("rapid_requests") is True:
        add("behavior_flags.rapid_requests", 20, "The recovery flow is being attempted unusually quickly.")

    if flags.get("vpn_detected") is True:
        add("behavior_flags.vpn_detected", 25, "VPN/proxy behavior was detected.")

    device_id = str(signals.get("device_id") or "")
    usual_device = str(profile.get("usual_device_id") or "")
    if usual_device and device_id and usual_device not in device_id:
        add("device_id", 12, "The current device fingerprint does not match the user's trusted baseline.")

    os_version = str(signals.get("os_version") or "").lower()
    if "web" in os_version:
        add("os_version", 8, "The request is coming from a web browser rather than the trusted mobile app.")

    city = signals.get("location_city")
    usual_city = profile.get("usual_city")
    if city and usual_city and str(city).lower() != str(usual_city).lower():
        add("location_city", 12, "The reported city differs from the user's normal city.")
    elif city is None:
        add("location_city", 6, "No precise city signal was available for this recovery.")

    sim_carrier = signals.get("sim_carrier")
    usual_carrier = profile.get("usual_sim_carrier")
    if sim_carrier and usual_carrier and str(sim_carrier).lower() != str(usual_carrier).lower():
        add("sim_carrier", 8, "SIM carrier differs from the baseline carrier.")

    tz_offset = flags.get("tz_offset_minutes")
    if tz_offset is not None and abs(int(tz_offset) - 345) > 60:
        add("behavior_flags.tz_offset_minutes", 15, "The browser timezone is not close to Nepal time.")

    hour = flags.get("login_hour_utc")
    start = profile.get("usual_login_hour_start")
    end = profile.get("usual_login_hour_end")
    if hour is not None and start is not None and end is not None:
        local_hour = (int(hour) + 6) % 24
        if not (int(start) <= local_hour <= int(end)):
            add("behavior_flags.login_hour_utc", 10, "The recovery attempt is outside the usual login window.")

    final_score = min(score, 125)
    return final_score, breakdown


def _decision_from_score(score: int, base: dict[str, Any], feature_breakdown: list[dict[str, str]]) -> dict[str, Any]:
    if score <= 30:
        decision = "sms_otp_only"
        risk_level = "LOW"
        route = "none"
    elif score <= 50:
        decision = "open_layer_1_kyc_question"
        risk_level = "MEDIUM"
        route = "none"
    elif score <= 75:
        decision = "open_layer_1_and_layer_2"
        risk_level = "HIGH"
        route = "none"
    elif score <= 100:
        decision = "open_layer_1_layer_2_and_layer_3"
        risk_level = "CRITICAL"
        route = base.get("selected_layer_3_route")
        if route not in ("nagarikta_verification", "selfie_liveness_verification"):
            route = "nagarikta_verification"
    else:
        decision = "block_otp_only_reset_and_manual_review"
        risk_level = "CRITICAL"
        route = "manual_review"

    required = REQUIRED_LAYERS[decision]
    reason = base.get("reason") or "Risk evaluated from live recovery signals."
    if feature_breakdown:
        reason = f"{reason} Backend feature score floor applied from live signals."

    adjusted = dict(base)
    adjusted.update({
        "risk_score": score,
        "risk_level": risk_level,
        "pre_login_recovery_decision": decision,
        "opened_layers": required,
        "layer_3_required": "strong_identity_verification" in required,
        "selected_layer_3_route": route,
        "otp_allowed": decision != "block_otp_only_reset_and_manual_review",
        "mpin_reset_allowed": decision != "block_otp_only_reset_and_manual_review",
        "system_action": _DECISION_ACTIONS[decision],
        "reason": reason,
    })
    adjusted["score_breakdown"] = feature_breakdown + list(base.get("score_breakdown") or [])
    return adjusted


def _qwen_decision_out_of_policy_range(response: dict[str, Any]) -> bool:
    decision = response.get("pre_login_recovery_decision")
    try:
        score = int(response.get("risk_score"))
    except (TypeError, ValueError):
        return True

    limits = SCORE_RANGES.get(decision)
    if not limits:
        return True

    lo, hi = limits
    return not (lo <= score <= hi)


def _qwen_score(response: dict[str, Any]) -> int:
    try:
        return int(response.get("risk_score", 0))
    except (TypeError, ValueError):
        return 0


def _is_high_confidence_normal(response: dict[str, Any]) -> bool:
    classification = str(response.get("behavior_classification") or "").strip().lower()
    confidence = str(response.get("model_confidence") or "").strip().lower()
    critical_reason = str(response.get("critical_reason") or "").strip().lower()
    patterns = response.get("main_patterns_detected") or []

    normal_labels = {"normal", "normal_user", "legitimate", "legitimate_user"}
    confident_labels = {"high", "very_high", "strong"}
    no_critical = critical_reason in {"", "none", "null", "n/a"}

    return (
        classification in normal_labels
        and confidence in confident_labels
        and no_critical
        and isinstance(patterns, list)
        and len(patterns) == 0
    )


def _log_qwen_decision(
    raw_response: dict[str, Any],
    cleaned: dict[str, Any],
    next_step: str,
    passed_layers: set[str],
) -> None:
    decision = cleaned["pre_login_recovery_decision"]
    score = cleaned["risk_score"]
    lo, hi = SCORE_RANGES[decision]

    logger.info("\n%s", "=" * 72)
    logger.info("[RISKLOCK QWEN DECISION]")
    logger.info("score       : %s / 140", score)
    logger.info("score range : %s-%s for %s", lo, hi, decision)
    logger.info("risk level  : %s", cleaned["risk_level"])
    logger.info("decision    : %s", decision)
    logger.info("required    : %s", REQUIRED_LAYERS[decision])
    logger.info("passed      : %s", sorted(passed_layers))
    logger.info("next step   : %s", next_step)
    logger.info("layer 3     : required=%s route=%s",
                cleaned["layer_3_required"], cleaned["selected_layer_3_route"])
    logger.info("otp allowed : %s", cleaned["otp_allowed"])
    logger.info("action      : %s", cleaned["system_action"])
    logger.info("reason      : %s", cleaned["reason"])

    score_breakdown = raw_response.get("score_breakdown") or []
    if score_breakdown:
        logger.info("[SCORE BREAKDOWN]")
        for item in score_breakdown:
            if isinstance(item, dict):
                logger.info(
                    "- %s %s: %s",
                    item.get("signal", "signal"),
                    item.get("impact", ""),
                    item.get("why", ""),
                )
            else:
                logger.info("- %s", item)

    for key in (
        "behavior_classification",
        "main_patterns_detected",
        "positive_patterns",
        "false_positive_guardrails",
        "critical_reason",
        "model_confidence",
        "baseline_update_reason",
    ):
        if key in raw_response:
            logger.info("%s: %s", key, raw_response[key])
    logger.info("%s\n", "=" * 72)


def evaluate_risk(payload: PreloginRiskRequest, db: Session) -> dict:
    session: RecoverySession | None = (
        db.query(RecoverySession)
        .filter(RecoverySession.session_token == payload.session_token)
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
        raise ValueError("This recovery session is blocked.")

    passed_layers = _passed_layers(session.id, db)
    recent_failed_attempts = _recent_failed_attempts(session, db)
    profile = session.user.profile if session.user else None
    signals = payload.model_dump()
    signals["recovery_context"] = {
        "session_status": session.status.value,
        "current_step": session.current_step,
        "passed_layers": sorted(passed_layers),
        "previous_risk_score": session.risk_score,
        "previous_decision": session.recovery_decision,
        "recent_failed_attempts": recent_failed_attempts,
        "known_profile": {
            "usual_device_id": profile.usual_device_id if profile else None,
            "usual_city": profile.usual_city if profile else None,
            "usual_country": profile.usual_country if profile else None,
            "usual_login_hour_start": profile.usual_login_hour_start if profile else None,
            "usual_login_hour_end": profile.usual_login_hour_end if profile else None,
            "usual_sim_carrier": profile.usual_sim_carrier if profile else None,
        },
    }
    feature_score, feature_breakdown = _feature_risk_score(signals, session)
    signals["backend_feature_score"] = {
        "score_floor": feature_score,
        "breakdown": feature_breakdown,
    }

    logger.info(
        "[RISKLOCK INPUT] %s",
        json.dumps(_safe_log_signals(signals), ensure_ascii=False, default=str),
    )

    raw_response = _call_engine(signals)
    raw_score = _qwen_score(raw_response)
    high_confidence_normal = _is_high_confidence_normal(raw_response)
    decision_needs_alignment = _qwen_decision_out_of_policy_range(raw_response)
    if high_confidence_normal and feature_score < 101:
        logger.info(
            "Qwen high-confidence normal pattern accepted; extra recovery layers "
            "will not be added. raw_score=%s feature_floor=%s raw_decision=%s",
            raw_score,
            feature_score,
            raw_response.get("pre_login_recovery_decision"),
        )
        raw_response = _decision_from_score(min(max(raw_score, 0), 30), raw_response, [])
    elif feature_score > raw_score or decision_needs_alignment:
        adjusted_score = max(feature_score, raw_score)
        logger.info(
            "Backend policy aligned Qwen output: raw_score=%s feature_floor=%s "
            "adjusted_score=%s raw_decision=%s",
            raw_score,
            feature_score,
            adjusted_score,
            raw_response.get("pre_login_recovery_decision"),
        )
        raw_response = _decision_from_score(adjusted_score, raw_response, feature_breakdown)
    try:
        cleaned = validate_decision_output(raw_response, signals)
    except ValueError as exc:
        logger.exception("Risk model output failed validation")
        raise RuntimeError(f"Risk model output failed validation: {exc}") from exc

    decision = cleaned["pre_login_recovery_decision"]
    risk_score = cleaned["risk_score"]
    risk_level = cleaned["risk_level"]
    route = cleaned["selected_layer_3_route"]
    next_step = _next_step_for_decision(decision, passed_layers)
    required_layers = REQUIRED_LAYERS[decision]
    available_layers = [layer for layer in required_layers if layer not in passed_layers]

    _log_qwen_decision(raw_response, cleaned, next_step, passed_layers)

    stored_response = {
        **raw_response,
        "fallback_used": False,
        "engine_used": "qwen",
        "backend_next_step": next_step,
        "passed_layers": sorted(passed_layers),
        "required_layers": required_layers,
        "backend_feature_score": feature_score,
        "backend_feature_breakdown": feature_breakdown,
    }

    db.add(RiskSignalLog(
        recovery_session_id=session.id,
        user_id=session.user_id,
        signals_json=json.dumps(signals, default=str),
        model_response_json=json.dumps(stored_response, default=str),
        risk_score=risk_score,
        decision=decision,
    ))

    if decision == "block_otp_only_reset_and_manual_review":
        session.status = RecoveryStatus.blocked
    elif session.status in (RecoveryStatus.started, RecoveryStatus.risk_evaluated):
        session.status = RecoveryStatus.risk_evaluated

    session.risk_score = risk_score
    session.risk_level = risk_level
    session.recovery_decision = decision
    session.selected_layer_3_route = route
    session.current_step = next_step

    db.add(AuditLog(
        user_id=session.user_id,
        action="RISK_EVALUATED",
        entity_type="recovery_session",
        entity_id=session.id,
        metadata_json=json.dumps({
            "engine": stored_response["engine_used"],
            "fallback_used": False,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "decision": decision,
            "next_step": next_step,
            "passed_layers": sorted(passed_layers),
        }),
    ))
    db.commit()

    return {
        "session_token": payload.session_token,
        "current_step": next_step,
        "status": session.status.value,
        "selected_layer_3_route": cleaned["selected_layer_3_route"],
        "layer_3_required": cleaned["layer_3_required"],
        "otp_allowed": cleaned["otp_allowed"],
        "mpin_reset_allowed": cleaned["mpin_reset_allowed"],
        "required_layers": required_layers,
        "passed_layers": sorted(passed_layers),
        "available_layers": available_layers,
        "next_required_layer": next_step,
        "kyc_question": _kyc_question_for(session, db),
    }
