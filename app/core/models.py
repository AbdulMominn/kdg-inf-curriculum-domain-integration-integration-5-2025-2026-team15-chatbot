"""
Domain models (entities)
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class Game(BaseModel):
    """Game entity"""
    id: int
    name: str
    description: Optional[str] = None
    min_players: Optional[int] = None
    max_players: Optional[int] = None
    estimated_time: Optional[int] = None
    difficulty: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GameRule(BaseModel):
    """Game rule entity"""
    id: int
    game_id: int
    section_title: str
    section_order: int
    content: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PlatformHelp(BaseModel):
    """Platform help entity"""
    id: int
    category: str
    title: str
    content: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    """Chat message"""
    query: str = Field(..., min_length=1, max_length=1000)


class ChatResponse(BaseModel):
    """Chat response"""
    answer: str
    sources: list[dict] = []
    cached: bool = False
    response_time_ms: int = 0


class GameListResponse(BaseModel):
    """List of games response"""
    games: list[Game]
    total: int


class GameRulesResponse(BaseModel):
    """Game rules response"""
    game: Game
    rules: list[GameRule]

