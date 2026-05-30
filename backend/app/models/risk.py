from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class RiskSignalLog(Base):
    __tablename__ = "risk_signal_logs"

    id                  = Column(BigInteger, primary_key=True, autoincrement=True)
    recovery_session_id = Column(BigInteger, ForeignKey("recovery_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id             = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    signals_json        = Column(Text,       nullable=True)
    model_response_json = Column(Text,       nullable=True)
    risk_score          = Column(Integer,    nullable=True)
    decision            = Column(String(100), nullable=True)
    created_at          = Column(DateTime,   nullable=False, server_default=func.now())

    recovery_session = relationship("RecoverySession", back_populates="risk_signal_logs")
    user             = relationship("User",             back_populates="risk_signal_logs")
