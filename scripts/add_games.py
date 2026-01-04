"""
Script to add more games and rules to the database
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import asyncio
from app.infrastructure.database import get_db_cursor
from app.services.embedding_service import EmbeddingService


async def add_game_with_rules(name: str, description: str, min_players: int, max_players: int,
                               estimated_time: int, difficulty: str, rules: list):
    """Add a new game with its rules"""

    with get_db_cursor() as cursor:
        # Insert game
        cursor.execute("""
            INSERT INTO games (name, description, min_players, max_players, estimated_time, difficulty)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (name, description, min_players, max_players, estimated_time, difficulty))

        game_id = cursor.fetchone()['id']
        print(f"Added game: {name} (ID: {game_id})")

        # Insert rules
        embedding_service = EmbeddingService()

        for order, (title, content) in enumerate(rules, start=1):
            # Generate embedding
            text = f"{title}: {content}"
            embedding = embedding_service.generate_embedding(text)

            cursor.execute("""
                INSERT INTO game_rules (game_id, section_title, section_order, content, embedding)
                VALUES (%s, %s, %s, %s, %s::vector)
            """, (game_id, title, order, content, embedding))

            print(f"  Added rule: {title}")

        print(f"Successfully added {name} with {len(rules)} rules")


async def main():
    """Main function to add sample games"""

    # Example: Add Monopoly
    monopoly_rules = [
        ("Objective", "The objective of Monopoly is to become the wealthiest player by buying, renting, and trading properties while bankrupting opponents."),
        ("Setup", "Each player starts with $1,500. Place your token on GO. Shuffle the Chance and Community Chest cards and place them face-down on the board. One player acts as the Banker."),
        ("Taking Turns", "Roll both dice and move your token clockwise around the board the number of spaces shown. Follow the instructions for the space you land on. If you roll doubles, take another turn after completing your move."),
        ("Buying Property", "When you land on an unowned property, you may buy it from the Bank at its printed price. If you don't buy it, the Banker auctions it to the highest bidder."),
        ("Paying Rent", "When you land on a property owned by another player, you must pay them rent according to the property card. Rent increases with houses and hotels."),
        ("Houses and Hotels", "Once you own all properties in a color group, you can buy houses and hotels to increase rent. Houses must be built evenly across the group."),
        ("Winning", "The game ends when all other players have gone bankrupt. The last player with money wins.")
    ]

    await add_game_with_rules(
        name="Monopoly",
        description="A classic property trading game where players buy, sell, and develop properties to bankrupt opponents",
        min_players=2,
        max_players=8,
        estimated_time=120,
        difficulty="Medium",
        rules=monopoly_rules
    )

    print("\nAll games added successfully!")


if __name__ == "__main__":
    asyncio.run(main())

