"""
Item Service - Business logic for item operations
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import Item, ItemStatus, AuditLog
from schemas import ItemScanRequest, ItemResponse, ItemCreateRequest
from core import generate_uuid, logger
from typing import Optional


class ItemService:
    """Service class for item operations"""
    
    @staticmethod
    async def scan_item(
        item_uuid: str,
        db: AsyncSession
    ) -> Optional[Item]:
        """
        Scan and validate an item by UUID
        
        Args:
            item_uuid: UUID of the item to scan
            db: Database session
            
        Returns:
            Item object if found and available, None otherwise
        """
        try:
            # Query item from database
            result = await db.execute(
                select(Item).where(Item.item_uuid == item_uuid)
            )
            item = result.scalar_one_or_none()
            
            if not item:
                logger.warning(f"Item not found: {item_uuid}")
                return None
            
            if item.status != ItemStatus.AVAILABLE:
                logger.warning(f"Item not available: {item_uuid} - Status: {item.status}")
                return None
            
            # Log audit event
            audit_log = AuditLog(
                log_uuid=generate_uuid(),
                event_type="ITEM_SCANNED",
                reference_uuid=item_uuid,
                payload={
                    "item_name": item.name,
                    "item_price": item.price
                },
                status="SUCCESS"
            )
            db.add(audit_log)
            await db.commit()
            
            logger.info(f"Item scanned successfully: {item_uuid}")
            return item
            
        except Exception as e:
            logger.error(f"Error scanning item {item_uuid}: {str(e)}")
            raise
    
    @staticmethod
    async def create_item(
        item_data: ItemCreateRequest,
        db: AsyncSession
    ) -> Item:
        """
        Create a new item in the database
        
        Args:
            item_data: Item creation data
            db: Database session
            
        Returns:
            Created Item object
        """
        try:
            item_uuid = generate_uuid()
            
            new_item = Item(
                item_uuid=item_uuid,
                name=item_data.name,
                price=item_data.price,
                size=item_data.size,
                store_uuid=item_data.store_uuid,
                description=item_data.description,
                category=item_data.category,
                image_url=item_data.image_url,
                barcode=item_data.barcode,
                status=ItemStatus.AVAILABLE
            )
            
            db.add(new_item)
            await db.commit()
            await db.refresh(new_item)
            
            logger.info(f"Item created successfully: {item_uuid}")
            return new_item
            
        except Exception as e:
            logger.error(f"Error creating item: {str(e)}")
            await db.rollback()
            raise
    
    @staticmethod
    async def update_item_status(
        item_uuid: str,
        new_status: ItemStatus,
        db: AsyncSession
    ) -> bool:
        """
        Update item status
        
        Args:
            item_uuid: UUID of the item
            new_status: New status to set
            db: Database session
            
        Returns:
            True if updated successfully
        """
        try:
            result = await db.execute(
                select(Item).where(Item.item_uuid == item_uuid)
            )
            item = result.scalar_one_or_none()
            
            if not item:
                return False
            
            item.status = new_status
            await db.commit()
            
            logger.info(f"Item status updated: {item_uuid} -> {new_status}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating item status: {str(e)}")
            await db.rollback()
            raise