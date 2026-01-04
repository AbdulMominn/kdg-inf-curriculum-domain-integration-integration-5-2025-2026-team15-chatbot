"""
LLM service for interacting with Ollama
"""
import logging
import httpx
from typing import Optional

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with Ollama LLM"""

    def __init__(self):
        self.base_url = settings.OLLAMA_HOST
        self.model = settings.OLLAMA_MODEL
        self.client = httpx.AsyncClient(timeout=60.0)

    async def generate(self, prompt: str, context: Optional[str] = None) -> str:
        """Generate text using the LLM"""
        try:
            # Build the full prompt
            if context:
                full_prompt = f"""You are a helpful assistant for a board game platform. Use the following context to answer the user's question accurately and concisely.

Context:
{context}

User Question: {prompt}

Answer (be clear, concise, and friendly):"""
            else:
                full_prompt = f"""You are a helpful assistant for a board game platform. Answer the user's question accurately and concisely.

User Question: {prompt}

Answer:"""

            # Call Ollama API
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "num_predict": 500
                    }
                }
            )

            response.raise_for_status()
            result = response.json()
            return result.get("response", "").strip()

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error from Ollama: {e}")
            return "I'm having trouble connecting to the language model. Please try again later."
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "I encountered an error while generating a response. Please try again."

    async def check_health(self) -> bool:
        """Check if Ollama is available"""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except Exception:
            return False

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()

