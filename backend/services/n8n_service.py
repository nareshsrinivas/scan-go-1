"""
n8n Service - Integration with n8n automation workflows
"""
import httpx
from core import logger, settings
from typing import Dict, Optional


class N8nService:
    """Service class for n8n webhook integration"""
    
    @staticmethod
    async def trigger_payment_success(
        payment_uuid: str,
        item_uuid: str,
        amount: float
    ) -> Optional[Dict]:
        """
        Trigger n8n workflow for successful payment
        
        This triggers the n8n automation to:
        1. Generate secure exit token
        2. Set expiry time
        3. Encrypt token
        4. Return token data to backend
        
        Args:
            payment_uuid: UUID of successful payment
            item_uuid: UUID of the purchased item
            amount: Payment amount
            
        Returns:
            Response from n8n with exit token data
        """
        try:
            payload = {
                "event": "payment_success",
                "payment_uuid": payment_uuid,
                "item_uuid": item_uuid,
                "amount": amount,
                "timestamp": str(__import__('datetime').datetime.utcnow())
            }
            
            logger.info(f"Triggering n8n payment success webhook: {payment_uuid}")
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    settings.N8N_PAYMENT_SUCCESS_WEBHOOK,
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"n8n webhook triggered successfully: {payment_uuid}")
                    return result
                else:
                    logger.error(f"n8n webhook failed: {response.status_code} - {response.text}")
                    return None
                    
        except httpx.TimeoutException:
            logger.error(f"n8n webhook timeout for payment: {payment_uuid}")
            return None
        except Exception as e:
            logger.error(f"Error triggering n8n webhook: {str(e)}")
            return None
    
    @staticmethod
    async def trigger_exit_verification(
        exit_token_uuid: str,
        payment_uuid: str,
        item_uuid: str,
        gate_id: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Trigger n8n workflow for exit verification
        
        This triggers n8n to:
        1. Validate token
        2. Check fraud rules
        3. Optionally trigger AI verification
        4. Return verification decision
        
        Args:
            exit_token_uuid: UUID of the exit token
            payment_uuid: UUID of the payment
            item_uuid: UUID of the item
            gate_id: Optional gate identifier
            
        Returns:
            Verification decision from n8n
        """
        try:
            payload = {
                "event": "exit_verification",
                "exit_token_uuid": exit_token_uuid,
                "payment_uuid": payment_uuid,
                "item_uuid": item_uuid,
                "gate_id": gate_id,
                "timestamp": str(__import__('datetime').datetime.utcnow())
            }
            
            logger.info(f"Triggering n8n exit verification webhook: {exit_token_uuid}")
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    settings.N8N_EXIT_VERIFICATION_WEBHOOK,
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"n8n exit verification completed: {exit_token_uuid}")
                    return result
                else:
                    logger.error(f"n8n exit verification failed: {response.status_code}")
                    return None
                    
        except httpx.TimeoutException:
            logger.error(f"n8n exit verification timeout: {exit_token_uuid}")
            return None
        except Exception as e:
            logger.error(f"Error triggering n8n exit verification: {str(e)}")
            return None
    
    @staticmethod
    async def health_check() -> bool:
        """
        Check if n8n service is reachable
        
        Returns:
            True if n8n is healthy, False otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{settings.N8N_WEBHOOK_URL}/health")
                return response.status_code == 200
        except Exception:
            return False