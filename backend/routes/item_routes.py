"""
Item API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import (
    ItemScanRequest,
    ItemResponse,
    ItemCreateRequest,
    ResponseModel,
    ErrorResponse
)

from services import ItemService
from core import logger

router = APIRouter(prefix="/api/items", tags=["Items"])


@router.post("/scan", response_model=ItemResponse)
async def scan_item(
    request: ItemScanRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    API 1: Scan Item
    
    Scan a product QR code and retrieve item details
    
    Flow:
    1. Frontend scans QR code
    2. Sends item_uuid to this endpoint
    3. Backend validates item
    4. Returns item details if available
    
    Variables:
    - item_uuid: Unique identifier from QR code
    
    Returns:
    - Item details (name, price, size, status)
    """
    try:
        logger.info(f"Scanning item: {request.item_uuid}")
        
        item = await ItemService.scan_item(
            item_uuid=request.item_uuid,
            db=db
        )
        
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found or not available"
            )
        
        return ItemResponse(
            item_uuid=item.item_uuid,
            name=item.name,
            price=item.price,
            size=item.size,
            status=item.status.value,
            description=item.description,
            category=item.category,
            image_url=item.image_url,
            store_uuid=item.store_uuid,
            barcode=item.barcode
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in scan_item endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while scanning item"
        )


@router.post("/create", response_model=ItemResponse)
async def create_item(
    request: ItemCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new item in the system
    
    This endpoint is for store administrators to add new products
    
    Variables:
    - name: Product name
    - price: Product price
    - size: Product size (optional)
    - store_uuid: Store identifier
    - description: Product description (optional)
    - category: Product category (optional)
    - image_url: Product image URL (optional)
    - barcode: Product barcode (optional)
    """
    try:
        logger.info(f"Creating new item: {request.name}")
        
        item = await ItemService.create_item(
            item_data=request,
            db=db
        )
        
        return ItemResponse(
            item_uuid=item.item_uuid,
            name=item.name,
            price=item.price,
            size=item.size,
            status=item.status.value,
            description=item.description,
            category=item.category,
            image_url=item.image_url,
            store_uuid=item.store_uuid,
            barcode=item.barcode
        )
        
    except Exception as e:
        logger.error(f"Error in create_item endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while creating item"
        )


@router.get("/{item_uuid}", response_model=ItemResponse)
async def get_item(
    item_uuid: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get item details by UUID
    
    Variables:
    - item_uuid: Item identifier
    """
    try:
        item = await ItemService.scan_item(
            item_uuid=item_uuid,
            db=db
        )
        
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )
        
        return ItemResponse(
            item_uuid=item.item_uuid,
            name=item.name,
            price=item.price,
            size=item.size,
            status=item.status.value,
            description=item.description,
            category=item.category,
            image_url=item.image_url,
            store_uuid=item.store_uuid,
            barcode=item.barcode
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_item endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )