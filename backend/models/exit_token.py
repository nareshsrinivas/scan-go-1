"""
Exit Token model for secure exit verification
"""
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey
from sqlalchemy.sql import func
from database import Base


class ExitToken(Base):
    """
    Exit Token model for secure store exit
    """
    __tablename__ = "exit_tokens"
    
    exit_token_uuid = Column(String(64), primary_key=True, index=True)
    payment_uuid = Column(String(64), ForeignKey("payments.payment_uuid"), nullable=False, index=True)
    item_uuid = Column(String(64), ForeignKey("items.item_uuid"), nullable=False, index=True)
    token_hash = Column(String(256), unique=True, nullable=False, index=True)
    raw_token = Column(String(128), nullable=False)  # Store for QR generation
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    verified_by_ai = Column(Boolean, default=False, nullable=False)
    ai_confidence_score = Column(String(10), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<ExitToken {self.exit_token_uuid} - Used: {self.used}>"
    
    def is_expired(self):
        """Check if token is expired"""
        from datetime import datetime
        return datetime.utcnow() > self.expires_at.replace(tzinfo=None)
    
    def is_valid(self):
        """Check if token is valid (not used and not expired)"""
        return not self.used and not self.is_expired()