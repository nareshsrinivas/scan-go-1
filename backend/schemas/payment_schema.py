"""
Pydantic schemas for Payment operations
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime


class PaymentCreateRequest(BaseModel):
    """Request schema for creating a payment"""
    item_uuid: str = Field(..., description="UUID of the item being purchased")
    customer_phone: Optional[str] = Field(None, max_length=20)
    customer_email: Optional[EmailStr] = None
    customer_name: Optional[str] = Field(None, max_length=255)


class PaymentResponse(BaseModel):
    """Response schema for payment creation"""
    payment_uuid: str
    item_uuid: str
    amount: float
    status: str
    upi_link: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class PaymentCallbackRequest(BaseModel):
    """Request schema for UPI payment callback"""
    payment_uuid: str = Field(..., description="UUID of the payment")
    status: str = Field(..., description="Payment status: SUCCESS, FAILED")
    upi_txn_id: Optional[str] = Field(None, description="UPI transaction ID")
    callback_signature: Optional[str] = Field(None, description="Signature for validation")


class PaymentStatusResponse(BaseModel):
    """Response schema for payment status"""
    payment_uuid: str
    status: str
    amount: float
    upi_txn_id: Optional[str] = None
    callback_received_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True