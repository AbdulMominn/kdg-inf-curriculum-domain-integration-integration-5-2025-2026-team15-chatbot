"""
RAG (Retrieval-Augmented Generation) service
"""
import logging
import time
from typing import Tuple, List

from app.core.config import settings
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.repositories.game_repository import GameRepository
from app.repositories.platform_help_repository import PlatformHelpRepository
from app.repositories.query_log_repository import QueryLogRepository
from app.infrastructure.cache import CacheService

logger = logging.getLogger(__name__)


class RAGService:
    """Service for Retrieval-Augmented Generation"""

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.llm_service = LLMService()
        self.game_repo = GameRepository()
        self.help_repo = PlatformHelpRepository()
        self.log_repo = QueryLogRepository()
        self.cache = CacheService()

    async def process_query(self, query: str) -> Tuple[str, List[dict], bool, int]:
        """
        Process a user query using RAG
        Returns: (answer, sources, cached, response_time_ms)
        """
        start_time = time.time()

        # Check cache first
        cache_key = self.cache.generate_cache_key("query", query)
        cached_result = self.cache.get(cache_key)

        if cached_result:
            response_time = int((time.time() - start_time) * 1000)
            await self.log_repo.log_query(query, "cached", True, response_time)
            logger.info(f"Cache hit for query: {query[:50]}...")
            return (
                cached_result["answer"],
                cached_result["sources"],
                True,
                response_time
            )

        # Generate embedding for the query
        query_embedding = self.embedding_service.generate_embedding(query)

        # Retrieve relevant context from both game rules and platform help
        game_results = await self.game_repo.search_rules_by_vector(
            query_embedding,
            limit=settings.MAX_CONTEXT_CHUNKS,
            threshold=settings.SIMILARITY_THRESHOLD
        )

        help_results = await self.help_repo.search_help_by_vector(
            query_embedding,
            limit=settings.MAX_CONTEXT_CHUNKS,
            threshold=settings.SIMILARITY_THRESHOLD
        )

        # Combine and sort results by similarity
        all_results = []

        for result in game_results:
            all_results.append({
                "type": "game_rule",
                "game_name": result["game_name"],
                "section": result["section_title"],
                "content": result["content"],
                "similarity": float(result["similarity"])
            })

        for result in help_results:
            all_results.append({
                "type": "platform_help",
                "category": result["category"],
                "title": result["title"],
                "content": result["content"],
                "similarity": float(result["similarity"])
            })

        # Sort by similarity and take top results
        all_results.sort(key=lambda x: x["similarity"], reverse=True)
        top_results = all_results[:settings.MAX_CONTEXT_CHUNKS]

        # Build context for LLM
        if top_results:
            context_parts = []
            for i, result in enumerate(top_results, 1):
                if result["type"] == "game_rule":
                    context_parts.append(
                        f"{i}. [{result['game_name']} - {result['section']}]\n{result['content']}"
                    )
                else:
                    context_parts.append(
                        f"{i}. [{result['category']} - {result['title']}]\n{result['content']}"
                    )
            context = "\n\n".join(context_parts)
            response_type = "rag"
        else:
            context = None
            response_type = "general"

        # Generate response using LLM
        answer = await self.llm_service.generate(query, context)

        # Calculate response time
        response_time = int((time.time() - start_time) * 1000)

        # Prepare sources for response
        sources = [
            {
                "type": r["type"],
                "title": r.get("game_name") or r.get("title"),
                "section": r.get("section") or r.get("category"),
                "similarity": round(r["similarity"], 3)
            }
            for r in top_results
        ]

        # Cache the result
        cache_data = {
            "answer": answer,
            "sources": sources
        }
        self.cache.set(cache_key, cache_data)

        # Log the query
        await self.log_repo.log_query(query, response_type, False, response_time)

        logger.info(f"Processed query in {response_time}ms with {len(sources)} sources")

        return answer, sources, False, response_time

