"""
Pydantic schemas for Item operations
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ItemScanRequest(BaseModel):
    """Request schema for scanning an item"""
    item_uuid: str = Field(..., description="Unique identifier of the item to scan")


class ItemResponse(BaseModel):
    """Response schema for item details"""
    item_uuid: str
    name: str
    price: float
    size: Optional[str] = None
    status: str
    description: Optional[str] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    store_uuid: str
    barcode: Optional[str] = None
    
    class Config:
        from_attributes = True


class ItemCreateRequest(BaseModel):
    """Request schema for creating a new item"""
    name: str = Field(..., min_length=1, max_length=255)
    price: float = Field(..., gt=0)
    size: Optional[str] = Field(None, max_length=50)
    store_uuid: str = Field(..., min_length=1)
    description: Optional[str] = Field(None, max_length=500)
    category: Optional[str] = Field(None, max_length=100)
    image_url: Optional[str] = Field(None, max_length=500)
    barcode: Optional[str] = Field(None, max_length=100)