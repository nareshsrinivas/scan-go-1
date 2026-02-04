"""
Payment API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import (
    PaymentCreateRequest,
    PaymentResponse,
    PaymentCallbackRequest,
    PaymentStatusResponse
)
from services import PaymentService, N8nService
from core import logger, generate_uuid, generate_exit_token, encrypt_token, settings
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/payments", tags=["Payments"])


async def trigger_n8n_on_success(payment_uuid: str, item_uuid: str, amount: float):
    """Background task to trigger n8n after successful payment"""
    try:
        logger.info(f"Triggering n8n for payment: {payment_uuid}")
        result = await N8nService.trigger_payment_success(
            payment_uuid=payment_uuid,
            item_uuid=item_uuid,
            amount=amount
        )
        if result:
            logger.info(f"n8n triggered successfully for payment: {payment_uuid}")
        else:
            logger.warning(f"n8n trigger failed for payment: {payment_uuid}")
    except Exception as e:
        logger.error(f"Error triggering n8n: {str(e)}")


@router.post("/create", response_model=PaymentResponse)
async def create_payment(
    request: PaymentCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    API 2: Create Payment
    
    Create a payment intent and generate UPI link
    
    Flow:
    1. Frontend sends item_uuid after customer confirms purchase
    2. Backend validates item availability
    3. Creates payment record with PENDING status
    4. Generates UPI deep link
    5. Reserves item
    6. Returns payment details and UPI link to frontend
    
    Variables:
    - item_uuid: UUID of item being purchased
    - customer_phone: Customer phone number (optional)
    - customer_email: Customer email (optional)
    - customer_name: Customer name (optional)
    
    Returns:
    - payment_uuid: Unique payment identifier
    - amount: Payment amount
    - upi_link: UPI deep link for payment app
    - status: PENDING
    """
    try:
        logger.info(f"Creating payment for item: {request.item_uuid}")
        
        payment = await PaymentService.create_payment(
            payment_data=request,
            db=db
        )
        
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to create payment. Item may not be available."
            )
        
        return PaymentResponse(
            payment_uuid=payment.payment_uuid,
            item_uuid=payment.item_uuid,
            amount=payment.amount,
            status=payment.status.value,
            upi_link=payment.upi_link,
            created_at=payment.created_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in create_payment endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while creating payment"
        )


@router.post("/callback")
async def payment_callback(
    request: PaymentCallbackRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    API 3: Payment Callback
    
    Receive payment status from UPI gateway
    
    Flow:
    1. UPI gateway calls this endpoint after payment
    2. Backend validates payment_uuid
    3. Updates payment status (SUCCESS/FAILED)
    4. Updates item status (SOLD if success)
    5. Triggers n8n webhook for successful payments
    6. n8n generates exit token and returns it
    
    Variables:
    - payment_uuid: UUID of the payment
    - status: SUCCESS or FAILED
    - upi_txn_id: UPI transaction ID
    - callback_signature: Security signature (optional)
    
    Side Effects:
    - Triggers n8n automation workflow
    - Generates exit token (via n8n)
    """
    try:
        logger.info(f"Processing payment callback: {request.payment_uuid} - {request.status}")
        
        payment = await PaymentService.process_callback(
            callback_data=request,
            db=db
        )
        
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment not found"
            )
        
        # If payment successful, trigger n8n in background
        if request.status == "SUCCESS":
            background_tasks.add_task(
                trigger_n8n_on_success,
                payment.payment_uuid,
                payment.item_uuid,
                payment.amount
            )
        
        return {
            "success": True,
            "message": "Payment callback processed",
            "payment_uuid": payment.payment_uuid,
            "status": payment.status.value
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in payment_callback endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while processing callback"
        )


@router.get("/{payment_uuid}/status", response_model=PaymentStatusResponse)
async def get_payment_status(
    payment_uuid: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get payment status
    
    Variables:
    - payment_uuid: Payment identifier
    
    Returns:
    - Payment status and details
    """
    try:
        payment = await PaymentService.get_payment_status(
            payment_uuid=payment_uuid,
            db=db
        )
        
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment not found"
            )
        
        return PaymentStatusResponse(
            payment_uuid=payment.payment_uuid,
            status=payment.status.value,
            amount=payment.amount,
            upi_txn_id=payment.upi_txn_id,
            callback_received_at=payment.callback_received_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_payment_status endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )