"""
Audit Log model for tracking all system events
"""
from sqlalchemy import Column, String, DateTime, JSON
from sqlalchemy.sql import func
from database import Base


class AuditLog(Base):
    """
    Audit Log model for system event tracking
    """
    __tablename__ = "audit_logs"
    
    log_uuid = Column(String(64), primary_key=True, index=True)
    event_type = Column(String(100), nullable=False, index=True)
    reference_uuid = Column(String(64), nullable=True, index=True)
    user_identifier = Column(String(255), nullable=True)
    ip_address = Column(String(50), nullable=True)
    payload = Column(JSON, nullable=True)
    status = Column(String(50), nullable=True)
    error_message = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<AuditLog {self.event_type} - {self.log_uuid}>"