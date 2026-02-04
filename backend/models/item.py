"""
Item model representing products in the store
"""
from sqlalchemy import Column, String, Float, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
from database import Base
import enum


class ItemStatus(str, enum.Enum):
    """Item status enumeration"""
    AVAILABLE = "AVAILABLE"
    SOLD = "SOLD"
    RESERVED = "RESERVED"


class Item(Base):
    """
    Item model for store products
    """
    __tablename__ = "items"
    
    item_uuid = Column(String(64), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)
    size = Column(String(50), nullable=True)
    store_uuid = Column(String(64), nullable=False, index=True)
    status = Column(SQLEnum(ItemStatus), default=ItemStatus.AVAILABLE, nullable=False)
    barcode = Column(String(100), unique=True, index=True, nullable=True)
    description = Column(String(500), nullable=True)
    category = Column(String(100), nullable=True)
    image_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Item {self.name} - {self.item_uuid}>"