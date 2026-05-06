#!/bin/bash

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

# Set Ollama models directory to the USB
export OLLAMA_MODELS="$SCRIPT_DIR/models"
export OLLAMA_HOST="127.0.0.1:11434"

# Hardware Detection for dynamic config
DETECTION_OUTPUT=$(python3 src/detect_hardware.py)
CORES=$(echo "$DETECTION_OUTPUT" | grep CORES | cut -d= -f2)
HAS_ARC=$(echo "$DETECTION_OUTPUT" | grep INTEL_ARC | cut -d= -f2)

if [ "$HAS_ARC" = "true" ]; then
    echo "Running in Intel Arc GPU mode."
    # Environment variables for Intel GPU if needed
    # export ZES_ENABLE_SYSMAN=1
else
    echo "Running in CPU mode ($CORES cores detected)."
fi

# Function to check if Ollama is running
is_ollama_running() {
    curl -s http://localhost:11434/api/tags > /dev/null
    return $?
}

# Cleanup on exit
cleanup() {
    if [ ! -z "$OLLAMA_PID" ]; then
        echo "Stopping local Ollama service..."
        kill $OLLAMA_PID
    fi
}
trap cleanup EXIT

if is_ollama_running; then
    echo "Ollama is already running."
else
    echo "Ollama is not running. Starting local binary..."
    if [ -f "./bin/ollama" ]; then
        chmod +x ./bin/ollama
        ./bin/ollama serve > ollama.log 2>&1 &
        OLLAMA_PID=$!

        # Wait for it to be ready
        MAX_RETRIES=15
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
        exit 1
    fi
fi

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Error: virtual environment (venv) not found. Run ./setup.sh first."
    exit 1
fi

# Export hardware info for the python script
export DETECTED_CORES=$CORES
export DETECTED_GPU=$HAS_ARC

# Run the Python application
echo "Launching Chat Interface..."
python3 src/main.py
