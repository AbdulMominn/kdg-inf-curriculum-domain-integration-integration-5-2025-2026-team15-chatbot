"""
Platform help repository for database operations
"""
import logging
from typing import List

from app.infrastructure.database import get_db_cursor

logger = logging.getLogger(__name__)


class PlatformHelpRepository:
    """Repository for platform help database operations"""

    async def search_help_by_vector(self, embedding: List[float], limit: int = 5, threshold: float = 0.7) -> List[dict]:
        """Search platform help using vector similarity"""
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    id,
                    category,
                    title,
                    content,
                    1 - (embedding <=> %s::vector) as similarity
                FROM platform_help
                WHERE embedding IS NOT NULL
                    AND 1 - (embedding <=> %s::vector) >= %s
                ORDER BY embedding <=> %s::vector
                LIMIT %s
            """, (embedding, embedding, threshold, embedding, limit))
            return cursor.fetchall()

    async def get_help_without_embeddings(self) -> List[dict]:
        """Get all platform help without embeddings"""
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT id, category, title, content
                FROM platform_help
                WHERE embedding IS NULL
            """)
            return cursor.fetchall()

    async def update_help_embedding(self, help_id: int, embedding: List[float]):
        """Update embedding for a help entry"""
        with get_db_cursor() as cursor:
            cursor.execute("""
                UPDATE platform_help
                SET embedding = %s::vector
                WHERE id = %s
            """, (embedding, help_id))

