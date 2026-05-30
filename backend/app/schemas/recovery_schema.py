import re
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, field_validator


# ---------------------------------------------------------------------------
# Layer 3 route enum
# ---------------------------------------------------------------------------

class Layer3Route(str, Enum):
    none                        = "none"
    nagarikta_verification      = "nagarikta_verification"
    selfie_liveness_verification = "selfie_liveness_verification"
    manual_review               = "manual_review"


# ---------------------------------------------------------------------------
# MPIN validator (reused across recovery schemas)
# ---------------------------------------------------------------------------

def _validate_mpin(v: str) -> str:
    v = v.strip()
    if not re.fullmatch(r"\d{4}|\d{6}", v):
        raise ValueError("mpin must be exactly 4 or 6 digits")
    return v


def _require_session_token(v: str) -> str:
    if not v or not v.strip():
        raise ValueError("session_token is required")
    return v.strip()


# ---------------------------------------------------------------------------
# Start Recovery
# ---------------------------------------------------------------------------

class StartRecoveryRequest(BaseModel):
    phone_number: str

    @field_validator("phone_number")
    @classmethod
    def check_phone(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("phone_number is required")
        if not re.fullmatch(r"[+]?\d{7,15}", v):
            raise ValueError("phone_number must be 7-15 digits")
        return v

    model_config = {"from_attributes": True}


class StartRecoveryResponse(BaseModel):
    session_token: str
    status:        str
    expires_at:    datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Layer 1 — OTP
# ---------------------------------------------------------------------------

class SendOtpRequest(BaseModel):
    session_token: str

    @field_validator("session_token")
    @classmethod
    def check_token(cls, v: str) -> str:
        return _require_session_token(v)

    model_config = {"from_attributes": True}


class VerifyOtpRequest(BaseModel):
    session_token: str
    otp:           str

    @field_validator("session_token")
    @classmethod
    def check_token(cls, v: str) -> str:
        return _require_session_token(v)

    @field_validator("otp")
    @classmethod
    def check_otp(cls, v: str) -> str:
        v = v.strip()
        if not re.fullmatch(r"\d{4,8}", v):
            raise ValueError("otp must be 4-8 digits")
        return v

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Layer 1 — KYC Question
# ---------------------------------------------------------------------------

class VerifyLayer1Request(BaseModel):
    """Verify the user's saved KYC security question answer."""
    session_token: str
    answer:        str

    @field_validator("session_token")
    @classmethod
    def check_token(cls, v: str) -> str:
        return _require_session_token(v)

    @field_validator("answer")
    @classmethod
    def check_answer(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 1:
            raise ValueError("answer cannot be empty")
        return v

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Layer 2 — Device Credential
# ---------------------------------------------------------------------------

class VerifyLayer2Request(BaseModel):
    """Confirm device biometric / credential check result from the app."""
    session_token:              str
    device_credential_passed:   Optional[bool] = None
    challenge_token:            Optional[str] = None
    client_data_json:           Optional[str] = None
    credential_id:              Optional[str] = None
    attestation_object:         Optional[str] = None

    @field_validator("session_token")
    @classmethod
    def check_token(cls, v: str) -> str:
        return _require_session_token(v)

    model_config = {"from_attributes": True}


class BeginLayer2CredentialRequest(BaseModel):
    session_token: str

    @field_validator("session_token")
    @classmethod
    def check_token(cls, v: str) -> str:
        return _require_session_token(v)

    model_config = {"from_attributes": True}


class BeginLayer2CredentialResponse(BaseModel):
    challenge:       str
    challenge_token: str
    timeout_ms:      int

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Layer 3 — Identity Upload
# ---------------------------------------------------------------------------

class VerifyLayer3Request(BaseModel):
    """Notify backend of Layer 3 upload result (file already uploaded separately)."""
    session_token: str
    route:         Layer3Route
    status:        str  # "uploaded" | "passed" | "failed"
    file_name:     Optional[str] = None
    file_size:     Optional[int] = None
    mime_type:     Optional[str] = None
    file_sha256:   Optional[str] = None

    @field_validator("session_token")
    @classmethod
    def check_token(cls, v: str) -> str:
        return _require_session_token(v)

    @field_validator("file_sha256")
    @classmethod
    def check_file_sha256(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip().lower()
        if not re.fullmatch(r"[a-f0-9]{64}", v):
            raise ValueError("file_sha256 must be a SHA-256 hex digest")
        return v

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Set New MPIN (final step)
# ---------------------------------------------------------------------------

class SetNewMpinRequest(BaseModel):
    session_token: str
    new_mpin:      str

    @field_validator("session_token")
    @classmethod
    def check_token(cls, v: str) -> str:
        return _require_session_token(v)

    @field_validator("new_mpin")
    @classmethod
    def check_mpin(cls, v: str) -> str:
        return _validate_mpin(v)

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Generic Recovery Response
# ---------------------------------------------------------------------------

class GenericRecoveryResponse(BaseModel):
    success:      bool
    status:       str
    current_step: str
    message:      str

    model_config = {"from_attributes": True}
