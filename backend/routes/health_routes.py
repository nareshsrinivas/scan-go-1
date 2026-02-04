"""
Health Check API Routes
"""
from fastapi import APIRouter
from services import N8nService, AIService
from core import logger, settings
from datetime import datetime

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
async def health_check():
    """
    API 6: Health Check
    
    Check system health and component status
    
    Returns:
    - Overall system status
    - Component statuses (n8n, AI service, database)
    - Timestamp
    """
    try:
        # Check n8n connectivity
        n8n_healthy = await N8nService.health_check()
        
        # Check AI service connectivity (if enabled)
        ai_healthy = False
        if settings.AI_SERVICE_ENABLED:
            ai_healthy = await AIService.health_check()
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": settings.APP_VERSION,
            "components": {
                "backend": "healthy",
                "n8n": "healthy" if n8n_healthy else "unhealthy",
                "ai_service": "healthy" if ai_healthy else "disabled/unhealthy"
            },
            "message": "System operational"
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e)
        }


@router.get("/detailed")
async def detailed_health_check():
    """
    Detailed health check with more information
    """
    try:
        from database import engine
        
        # Test database connection
        db_healthy = False
        try:
            async with engine.connect() as conn:
                await conn.execute(__import__('sqlalchemy').text("SELECT 1"))
                db_healthy = True
        except Exception as e:
            logger.error(f"Database health check failed: {str(e)}")
        
        # Check other services
        n8n_healthy = await N8nService.health_check()
        ai_healthy = False
        if settings.AI_SERVICE_ENABLED:
            ai_healthy = await AIService.health_check()
        
        return {
            "status": "healthy" if db_healthy else "degraded",
            "timestamp": datetime.utcnow().isoformat(),
            "app_name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "debug_mode": settings.DEBUG,
            "components": {
                "database": "healthy" if db_healthy else "unhealthy",
                "n8n": "healthy" if n8n_healthy else "unhealthy",
                "ai_service": {
                    "enabled": settings.AI_SERVICE_ENABLED,
                    "status": "healthy" if ai_healthy else ("unhealthy" if settings.AI_SERVICE_ENABLED else "disabled")
                }
            },
            "configuration": {
                "exit_token_expiry": f"{settings.EXIT_TOKEN_EXPIRE_SECONDS} seconds",
                "ai_enabled": settings.AI_SERVICE_ENABLED
            }
        }
        
    except Exception as e:
        logger.error(f"Detailed health check failed: {str(e)}")
        return {
            "status": "error",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e)
        }