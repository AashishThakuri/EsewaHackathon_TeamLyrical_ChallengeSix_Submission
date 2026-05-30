import enum

from sqlalchemy import (
    BigInteger, Boolean, Column, DateTime, Enum,
    ForeignKey, Integer, String, Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------
class KycStatus(str, enum.Enum):
    pending  = "pending"
    verified = "verified"
    rejected = "rejected"


class AccountStatus(str, enum.Enum):
    active    = "active"
    locked    = "locked"
    suspended = "suspended"


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id             = Column(BigInteger, primary_key=True, autoincrement=True)
    full_name      = Column(String(120), nullable=False)
    phone_number   = Column(String(20),  nullable=False, unique=True)
    email          = Column(String(120), nullable=True)
    password_hash  = Column(String(255), nullable=False)
    mpin_hash      = Column(String(255), nullable=False)
    kyc_status     = Column(Enum(KycStatus),     nullable=False, default=KycStatus.verified)
    account_status = Column(Enum(AccountStatus), nullable=False, default=AccountStatus.active)
    created_at     = Column(DateTime, nullable=False, server_default=func.now())
    updated_at     = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    profile          = relationship("UserProfile",               back_populates="user", uselist=False, cascade="all, delete-orphan")
    devices          = relationship("UserDevice",                back_populates="user", cascade="all, delete-orphan")
    login_attempts   = relationship("LoginAttempt",              back_populates="user", cascade="all, delete-orphan")
    mpin_attempts    = relationship("MpinAttempt",               back_populates="user", cascade="all, delete-orphan")
    recovery_sessions = relationship("RecoverySession",          back_populates="user", cascade="all, delete-orphan")
    otp_codes        = relationship("OtpCode",                   back_populates="user", cascade="all, delete-orphan")
    kyc_questions    = relationship("KycQuestion",               back_populates="user", cascade="all, delete-orphan")
    identity_uploads = relationship("IdentityVerificationUpload",back_populates="user", cascade="all, delete-orphan")
    risk_signal_logs = relationship("RiskSignalLog",             back_populates="user", cascade="all, delete-orphan")
    audit_logs       = relationship("AuditLog",                  back_populates="user")


# ---------------------------------------------------------------------------
# UserProfile
# ---------------------------------------------------------------------------
class UserProfile(Base):
    __tablename__ = "user_profiles"

    id                     = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id                = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    usual_device_id        = Column(String(120), nullable=True)
    usual_city             = Column(String(80),  nullable=True)
    usual_country          = Column(String(80),  nullable=True)
    usual_isp              = Column(String(120), nullable=True)
    usual_login_hour_start = Column(Integer,     nullable=True)
    usual_login_hour_end   = Column(Integer,     nullable=True)
    usual_sim_carrier      = Column(String(80),  nullable=True)
    risk_baseline_json     = Column(Text,        nullable=True)
    created_at             = Column(DateTime, nullable=False, server_default=func.now())
    updated_at             = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="profile")


# ---------------------------------------------------------------------------
# UserDevice
# ---------------------------------------------------------------------------
class UserDevice(Base):
    __tablename__ = "user_devices"

    id                  = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id             = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    device_id           = Column(String(120), nullable=True, index=True)
    device_name         = Column(String(120), nullable=True)
    device_type         = Column(String(80),  nullable=True)
    os_version          = Column(String(80),  nullable=True)
    app_version         = Column(String(80),  nullable=True)
    is_trusted          = Column(Boolean,     nullable=False, default=False)
    device_key_status   = Column(String(80),  nullable=True)
    biometric_available = Column(Boolean,     nullable=False, default=False)
    last_used_at        = Column(DateTime,    nullable=True)
    created_at          = Column(DateTime,    nullable=False, server_default=func.now())

    user = relationship("User", back_populates="devices")
