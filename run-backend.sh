#!/bin/bash

# QA Test Case Generator - Backend Runner (Mac/Linux)

cd "$(dirname "$0")/backend"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please run ./setup.sh first"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
    echo "Warning: Ollama doesn't seem to be running on port 11434"
    echo "Make sure Ollama is started before using the application"
    echo ""
fi

echo "Starting backend server..."
echo "API will be available at: http://localhost:8000"
echo "API docs: http://localhost:8000/docs"
echo ""

# Start uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
