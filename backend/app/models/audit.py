from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id            = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id       = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action        = Column(String(255), nullable=False)
    entity_type   = Column(String(100), nullable=True)
    entity_id     = Column(BigInteger,  nullable=True)
    metadata_json = Column(Text,        nullable=True)
    ip_address    = Column(String(80),  nullable=True)
    device_id     = Column(String(120), nullable=True)
    created_at    = Column(DateTime,    nullable=False, server_default=func.now())

    user = relationship("User", back_populates="audit_logs")
