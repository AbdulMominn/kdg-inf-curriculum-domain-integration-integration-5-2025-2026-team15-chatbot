# Board Game Chatbot Setup Script

Write-Host "Starting Board Game Chatbot Setup..." -ForegroundColor Green

# Pull Ollama model
Write-Host "Pulling Ollama model (this may take a while)..." -ForegroundColor Yellow
docker-compose exec ollama ollama pull llama3.2:3b

# Load the model into memory
Write-Host "Loading model into memory..." -ForegroundColor Yellow
docker-compose exec ollama ollama run llama3.2:3b "Model loaded successfully"

Write-Host "Setup complete! The chatbot is ready to use." -ForegroundColor Green