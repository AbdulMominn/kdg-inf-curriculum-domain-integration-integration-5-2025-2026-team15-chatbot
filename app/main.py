"""
Main FastAPI application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.api.routes import chat, games, health
from app.core.config import settings
from app.infrastructure.database import init_db
from app.services.embedding_service import EmbeddingService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    logger.info("Starting application...")

    # Initialize database
    await init_db()

    # Generate embeddings for existing content without embeddings
    embedding_service = EmbeddingService()
    await embedding_service.generate_missing_embeddings()

    logger.info("Application started successfully")

    yield

    logger.info("Shutting down application...")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="RAG-based chatbot for board game rules and platform guidance",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(games.router, prefix="/api", tags=["games"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Board Game Chatbot API",
        "version": settings.APP_VERSION,
        "docs": "/docs"
    }

