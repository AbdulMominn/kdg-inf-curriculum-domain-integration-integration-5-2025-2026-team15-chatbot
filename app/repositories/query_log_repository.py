"""
Query log repository
"""
import logging
from app.infrastructure.database import get_db_cursor

logger = logging.getLogger(__name__)


class QueryLogRepository:
    """Repository for query logging"""

    async def log_query(
        self,
        query: str,
        response_type: str,
        cached: bool,
        response_time_ms: int
    ):
        """Log a query"""
        try:
            with get_db_cursor() as cursor:
                cursor.execute("""
                    INSERT INTO query_logs (query, response_type, cached, response_time_ms)
                    VALUES (%s, %s, %s, %s)
                """, (query, response_type, cached, response_time_ms))
        except Exception as e:
            logger.error(f"Error logging query: {e}")

