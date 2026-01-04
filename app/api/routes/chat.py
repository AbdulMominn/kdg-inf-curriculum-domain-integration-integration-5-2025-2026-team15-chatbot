"""
Chat endpoint for RAG-based chatbot
"""
from fastapi import APIRouter, HTTPException
import logging

from app.core.models import ChatMessage, ChatResponse
from app.services.rag_service import RAGService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """
    Chat with the RAG-based chatbot

    Supports queries about:
    - Game rules (e.g., "What are the rules of Connect Four?")
    - Platform guidance (e.g., "How do I start a game?")
    - General assistance
    """
    try:
        rag_service = RAGService()
        answer, sources, cached, response_time = await rag_service.process_query(message.query)

        return ChatResponse(
            answer=answer,
            sources=sources,
            cached=cached,
            response_time_ms=response_time
        )

    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        raise HTTPException(status_code=500, detail="Error processing your request")

