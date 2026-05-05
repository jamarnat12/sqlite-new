#!/bin/bash

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

# Set Ollama models directory to the USB
export OLLAMA_MODELS="$SCRIPT_DIR/models"
export OLLAMA_HOST="127.0.0.1:11434"

echo "Checking Ollama service..."

# Function to check if Ollama is running
is_ollama_running() {
    curl -s http://localhost:11434/api/tags > /dev/null
    return $?
}

if is_ollama_running; then
    echo "Ollama is already running."
else
    echo "Ollama is not running. Attempting to start local binary..."
    if [ -f "./bin/ollama" ]; then
        chmod +x ./bin/ollama
        ./bin/ollama serve > ollama.log 2>&1 &
        OLLAMA_PID=$!
        echo "Starting Ollama (PID: $OLLAMA_PID)..."

        # Wait for it to be ready
        MAX_RETRIES=10
        COUNT=0
        while ! is_ollama_running && [ $COUNT -lt $MAX_RETRIES ]; do
            echo "Waiting for Ollama to initialize... ($((COUNT+1))/$MAX_RETRIES)"
            sleep 2
            COUNT=$((COUNT+1))
        done

        if ! is_ollama_running; then
            echo "Error: Failed to start Ollama."
            exit 1
        fi
    else
        echo "Error: Ollama binary not found in ./bin/ and no service running."
        echo "Please ensure Ollama is installed on the system or placed in ./bin/ollama"
        exit 1
    fi
fi

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Error: virtual environment (venv) not found. Please run ./setup.sh first."
    exit 1
fi

# Run the Python application
echo "Launching Chat Interface..."
python3 src/main.py

# Optional: Cleanup Ollama if we started it
if [ ! -z "$OLLAMA_PID" ]; then
    echo "Stopping local Ollama service..."
    kill $OLLAMA_PID
fi
