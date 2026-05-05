#!/bin/bash

# Exit on error
set -e

echo "Setting up Offline Ollama on USB..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv and install dependencies
echo "Installing Python dependencies..."
source venv/bin/activate
pip install ollama

# Create models directory if it doesn't exist
mkdir -p models

# Setup environment for Ollama
export OLLAMA_MODELS=$(pwd)/models

# Check if ollama is available to pull the model
if command -v ./bin/ollama &> /dev/null; then
    OLLAMA_BIN="./bin/ollama"
elif command -v ollama &> /dev/null; then
    OLLAMA_BIN="ollama"
else
    echo "Ollama binary not found in ./bin/ or system PATH."
    echo "Please download it to ./bin/ollama or install it to pull the model."
    exit 1
fi

echo "Would you like to pull the mistral-nemo model now? (Requires internet) [y/N]"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo "Starting Ollama server temporarily to pull model..."
    # Start ollama server in background
    $OLLAMA_BIN serve > ollama_setup.log 2>&1 &
    OLLAMA_PID=$!

    echo "Waiting for Ollama server to start..."
    sleep 5

    echo "Pulling mistral-nemo..."
    $OLLAMA_BIN pull mistral-nemo

    echo "Stopping Ollama server..."
    kill $OLLAMA_PID
fi

echo "Setup complete!"
