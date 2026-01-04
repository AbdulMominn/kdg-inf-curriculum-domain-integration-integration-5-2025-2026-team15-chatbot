"""
Test script to verify the chatbot API
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint"""
    print("\n=== Testing Health Endpoint ===")
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))


def test_games_list():
    """Test games list endpoint"""
    print("\n=== Testing Games List Endpoint ===")
    response = requests.get(f"{BASE_URL}/api/games")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total games: {data['total']}")
    for game in data['games']:
        print(f"  - {game['name']} ({game['difficulty']})")


def test_game_rules(game_id=1):
    """Test game rules endpoint"""
    print(f"\n=== Testing Game Rules Endpoint (Game ID: {game_id}) ===")
    response = requests.get(f"{BASE_URL}/api/games/{game_id}/rules")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Game: {data['game']['name']}")
    print(f"Rules sections: {len(data['rules'])}")
    for rule in data['rules']:
        print(f"  {rule['section_order']}. {rule['section_title']}")


def test_chat(query):
    """Test chat endpoint"""
    print(f"\n=== Testing Chat Endpoint ===")
    print(f"Query: {query}")
    response = requests.post(
        f"{BASE_URL}/api/chat",
        json={"query": query}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"\nAnswer: {data['answer']}")
    print(f"\nCached: {data['cached']}")
    print(f"Response time: {data['response_time_ms']}ms")
    if data['sources']:
        print(f"\nSources ({len(data['sources'])}):")
        for source in data['sources']:
            print(f"  - {source['title']} ({source['type']}, similarity: {source['similarity']})")


def main():
    """Run all tests"""
    print("=" * 60)
    print("Board Game Chatbot API Test Suite")
    print("=" * 60)

    try:
        # Test health
        test_health()

        # Test games list
        test_games_list()

        # Test game rules
        test_game_rules(1)

        # Test chat with various queries
        test_chat("What are the rules of Connect Four?")
        test_chat("How do I win in Chess?")
        test_chat("How do I start a game?")
        test_chat("How do I reset my password?")

        # Test cache (ask same question again)
        test_chat("What are the rules of Connect Four?")

        print("\n" + "=" * 60)
        print("All tests completed!")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("\nError: Could not connect to the API.")
        print("Make sure the Docker containers are running:")
        print("  docker-compose up -d")
    except Exception as e:
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()

