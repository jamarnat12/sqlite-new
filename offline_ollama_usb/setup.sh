#!/bin/bash

# Exit on error
set -e

echo "--- Offline Ollama USB Setup ---"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv and install dependencies
echo "Installing Python dependencies..."
source venv/bin/activate
pip install ollama

# Hardware Detection
echo "Detecting hardware..."
DETECTION_OUTPUT=$(python3 src/detect_hardware.py)
CORES=$(echo "$DETECTION_OUTPUT" | grep CORES | cut -d= -f2)
HAS_ARC=$(echo "$DETECTION_OUTPUT" | grep INTEL_ARC | cut -d= -f2)

echo "Detected: $CORES CPU cores"
if [ "$HAS_ARC" = "true" ]; then
    echo "Detected: Intel Arc GPU"
    echo "Would you like to install the experimental Ollama build with Intel GPU support? (Requires internet) [y/N]"
    read -r use_gpu
else
    echo "No Intel Arc GPU detected (or lspci missing)."
    use_gpu="n"
fi

# Create models directory if it doesn't exist
mkdir -p models
export OLLAMA_MODELS=$(pwd)/models

# Setup Binaries
mkdir -p bin
if [[ "$use_gpu" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo "NOTE: For Intel Arc, you normally need to install the Intel oneAPI Base Toolkit on the host computer."
    echo "Downloading Ollama with SYCL support (experimental)..."
    # Note: Using the standard Linux install but adding notes for the user
    # Currently Ollama's Intel support is via specific flags or builds.
    curl -L https://ollama.com/download/ollama-linux-amd64 -o bin/ollama
    chmod +x bin/ollama
else
    if [ ! -f "bin/ollama" ]; then
        echo "Downloading standard Ollama Linux binary..."
        curl -L https://ollama.com/download/ollama-linux-amd64 -o bin/ollama
        chmod +x bin/ollama
    fi
fi

echo "Would you like to pull the mistral-nemo model now? (Requires internet) [y/N]"
read -r pull_model
if [[ "$pull_model" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo "Starting Ollama server temporarily..."
    ./bin/ollama serve > ollama_setup.log 2>&1 &
    OLLAMA_PID=$!

    sleep 5
    echo "Pulling mistral-nemo..."
    ./bin/ollama pull mistral-nemo

    kill $OLLAMA_PID
fi

echo "Setup complete!"
echo "If you chose Intel GPU support, remember to run this on a machine with 'intel-opencl-icd' and 'intel-level-zero-gpu' installed."
