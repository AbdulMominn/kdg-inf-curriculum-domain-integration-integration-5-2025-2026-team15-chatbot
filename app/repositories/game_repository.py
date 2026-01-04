"""
Game repository for database operations
"""
import logging
from typing import List, Optional

from app.core.models import Game, GameRule
from app.infrastructure.database import get_db_cursor

logger = logging.getLogger(__name__)


class GameRepository:
    """Repository for game-related database operations"""

    async def get_all_games(self) -> List[Game]:
        """Get all games"""
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT id, name, description, min_players, max_players, 
                       estimated_time, difficulty, created_at, updated_at
                FROM games
                ORDER BY name
            """)
            rows = cursor.fetchall()
            return [Game(**row) for row in rows]

    async def get_game_by_id(self, game_id: int) -> Optional[Game]:
        """Get game by ID"""
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT id, name, description, min_players, max_players, 
                       estimated_time, difficulty, created_at, updated_at
                FROM games
                WHERE id = %s
            """, (game_id,))
            row = cursor.fetchone()
            return Game(**row) if row else None

    async def get_game_by_name(self, name: str) -> Optional[Game]:
        """Get game by name"""
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT id, name, description, min_players, max_players, 
                       estimated_time, difficulty, created_at, updated_at
                FROM games
                WHERE LOWER(name) = LOWER(%s)
            """, (name,))
            row = cursor.fetchone()
            return Game(**row) if row else None

    async def get_game_rules(self, game_id: int) -> List[GameRule]:
        """Get all rules for a game"""
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT id, game_id, section_title, section_order, content, 
                       created_at, updated_at
                FROM game_rules
                WHERE game_id = %s
                ORDER BY section_order
            """, (game_id,))
            rows = cursor.fetchall()
            return [GameRule(**row) for row in rows]

    async def search_rules_by_vector(self, embedding: List[float], limit: int = 5, threshold: float = 0.7) -> List[dict]:
        """Search game rules using vector similarity"""
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    gr.id,
                    gr.game_id,
                    gr.section_title,
                    gr.content,
                    g.name as game_name,
                    1 - (gr.embedding <=> %s::vector) as similarity
                FROM game_rules gr
                JOIN games g ON gr.game_id = g.id
                WHERE gr.embedding IS NOT NULL
                    AND 1 - (gr.embedding <=> %s::vector) >= %s
                ORDER BY gr.embedding <=> %s::vector
                LIMIT %s
            """, (embedding, embedding, threshold, embedding, limit))
            return cursor.fetchall()

    async def get_rules_without_embeddings(self) -> List[dict]:
        """Get all game rules without embeddings"""
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT id, game_id, section_title, content
                FROM game_rules
                WHERE embedding IS NULL
            """)
            return cursor.fetchall()

    async def update_rule_embedding(self, rule_id: int, embedding: List[float]):
        """Update embedding for a rule"""
        with get_db_cursor() as cursor:
            cursor.execute("""
                UPDATE game_rules
                SET embedding = %s::vector
                WHERE id = %s
            """, (embedding, rule_id))

