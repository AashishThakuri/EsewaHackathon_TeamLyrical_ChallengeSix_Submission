import enum

from sqlalchemy import (
    BigInteger, Boolean, Column, DateTime, Enum,
    ForeignKey, Integer, String,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------
class LoginStatus(str, enum.Enum):
    success = "success"
    failed  = "failed"


class AttemptStatus(str, enum.Enum):
    success = "success"
    failed  = "failed"


# ---------------------------------------------------------------------------
# LoginAttempt
# ---------------------------------------------------------------------------
class LoginAttempt(Base):
    __tablename__ = "login_attempts"

    id               = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id          = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    phone_number     = Column(String(20),  nullable=True, index=True)
    device_id        = Column(String(120), nullable=True)
    ip_address       = Column(String(80),  nullable=True)
    location_city    = Column(String(80),  nullable=True)
    location_country = Column(String(80),  nullable=True)
    login_status     = Column(Enum(LoginStatus), nullable=False)
    failed_reason    = Column(String(255), nullable=True)
    created_at       = Column(DateTime,    nullable=False, server_default=func.now())

    user = relationship("User", back_populates="login_attempts")


# ---------------------------------------------------------------------------
# MpinAttempt
# ---------------------------------------------------------------------------
class MpinAttempt(Base):
    __tablename__ = "mpin_attempts"

    id             = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id        = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    attempt_status = Column(Enum(AttemptStatus), nullable=False)
    device_id      = Column(String(120), nullable=True)   # matches DB column
    failed_count   = Column(Integer,     nullable=False, default=0)
    created_at     = Column(DateTime,    nullable=False, server_default=func.now())

    user = relationship("User", back_populates="mpin_attempts")


# ---------------------------------------------------------------------------
# OtpCode
# ---------------------------------------------------------------------------
class OtpCode(Base):
    __tablename__ = "otp_codes"

    id                  = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id             = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    recovery_session_id = Column(BigInteger, ForeignKey("recovery_sessions.id", ondelete="CASCADE"), nullable=True, index=True)
    phone_number        = Column(String(20),  nullable=True, index=True)
    otp_hash            = Column(String(255), nullable=True)
    purpose             = Column(String(80),  nullable=True)
    is_used             = Column(Boolean,     nullable=False, default=False)
    expires_at          = Column(DateTime,    nullable=False)
    created_at          = Column(DateTime,    nullable=False, server_default=func.now())

    user             = relationship("User",             back_populates="otp_codes")
    recovery_session = relationship("RecoverySession",  back_populates="otp_codes")


# ---------------------------------------------------------------------------
# KycQuestion
# ---------------------------------------------------------------------------
class KycQuestion(Base):
    __tablename__ = "kyc_questions"

    id          = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id     = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    question    = Column(String(500), nullable=False)
    answer_hash = Column(String(255), nullable=False)
    is_active   = Column(Boolean,     nullable=False, default=True)
    created_at  = Column(DateTime,    nullable=False, server_default=func.now())

    user = relationship("User", back_populates="kyc_questions")
