import re
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator, model_validator


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _validate_phone(v: str) -> str:
    v = v.strip()
    if not v:
        raise ValueError("phone_number is required")
    if not re.fullmatch(r"[+]?\d{7,15}", v):
        raise ValueError("phone_number must be 7-15 digits (optionally prefixed with +)")
    return v


def _validate_mpin(v: str) -> str:
    v = v.strip()
    if not re.fullmatch(r"\d{4}|\d{6}", v):
        raise ValueError("mpin must be exactly 4 or 6 digits")
    return v


# ---------------------------------------------------------------------------
# Register
# ---------------------------------------------------------------------------

class RegisterRequest(BaseModel):
    full_name:    str
    phone_number: str
    email:        Optional[str] = None
    password:     str
    mpin:         str

    @field_validator("phone_number")
    @classmethod
    def check_phone(cls, v: str) -> str:
        return _validate_phone(v)

    @field_validator("password")
    @classmethod
    def check_password(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("password must be at least 6 characters")
        return v

    @field_validator("mpin")
    @classmethod
    def check_mpin(cls, v: str) -> str:
        return _validate_mpin(v)

    @field_validator("full_name")
    @classmethod
    def check_full_name(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("full_name must be at least 2 characters")
        return v

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------

class LoginRequest(BaseModel):
    phone_number: str
    password:     str

    @field_validator("phone_number")
    @classmethod
    def check_phone(cls, v: str) -> str:
        return _validate_phone(v)

    @field_validator("password")
    @classmethod
    def check_password(cls, v: str) -> str:
        if len(v) < 4:
            raise ValueError("password or mpin must be at least 4 characters")
        return v

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# MPIN
# ---------------------------------------------------------------------------

class VerifyMpinRequest(BaseModel):
    mpin: str

    @field_validator("mpin")
    @classmethod
    def check_mpin(cls, v: str) -> str:
        return _validate_mpin(v)

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Responses
# ---------------------------------------------------------------------------

class UserResponse(BaseModel):
    id:             int
    full_name:      str
    phone_number:   str
    email:          Optional[str]
    kyc_status:     str
    account_status: str

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    user:         UserResponse

    model_config = {"from_attributes": True}
