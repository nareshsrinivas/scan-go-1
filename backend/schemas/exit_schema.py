"""
Pydantic schemas for Exit Token operations
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ExitTokenGenerateRequest(BaseModel):
    """Request schema for n8n to generate exit token"""
    exit_token_uuid: str
    payment_uuid: str
    item_uuid: str
    raw_token: str
    token_hash: str
    expires_at: datetime


class ExitTokenResponse(BaseModel):
    """Response schema for exit token"""
    exit_token_uuid: str
    raw_token: str
    expires_at: datetime
    qr_data: str
    
    class Config:
        from_attributes = True


class ExitVerifyRequest(BaseModel):
    """Request schema for verifying exit"""
    exit_token: str = Field(..., description="Raw exit token from QR code")
    gate_id: Optional[str] = Field(None, description="ID of the exit gate")


class ExitVerifyResponse(BaseModel):
    """Response schema for exit verification"""
    success: bool
    message: str
    allow_exit: bool
    item_details: Optional[dict] = None
    payment_details: Optional[dict] = None
    verification_timestamp: datetime = datetime.utcnow()
    ai_verified: bool = False
    ai_confidence: Optional[str] = None