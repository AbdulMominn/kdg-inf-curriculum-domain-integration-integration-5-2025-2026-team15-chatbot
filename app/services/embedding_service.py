"""
Embedding service for generating and managing vector embeddings
"""
import logging
from typing import List
from sentence_transformers import SentenceTransformer

from app.core.config import settings
from app.repositories.game_repository import GameRepository
from app.repositories.platform_help_repository import PlatformHelpRepository

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings using sentence-transformers"""

    def __init__(self):
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.game_repo = GameRepository()
        self.help_repo = PlatformHelpRepository()
        logger.info("Embedding model loaded successfully")

    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        embedding = self.model.encode(text, convert_to_tensor=False)
        return embedding.tolist()

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        embeddings = self.model.encode(texts, convert_to_tensor=False, show_progress_bar=True)
        return [emb.tolist() for emb in embeddings]

    async def generate_missing_embeddings(self):
        """Generate embeddings for content without them"""
        try:
            # Generate embeddings for game rules
            rules = await self.game_repo.get_rules_without_embeddings()
            if rules:
                logger.info(f"Generating embeddings for {len(rules)} game rules...")
                for rule in rules:
                    text = f"{rule['section_title']}: {rule['content']}"
                    embedding = self.generate_embedding(text)
                    await self.game_repo.update_rule_embedding(rule['id'], embedding)
                logger.info(f"Generated embeddings for {len(rules)} game rules")

            # Generate embeddings for platform help
            help_entries = await self.help_repo.get_help_without_embeddings()
            if help_entries:
                logger.info(f"Generating embeddings for {len(help_entries)} help entries...")
                for entry in help_entries:
                    text = f"{entry['title']}: {entry['content']}"
                    embedding = self.generate_embedding(text)
                    await self.help_repo.update_help_embedding(entry['id'], embedding)
                logger.info(f"Generated embeddings for {len(help_entries)} help entries")

            if not rules and not help_entries:
                logger.info("All content already has embeddings")

        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise

