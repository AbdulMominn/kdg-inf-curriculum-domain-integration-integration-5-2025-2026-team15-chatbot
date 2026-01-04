"""
Games endpoint for listing games and rules
"""
from fastapi import APIRouter, HTTPException
import logging

from app.core.models import GameListResponse, GameRulesResponse
from app.repositories.game_repository import GameRepository

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/games", response_model=GameListResponse)
async def list_games():
    """
    Get list of all available board games
    """
    try:
        game_repo = GameRepository()
        games = await game_repo.get_all_games()

        return GameListResponse(
            games=games,
            total=len(games)
        )

    except Exception as e:
        logger.error(f"Error fetching games: {e}")
        raise HTTPException(status_code=500, detail="Error fetching games")


@router.get("/games/{game_id}/rules", response_model=GameRulesResponse)
async def get_game_rules(game_id: int):
    """
    Get detailed rules for a specific game
    """
    try:
        game_repo = GameRepository()

        # Get game
        game = await game_repo.get_game_by_id(game_id)
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")

        # Get rules
        rules = await game_repo.get_game_rules(game_id)

        return GameRulesResponse(
            game=game,
            rules=rules
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching game rules: {e}")
        raise HTTPException(status_code=500, detail="Error fetching game rules")

