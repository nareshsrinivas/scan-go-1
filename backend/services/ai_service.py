"""
AI Service - Integration with AI vision service for visual verification
"""
import httpx
from core import logger, settings
from typing import Optional, Dict


class AIService:
    """Service class for AI-based visual verification"""
    
    @staticmethod
    async def verify_item_at_exit(
        item_uuid: str,
        item_name: str,
        exit_camera_data: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Verify item using AI visual recognition
        
        This sends:
        1. Item UUID for reference image lookup
        2. Exit camera image
        
        AI Service returns:
        1. Match confidence score
        2. Visual similarity analysis
        3. Allow/Block recommendation
        
        Args:
            item_uuid: UUID of the item
            item_name: Name of the item
            exit_camera_data: Base64 encoded image from exit camera
            
        Returns:
            AI verification result with confidence score
        """
        if not settings.AI_SERVICE_ENABLED:
            logger.info("AI service is disabled")
            return {
                "match": True,
                "confidence": "N/A",
                "message": "AI verification disabled"
            }
        
        try:
            payload = {
                "item_uuid": item_uuid,
                "item_name": item_name,
                "exit_camera_data": exit_camera_data or ""
            }
            
            logger.info(f"Triggering AI verification for item: {item_uuid}")
            
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(
                    f"{settings.AI_SERVICE_URL}/verify",
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"AI verification completed: {item_uuid} - Match: {result.get('match')}")
                    return result
                else:
                    logger.error(f"AI service returned error: {response.status_code}")
                    # Fail-safe: allow exit if AI service fails
                    return {
                        "match": True,
                        "confidence": "Error",
                        "message": "AI service unavailable"
                    }
                    
        except httpx.TimeoutException:
            logger.error(f"AI service timeout for item: {item_uuid}")
            # Fail-safe: allow exit on timeout
            return {
                "match": True,
                "confidence": "Timeout",
                "message": "AI service timeout"
            }
        except Exception as e:
            logger.error(f"Error calling AI service: {str(e)}")
            # Fail-safe: allow exit on error
            return {
                "match": True,
                "confidence": "Error",
                "message": str(e)
            }
    
    @staticmethod
    async def health_check() -> bool:
        """
        Check if AI service is healthy
        
        Returns:
            True if AI service is reachable
        """
        if not settings.AI_SERVICE_ENABLED:
            return False
        
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                response = await client.get(f"{settings.AI_SERVICE_URL}/health")
                return response.status_code == 200
        except Exception:
            return False