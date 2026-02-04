"""
Payment model for transaction records
"""
from sqlalchemy import Column, String, Float, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum


class PaymentStatus(str, enum.Enum):
    """Payment status enumeration"""
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    REFUNDED = "REFUNDED"


class PaymentMethod(str, enum.Enum):
    """Payment method enumeration"""
    UPI = "UPI"
    CARD = "CARD"
    WALLET = "WALLET"
    CASH = "CASH"


class Payment(Base):
    """
    Payment model for tracking transactions
    """
    __tablename__ = "payments"
    
    payment_uuid = Column(String(64), primary_key=True, index=True)
    item_uuid = Column(String(64), ForeignKey("items.item_uuid"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    payment_method = Column(SQLEnum(PaymentMethod), default=PaymentMethod.UPI, nullable=False)
    upi_txn_id = Column(String(100), unique=True, nullable=True, index=True)
    customer_phone = Column(String(20), nullable=True)
    customer_email = Column(String(255), nullable=True)
    customer_name = Column(String(255), nullable=True)
    upi_link = Column(String(500), nullable=True)
    callback_received_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Payment {self.payment_uuid} - {self.status}>"