from typing import Any, Dict, List, Optional

from pydantic import BaseModel, field_validator


# ---------------------------------------------------------------------------
# Pre-login Risk Evaluation
# ---------------------------------------------------------------------------

class PreloginRiskRequest(BaseModel):
    """
    Signals collected on the device before login is attempted.
    Sent to the backend which forwards them to Qwen AI for scoring.
    """
    session_token:        str
    device_id:            Optional[str] = None
    app_version:          Optional[str] = None
    os_version:           Optional[str] = None
    ip_address:           Optional[str] = None
    location_city:        Optional[str] = None
    location_country:     Optional[str] = None
    sim_carrier:          Optional[str] = None
    failed_mpin_attempts: int = 0
    behavior_flags:       Dict[str, Any] = {}

    @field_validator("session_token")
    @classmethod
    def check_session_token(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("session_token is required")
        return v.strip()

    model_config = {"from_attributes": True}


class PreloginRiskResponse(BaseModel):
    """
    Decision returned by the risk engine after AI evaluation.
    Controls which recovery layers are unlocked for the user.
    """
    risk_score:                  int
    risk_level:                  str           # LOW | MEDIUM | HIGH | CRITICAL
    pre_login_recovery_decision: str           # e.g. "proceed" | "challenge" | "block"
    opened_layers:               List[str]     # e.g. ["layer_1", "layer_2"]
    layer_3_required:            bool
    selected_layer_3_route:      str           # none | nagarikta_verification | ...
    otp_allowed:                 bool
    mpin_reset_allowed:          bool
    system_action:               str           # e.g. "send_otp" | "lock_account"
    reason:                      str           # human-readable explanation

    model_config = {"from_attributes": True}
