"""
validators.py — Validate and sanitise the AI risk-engine decision output.

validate_decision_output() is called after the Qwen API responds.
It ensures the model returned a coherent, safe decision before we act on it.
If the model response is invalid or inconsistent after policy alignment, we
raise ValueError and the API returns an error instead of guessing.
"""

from typing import Any

# ---------------------------------------------------------------------------
# Allowed values
# ---------------------------------------------------------------------------

ALLOWED_DECISIONS: set[str] = {
    "sms_otp_only",
    "open_layer_1_kyc_question",
    "open_layer_1_and_layer_2",
    "open_layer_1_layer_2_and_layer_3",
    "block_otp_only_reset_and_manual_review",
}

ALLOWED_ROUTES: set[str] = {
    "none",
    "nagarikta_verification",
    "selfie_liveness_verification",
    "manual_review",
}

# decision → (score_min, score_max)
SCORE_RANGES: dict[str, tuple[int, int]] = {
    "sms_otp_only":                             (0,   30),
    "open_layer_1_kyc_question":                (31,  50),
    "open_layer_1_and_layer_2":                 (51,  75),
    "open_layer_1_layer_2_and_layer_3":         (76,  100),
    "block_otp_only_reset_and_manual_review":   (101, 140),
}

# decision → required opened_layers (order-independent subset check)
REQUIRED_LAYERS: dict[str, list[str]] = {
    "sms_otp_only":                             [],
    "open_layer_1_kyc_question":                ["kyc_question"],
    "open_layer_1_and_layer_2":                 ["kyc_question", "biometric_or_device_credential"],
    "open_layer_1_layer_2_and_layer_3":         [
        "kyc_question",
        "biometric_or_device_credential",
        "strong_identity_verification",
    ],
    "block_otp_only_reset_and_manual_review":   [],
}


# ---------------------------------------------------------------------------
# Main validator
# ---------------------------------------------------------------------------

def validate_decision_output(
    model_response: dict[str, Any],
    signals: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Validate the raw dict returned by the Qwen AI risk engine.

    Args:
        model_response: The AI's JSON-parsed response.
        signals:        (optional) Original request signals — reserved for
                        future cross-checks (e.g. score vs failed_mpin_attempts).

    Returns:
        A cleaned, validated copy of `model_response`.

    Raises:
        ValueError: If any field is missing, out-of-range, or logically inconsistent.
    """
    cleaned: dict[str, Any] = {}

    # ── 1. decision ──────────────────────────────────────────────────────────
    decision: str = str(model_response.get("pre_login_recovery_decision", "")).strip()
    if decision not in ALLOWED_DECISIONS:
        raise ValueError(
            f"Invalid decision '{decision}'. Allowed: {sorted(ALLOWED_DECISIONS)}"
        )
    cleaned["pre_login_recovery_decision"] = decision

    # ── 2. risk_score ────────────────────────────────────────────────────────
    try:
        risk_score = int(model_response["risk_score"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("risk_score must be an integer") from exc

    lo, hi = SCORE_RANGES[decision]
    if not (lo <= risk_score <= hi):
        raise ValueError(
            f"risk_score {risk_score} is out of range [{lo}, {hi}] for decision '{decision}'"
        )
    cleaned["risk_score"] = risk_score

    # ── 3. risk_level ────────────────────────────────────────────────────────
    risk_level: str = str(model_response.get("risk_level", "")).strip().upper()
    if risk_level not in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
        raise ValueError(
            f"Invalid risk_level '{risk_level}'. Must be LOW | MEDIUM | HIGH | CRITICAL"
        )
    cleaned["risk_level"] = risk_level

    # ── 4. opened_layers ─────────────────────────────────────────────────────
    raw_layers = model_response.get("opened_layers", [])
    if not isinstance(raw_layers, list):
        raise ValueError("opened_layers must be a list")
    opened_layers: list[str] = [str(l).strip() for l in raw_layers]

    required = REQUIRED_LAYERS[decision]
    for layer in required:
        if layer not in opened_layers:
            raise ValueError(
                f"Decision '{decision}' requires layer '{layer}' in opened_layers"
            )
    cleaned["opened_layers"] = opened_layers

    # ── 5. layer_3_required ──────────────────────────────────────────────────
    layer_3_required = bool(model_response.get("layer_3_required", False))
    if decision == "sms_otp_only" and layer_3_required:
        raise ValueError("layer_3_required must be False when decision is 'sms_otp_only'")
    cleaned["layer_3_required"] = layer_3_required

    # ── 6. selected_layer_3_route ────────────────────────────────────────────
    route: str = str(model_response.get("selected_layer_3_route", "none")).strip()
    if route not in ALLOWED_ROUTES:
        raise ValueError(
            f"Invalid selected_layer_3_route '{route}'. Allowed: {sorted(ALLOWED_ROUTES)}"
        )

    if decision == "sms_otp_only" and route != "none":
        raise ValueError("selected_layer_3_route must be 'none' when decision is 'sms_otp_only'")

    if decision == "open_layer_1_layer_2_and_layer_3" and route == "none":
        raise ValueError(
            "selected_layer_3_route must not be 'none' when decision is "
            "'open_layer_1_layer_2_and_layer_3'"
        )

    if decision == "block_otp_only_reset_and_manual_review" and route != "manual_review":
        raise ValueError(
            "selected_layer_3_route must be 'manual_review' when decision is "
            "'block_otp_only_reset_and_manual_review'"
        )

    cleaned["selected_layer_3_route"] = route

    # ── 7. otp_allowed ───────────────────────────────────────────────────────
    otp_allowed = bool(model_response.get("otp_allowed", True))
    if decision == "block_otp_only_reset_and_manual_review" and otp_allowed:
        raise ValueError(
            "otp_allowed must be False when decision is 'block_otp_only_reset_and_manual_review'"
        )
    cleaned["otp_allowed"] = otp_allowed

    # ── 8. mpin_reset_allowed ────────────────────────────────────────────────
    cleaned["mpin_reset_allowed"] = bool(model_response.get("mpin_reset_allowed", False))

    # ── 9. system_action & reason ────────────────────────────────────────────
    system_action = str(model_response.get("system_action", "")).strip()
    reason        = str(model_response.get("reason", "")).strip()

    if not system_action:
        raise ValueError("system_action is required and must not be empty")
    if not reason:
        raise ValueError("reason is required and must not be empty")

    cleaned["system_action"] = system_action
    cleaned["reason"]        = reason

    return cleaned
