#!/bin/bash

# QA Test Case Generator - Quick Start Script
# This script helps you get started quickly

set -e

echo "========================================="
echo "QA Test Case Generator - Quick Start"
echo "========================================="
echo ""

# Check if Ollama is installed
echo "1. Checking Ollama installation..."
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama is not installed!"
    echo "Please install Ollama:"
    echo "  brew install ollama"
    echo "  OR download from https://ollama.ai"
    exit 1
fi
echo "✅ Ollama is installed"

# Check if Ollama is running
echo ""
echo "2. Checking if Ollama is running..."
if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "⚠️  Ollama is not running. Starting Ollama..."
    ollama serve &
    sleep 3
fi
echo "✅ Ollama is running"

# Pull required models
echo ""
echo "3. Pulling required Ollama models (this may take a few minutes)..."
if ! ollama list | grep -q "llama2"; then
    echo "Pulling llama2..."
    ollama pull llama2
fi

if ! ollama list | grep -q "nomic-embed-text"; then
    echo "Pulling nomic-embed-text..."
    ollama pull nomic-embed-text
fi
echo "✅ Models are ready"

# Setup backend
echo ""
echo "4. Setting up backend..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp ../.env.example .env
fi

# Create necessary directories
mkdir -p data/chromadb data/uploads data/exports logs

echo "✅ Backend setup complete"

# Setup frontend
echo ""
echo "5. Setting up frontend..."
cd ../frontend

if [ ! -d "node_modules" ]; then
    echo "Installing Node dependencies..."
    npm install
fi

echo "✅ Frontend setup complete"

# Instructions
echo ""
echo "========================================="
echo "✅ Setup Complete!"
echo "========================================="
echo ""
echo "To start the application:"
echo ""
echo "Terminal 1 - Backend:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  uvicorn app.main:app --reload"
echo ""
echo "Terminal 2 - Frontend:"
echo "  cd frontend"
echo "  npm start"
echo ""
echo "Then open: http://localhost:3000"
echo ""
echo "API Documentation: http://localhost:8000/api/docs"
echo "========================================="
