# Offline Ollama USB

This project is designed to run Ollama and a Mistral-Nemo chat interface directly from a USB drive on Linux.

## Directory Structure

- `bin/`: Place the `ollama` Linux binary here.
- `models/`: Stores the downloaded LLM models.
- `data/`: Contains the SQLite database for chat history.
- `src/`: Python source code for the chat interface.
- `venv/`: (Created after setup) Python virtual environment.

## Setup Instructions

1. **Ollama Binary:**
   Download the Ollama Linux binary and place it in the `bin/` folder.
   You can usually find it at `https://ollama.com/download/linux` or by running `curl -L https://ollama.com/download/ollama-linux-amd64 -o bin/ollama` and then `chmod +x bin/ollama`.

2. **Run Setup:**
   Run `./setup.sh` while connected to the internet. This will:
   - Create a Python virtual environment.
   - Install necessary dependencies (`ollama` library).
   - Attempt to pull the `mistral-nemo` model to the USB drive.

## Hardware Support

- **CPU:** Automatically detects core count and uses 80% for optimal speed.
- **Intel Arc GPU:** Detects Arc GPUs and provides an option during setup to enable experimental support.
  - *Requirement:* To use the GPU, the host computer must have Intel drivers installed (`intel-opencl-icd`, `intel-level-zero-gpu`).

## Customization

- **Interactive Threads:** Type `/threads 10` during chat to change CPU usage on the fly.
- **Context Window:** Adjust `CONTEXT_WINDOW` in `src/main.py`.
- **Model Size:** By default, it pulls `mistral-nemo`. For faster performance on weaker hardware, change the model name in `src/main.py` to a more quantized version (e.g., `mistral-nemo:12b-instruct-v1-q2_K`).

## Usage

1. Plug in the USB.
2. Open a terminal in this directory.
3. Run `./start.sh`.
