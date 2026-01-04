# chatbot



## Getting started

To make it easy for you to get started with GitLab, here's a list of recommended next steps.

Already a pro? Just edit this README.md and make it your own. Want to make it easy? [Use the template at the bottom](#editing-this-readme)!

### Prerequisites

- Docker Desktop (Windows/Mac) or Docker Engine + Docker Compose (Linux)
- At least 4GB RAM (for running Ollama LLM)
- 10GB free disk space

### Installation

1. **Clone the repository**
   ```bash
   git clone https://gitlab.com/kdg-ti/inf-curriculum/domain-integration/integration-5/2025-2026/team15/chatbot.git
   cd chatbot
   ```

2. **Create environment file**
   ```bash
   # Windows PowerShell
   Copy-Item .env.example .env
   
   # Linux/Mac
   cp .env.example .env
   ```

3. **Start the services**
   ```bash
   docker-compose up -d
   ```

4. **Pull the LLM model** (first time only, takes 5-10 minutes)
   ```bash
   # Windows PowerShell
   .\scripts\setup.ps1
   
   # Linux/Mac
   chmod +x scripts/setup.sh
   ./scripts/setup.sh
   ```

5. **Verify installation**
   ```bash
   # Windows PowerShell
   python scripts\test_api.py
   
   # Linux/Mac
   python scripts/test_api.py
   ```

The API will be available at: `http://localhost:8004`

API Documentation: `http://localhost:8004/docs`

## 📡 API Endpoints

### Chat Endpoint
```bash
POST /api/chat
Content-Type: application/json

{
  "query": "What are the rules of Connect Four?"
}
```

**Response:**
```json
{
  "answer": "Connect Four is a two-player game where...",
  "sources": [
    {
      "type": "game_rule",
      "title": "Connect Four",
      "section": "Objective",
      "similarity": 0.892
    }
  ],
  "cached": false,
  "response_time_ms": 1247
}
```

### Games List
```bash
GET /api/games
```

### Game Rules
```bash
GET /api/games/{game_id}/rules
```

### Health Check
```bash
GET /api/health
```

## 🎮 Adding New Games

Use the provided script to add new games and rules:

```python
# Edit scripts/add_games.py with your game data
python scripts/add_games.py
```

Or add directly through SQL:

```sql
-- Insert game
INSERT INTO games (name, description, min_players, max_players, estimated_time, difficulty)
VALUES ('Your Game', 'Description', 2, 4, 30, 'Medium');

-- Insert rules (embeddings will be generated automatically on next startup)
INSERT INTO game_rules (game_id, section_title, section_order, content)
VALUES (
  (SELECT id FROM games WHERE name = 'Your Game'),
  'Objective',
  1,
  'The goal of the game is...'
);
```

## 🔧 Configuration

Key environment variables in `.env`:

- `OLLAMA_MODEL`: LLM model (default: llama3.2:3b, alternatives: mistral:7b, llama2:7b)
- `EMBEDDING_MODEL`: Embedding model (default: all-MiniLM-L6-v2)
- `MAX_CONTEXT_CHUNKS`: Number of context chunks for RAG (default: 5)
- `SIMILARITY_THRESHOLD`: Minimum similarity score (default: 0.7)
- `CACHE_TTL`: Cache time-to-live in seconds (default: 3600)

## 🧪 Testing

Run the test suite:
```bash
python scripts/test_api.py
```

Test individual endpoints:
```bash
# Using curl (PowerShell)
Invoke-WebRequest -Uri http://localhost:8000/api/health | Select-Object -Expand Content

# Using curl (Linux/Mac)
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"query":"How do I win at Chess?"}'
```

## 🐛 Troubleshooting

### Ollama model not loading
```bash
# Manually pull the model
docker-compose exec ollama ollama pull llama3.2:3b

# Check Ollama logs
docker-compose logs ollama
```

### Database connection errors
```bash
# Check PostgreSQL logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

### Slow responses
- Check if model is loaded: `docker-compose exec ollama ollama list`
- Increase cache TTL in `.env`
- Consider using a smaller model or adjust `MAX_CONTEXT_CHUNKS`

## 📈 Performance

- **Cached queries**: 10-50ms
- **First-time queries**: 1-3 seconds
- **Embedding generation**: ~50ms per text
- **Vector search**: <100ms

## 🔐 Security Notes

For production deployment:

1. Change default passwords in `.env`
2. Configure CORS properly in `app/main.py`
3. Add API authentication
4. Use environment-specific configs
5. Enable HTTPS/TLS

## 📝 Project Structure

```
chatbot/
├── app/
│   ├── api/routes/          # API endpoints
│   ├── core/                # Models and config
│   ├── services/            # Business logic
│   ├── repositories/        # Data access
│   └── infrastructure/      # External services
├── scripts/                 # Utility scripts
├── docker-compose.yml       # Service orchestration
├── Dockerfile              # API container
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 📚 Example Queries

- "What are the rules of Connect Four?"
- "How do I win at Chess?"
- "How do I start a game?"
- "How do I reset my password?"
- "What games are available?"
- "Explain castling in Chess"

---