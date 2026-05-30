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
class RecoveryStatus(str, enum.Enum):
    started          = "started"
    risk_evaluated   = "risk_evaluated"
    layer_1_passed   = "layer_1_passed"
    layer_2_passed   = "layer_2_passed"
    layer_3_passed   = "layer_3_passed"
    otp_verified     = "otp_verified"
    completed        = "completed"
    blocked          = "blocked"
    expired          = "expired"


class LayerVerificationStatus(str, enum.Enum):
    pending = "pending"
    passed  = "passed"
    failed  = "failed"


class IdentityVerificationType(str, enum.Enum):
    nagarikta_verification       = "nagarikta_verification"
    selfie_liveness_verification = "selfie_liveness_verification"


class IdentityVerificationStatus(str, enum.Enum):
    pending = "pending"
    passed  = "passed"
    failed  = "failed"


# ---------------------------------------------------------------------------
# RecoverySession
# ---------------------------------------------------------------------------
class RecoverySession(Base):
    __tablename__ = "recovery_sessions"

    id                     = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id                = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    session_token          = Column(String(255), nullable=False, unique=True, index=True)
    phone_number           = Column(String(20),  nullable=True,  index=True)
    status                 = Column(Enum(RecoveryStatus), nullable=False, default=RecoveryStatus.started)
    risk_score             = Column(Integer,     nullable=True)
    risk_level             = Column(String(50),  nullable=True)
    recovery_decision      = Column(String(100), nullable=True)
    selected_layer_3_route = Column(String(100), nullable=False, default="none")
    current_step           = Column(String(100), nullable=False, default="risk_evaluation")
    created_at             = Column(DateTime,    nullable=False, server_default=func.now())
    updated_at             = Column(DateTime,    nullable=False, server_default=func.now(), onupdate=func.now())
    expires_at             = Column(DateTime,    nullable=True)

    user                = relationship("User",                      back_populates="recovery_sessions")
    risk_signal_logs    = relationship("RiskSignalLog",             back_populates="recovery_session", cascade="all, delete-orphan")
    layer_verifications = relationship("RecoveryLayerVerification", back_populates="recovery_session", cascade="all, delete-orphan")
    otp_codes           = relationship("OtpCode",                   back_populates="recovery_session")
    identity_uploads    = relationship("IdentityVerificationUpload",back_populates="recovery_session", cascade="all, delete-orphan")


# ---------------------------------------------------------------------------
# RecoveryLayerVerification
# ---------------------------------------------------------------------------
class RecoveryLayerVerification(Base):
    __tablename__ = "recovery_layer_verifications"

    id                  = Column(BigInteger, primary_key=True, autoincrement=True)
    recovery_session_id = Column(BigInteger, ForeignKey("recovery_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    layer_name          = Column(String(100), nullable=True)
    verification_type   = Column(String(100), nullable=True)
    status              = Column(Enum(LayerVerificationStatus), nullable=False, default=LayerVerificationStatus.pending)
    attempt_count       = Column(Integer,     nullable=False, default=0)
    metadata_json       = Column(Text,        nullable=True)
    verified_at         = Column(DateTime,    nullable=True)
    created_at          = Column(DateTime,    nullable=False, server_default=func.now())

    recovery_session = relationship("RecoverySession", back_populates="layer_verifications")


# ---------------------------------------------------------------------------
# IdentityVerificationUpload
# ---------------------------------------------------------------------------
class IdentityVerificationUpload(Base):
    __tablename__ = "identity_verification_uploads"

    id                  = Column(BigInteger, primary_key=True, autoincrement=True)
    recovery_session_id = Column(BigInteger, ForeignKey("recovery_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id             = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    verification_type   = Column(Enum(IdentityVerificationType),   nullable=False)
    file_path           = Column(String(255), nullable=True)
    status              = Column(Enum(IdentityVerificationStatus), nullable=False, default=IdentityVerificationStatus.pending)
    metadata_json       = Column(Text,        nullable=True)
    created_at          = Column(DateTime,    nullable=False, server_default=func.now())

    recovery_session = relationship("RecoverySession", back_populates="identity_uploads")
    user             = relationship("User",             back_populates="identity_uploads")
