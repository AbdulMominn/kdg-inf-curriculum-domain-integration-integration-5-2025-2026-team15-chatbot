#!/bin/bash

echo "Starting Board Game Chatbot Setup..."

# Pull Ollama model
echo "Pulling Ollama model (this may take a while)..."
docker-compose exec ollama ollama pull llama3.2:3b

echo "Setup complete! The chatbot is ready to use."

