"""
Health check endpoint
"""
from fastapi import APIRouter
from app.infrastructure.cache import get_redis_client
from app.infrastructure.database import get_db_cursor
from app.services.llm_service import LLMService
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health")
async def health_check():
    """Check health of all services"""
    health_status = {
        "status": "healthy",
        "services": {}
    }

    # Check database
    try:
        with get_db_cursor() as cursor:
            cursor.execute("SELECT 1")
            health_status["services"]["database"] = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        health_status["services"]["database"] = "unhealthy"
        health_status["status"] = "degraded"

    # Check Redis
    try:
        redis_client = get_redis_client()
        redis_client.ping()
        health_status["services"]["cache"] = "healthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        health_status["services"]["cache"] = "unhealthy"
        health_status["status"] = "degraded"

    # Check Ollama
    try:
        llm_service = LLMService()
        if await llm_service.check_health():
            health_status["services"]["llm"] = "healthy"
        else:
            health_status["services"]["llm"] = "unhealthy"
            health_status["status"] = "degraded"
        await llm_service.close()
    except Exception as e:
        logger.error(f"Ollama health check failed: {e}")
        health_status["services"]["llm"] = "unhealthy"
        health_status["status"] = "degraded"

    return health_status

