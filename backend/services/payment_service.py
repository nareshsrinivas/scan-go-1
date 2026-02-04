"""
Payment Service - Business logic for payment operations
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import Payment, PaymentStatus, PaymentMethod, Item, ItemStatus, AuditLog
from schemas import PaymentCreateRequest, PaymentCallbackRequest
from core import generate_uuid, logger, settings
from typing import Optional
from datetime import datetime


class PaymentService:
    """Service class for payment operations"""
    
    @staticmethod
    async def create_payment(
        payment_data: PaymentCreateRequest,
        db: AsyncSession
    ) -> Optional[Payment]:
        """
        Create a new payment intent
        
        Args:
            payment_data: Payment creation data
            db: Database session
            
        Returns:
            Created Payment object with UPI link
        """
        try:
            # Verify item exists and is available
            result = await db.execute(
                select(Item).where(Item.item_uuid == payment_data.item_uuid)
            )
            item = result.scalar_one_or_none()
            
            if not item:
                logger.warning(f"Item not found for payment: {payment_data.item_uuid}")
                return None
            
            if item.status != ItemStatus.AVAILABLE:
                logger.warning(f"Item not available for purchase: {payment_data.item_uuid}")
                return None
            
            # Generate payment UUID
            payment_uuid = generate_uuid()
            
            # Generate UPI link (mock for now)
            upi_link = PaymentService._generate_upi_link(
                payment_uuid=payment_uuid,
                amount=item.price,
                merchant_id=settings.UPI_MERCHANT_ID
            )
            
            # Create payment record
            new_payment = Payment(
                payment_uuid=payment_uuid,
                item_uuid=payment_data.item_uuid,
                amount=item.price,
                status=PaymentStatus.PENDING,
                payment_method=PaymentMethod.UPI,
                upi_link=upi_link,
                customer_phone=payment_data.customer_phone,
                customer_email=payment_data.customer_email,
                customer_name=payment_data.customer_name
            )
            
            db.add(new_payment)
            
            # Reserve the item
            item.status = ItemStatus.RESERVED
            
            # Log audit event
            audit_log = AuditLog(
                log_uuid=generate_uuid(),
                event_type="PAYMENT_CREATED",
                reference_uuid=payment_uuid,
                payload={
                    "item_uuid": payment_data.item_uuid,
                    "amount": item.price
                },
                status="SUCCESS"
            )
            db.add(audit_log)
            
            await db.commit()
            await db.refresh(new_payment)
            
            logger.info(f"Payment created successfully: {payment_uuid}")
            return new_payment
            
        except Exception as e:
            logger.error(f"Error creating payment: {str(e)}")
            await db.rollback()
            raise
    
    @staticmethod
    def _generate_upi_link(payment_uuid: str, amount: float, merchant_id: str) -> str:
        """
        Generate UPI deep link for payment
        
        Args:
            payment_uuid: UUID of the payment
            amount: Payment amount
            merchant_id: Merchant UPI ID
            
        Returns:
            UPI deep link string
        """
        # Mock UPI link format
        # In production, this would integrate with actual UPI gateway
        upi_link = (
            f"upi://pay?"
            f"pa={merchant_id}@upi&"
            f"pn=ScanPayStore&"
            f"tr={payment_uuid}&"
            f"am={amount}&"
            f"cu=INR&"
            f"tn=Payment for Order {payment_uuid[:8]}"
        )
        return upi_link
    
    @staticmethod
    async def process_callback(
        callback_data: PaymentCallbackRequest,
        db: AsyncSession
    ) -> Optional[Payment]:
        """
        Process payment callback from UPI gateway
        
        Args:
            callback_data: Callback data from UPI
            db: Database session
            
        Returns:
            Updated Payment object
        """
        try:
            # Get payment record
            result = await db.execute(
                select(Payment).where(Payment.payment_uuid == callback_data.payment_uuid)
            )
            payment = result.scalar_one_or_none()
            
            if not payment:
                logger.warning(f"Payment not found for callback: {callback_data.payment_uuid}")
                return None
            
            # Update payment status
            old_status = payment.status
            payment.status = PaymentStatus[callback_data.status]
            payment.upi_txn_id = callback_data.upi_txn_id
            payment.callback_received_at = datetime.utcnow()
            
            # Update item status based on payment result
            result = await db.execute(
                select(Item).where(Item.item_uuid == payment.item_uuid)
            )
            item = result.scalar_one_or_none()
            
            if item:
                if callback_data.status == "SUCCESS":
                    item.status = ItemStatus.SOLD
                else:
                    # Release item back to available if payment failed
                    item.status = ItemStatus.AVAILABLE
            
            # Log audit event
            audit_log = AuditLog(
                log_uuid=generate_uuid(),
                event_type="PAYMENT_CALLBACK",
                reference_uuid=callback_data.payment_uuid,
                payload={
                    "old_status": old_status.value,
                    "new_status": callback_data.status,
                    "upi_txn_id": callback_data.upi_txn_id
                },
                status="SUCCESS"
            )
            db.add(audit_log)
            
            await db.commit()
            await db.refresh(payment)
            
            logger.info(f"Payment callback processed: {callback_data.payment_uuid} - {callback_data.status}")
            return payment
            
        except Exception as e:
            logger.error(f"Error processing payment callback: {str(e)}")
            await db.rollback()
            raise
    
    @staticmethod
    async def get_payment_status(
        payment_uuid: str,
        db: AsyncSession
    ) -> Optional[Payment]:
        """
        Get payment status
        
        Args:
            payment_uuid: UUID of the payment
            db: Database session
            
        Returns:
            Payment object
        """
        try:
            result = await db.execute(
                select(Payment).where(Payment.payment_uuid == payment_uuid)
            )
            payment = result.scalar_one_or_none()
            return payment
            
        except Exception as e:
            logger.error(f"Error getting payment status: {str(e)}")
            raise