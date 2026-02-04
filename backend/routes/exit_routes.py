"""
Exit API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import (
    ExitTokenGenerateRequest,
    ExitTokenResponse,
    ExitVerifyRequest,
    ExitVerifyResponse
)
from services import ExitService
from core import logger

router = APIRouter(prefix="/api/exit", tags=["Exit"])


@router.post("/internal/generate-token", response_model=ExitTokenResponse)
async def generate_exit_token(
    request: ExitTokenGenerateRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    API 4: Generate Exit Token (Internal - Called by n8n)
    
    This endpoint is called by n8n after successful payment
    
    Flow:
    1. n8n receives payment success notification
    2. n8n generates secure token with expiry
    3. n8n calls this endpoint to save token
    4. Backend saves token in database
    5. Returns confirmation to n8n
    
    Variables:
    - exit_token_uuid: Unique identifier for exit token
    - payment_uuid: Associated payment UUID
    - item_uuid: Associated item UUID
    - raw_token: Unencrypted token for QR generation
    - token_hash: Hashed token for database storage
    - expires_at: Expiration timestamp (typically 30-60 seconds)
    
    Note: This endpoint should be protected in production (API key/JWT)
    """
    try:
        logger.info(f"Saving exit token from n8n: {request.exit_token_uuid}")
        
        exit_token = await ExitService.save_exit_token(
            token_data=request,
            db=db
        )
        
        if not exit_token:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save exit token"
            )
        
        # Prepare QR data (frontend will convert this to QR code)
        qr_data = exit_token.raw_token
        
        return ExitTokenResponse(
            exit_token_uuid=exit_token.exit_token_uuid,
            raw_token=exit_token.raw_token,
            expires_at=exit_token.expires_at,
            qr_data=qr_data
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_exit_token endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while generating exit token"
        )


@router.post("/verify", response_model=ExitVerifyResponse)
async def verify_exit(
    request: ExitVerifyRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    API 5: Verify Exit
    
    Verify customer exit at the gate
    
    Flow:
    1. Exit gate scanner scans customer's exit QR code
    2. Scanner sends raw token to this endpoint
    3. Backend validates:
       - Token exists
       - Not expired
       - Not already used
       - Payment matches
    4. Triggers n8n for fraud checks
    5. Optionally triggers AI verification
    6. Marks token as used if all checks pass
    7. Returns ALLOW or BLOCK decision
    
    Variables:
    - exit_token: Raw token from QR code
    - gate_id: Optional gate identifier
    
    Returns:
    - success: Boolean
    - message: Human-readable message
    - allow_exit: True/False decision
    - item_details: Details of purchased item
    - payment_details: Payment information
    - ai_verified: Whether AI verification was performed
    - ai_confidence: AI confidence score
    
    Possible Responses:
    - ALLOW: Customer can exit
    - BLOCK: Invalid/expired/used token
    - FRAUD_ALERT: Token reuse detected
    """
    try:
        logger.info(f"Verifying exit at gate: {request.gate_id}")
        
        allow_exit, message, details = await ExitService.verify_exit(
            verify_data=request,
            db=db
        )
        
        return ExitVerifyResponse(
            success=allow_exit,
            message=message,
            allow_exit=allow_exit,
            item_details=details.get("item") if details else None,
            payment_details=details.get("payment") if details else None,
            ai_verified=details.get("ai_verified", False) if details else False,
            ai_confidence=details.get("ai_confidence") if details else None
        )
        
    except Exception as e:
        logger.error(f"Error in verify_exit endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during exit verification"
        )


@router.get("/token/{exit_token_uuid}")
async def get_exit_token_status(
    exit_token_uuid: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get exit token status
    
    Check if an exit token is valid, used, or expired
    
    Variables:
    - exit_token_uuid: Exit token identifier
    """
    try:
        from sqlalchemy import select
        from models import ExitToken
        
        result = await db.execute(
            select(ExitToken).where(ExitToken.exit_token_uuid == exit_token_uuid)
        )
        exit_token = result.scalar_one_or_none()
        
        if not exit_token:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Exit token not found"
            )
        
        return {
            "exit_token_uuid": exit_token.exit_token_uuid,
            "used": exit_token.used,
            "expired": exit_token.is_expired(),
            "valid": exit_token.is_valid(),
            "expires_at": exit_token.expires_at,
            "used_at": exit_token.used_at
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting exit token status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/by-payment/{payment_uuid}")
async def get_exit_token_by_payment(
    payment_uuid: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get exit token by payment UUID
    
    This endpoint is used by the frontend after payment success
    to retrieve the exit token generated by n8n.
    
    Variables:
    - payment_uuid: Payment identifier
    
    Returns:
    - Exit token details including raw_token for QR generation
    """
    try:
        from sqlalchemy import select
        from models import ExitToken
        
        result = await db.execute(
            select(ExitToken).where(ExitToken.payment_uuid == payment_uuid)
        )
        exit_token = result.scalar_one_or_none()
        
        if not exit_token:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Exit token not found for this payment"
            )
        
        return {
            "exit_token_uuid": exit_token.exit_token_uuid,
            "raw_token": exit_token.raw_token,
            "expires_at": exit_token.expires_at,
            "qr_data": exit_token.raw_token,
            "used": exit_token.used,
            "expired": exit_token.is_expired(),
            "valid": exit_token.is_valid()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting exit token by payment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )