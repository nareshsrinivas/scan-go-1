"""
Common schemas used across the application
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ResponseModel(BaseModel):
    """Standard response model"""
    success: bool
    message: str
    data: Optional[dict] = None


class ErrorResponse(BaseModel):
    """Standard error response"""
    success: bool = False
    error: str
    details: Optional[str] = None
    timestamp: datetime = datetime.utcnow()