#!/bin/bash

# QA Test Case Generator - Setup Script for Mac/Linux
# This script automates the installation and setup process

set -e  # Exit on error

echo "=================================="
echo "QA Test Case Generator - Setup"
echo "Platform: $(uname -s)"
echo "=================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running on Mac or Linux
OS="$(uname -s)"
case "${OS}" in
    Linux*)     MACHINE=Linux;;
    Darwin*)    MACHINE=Mac;;
    *)          MACHINE="UNKNOWN:${OS}"
esac

echo -e "${GREEN}Detected OS: ${MACHINE}${NC}"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Python 3
echo "Checking Python installation..."
if ! command_exists python3; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    echo "Please install Python 3.8 or higher:"
    if [ "$MACHINE" = "Mac" ]; then
        echo "  brew install python3"
    else
        echo "  sudo apt-get install python3 python3-pip"
    fi
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✓ Python ${PYTHON_VERSION} found${NC}"

# Check Node.js
echo "Checking Node.js installation..."
if ! command_exists node; then
    echo -e "${RED}Error: Node.js is not installed${NC}"
    echo "Please install Node.js 16+ from https://nodejs.org/"
    exit 1
fi

NODE_VERSION=$(node --version)
echo -e "${GREEN}✓ Node.js ${NODE_VERSION} found${NC}"

# Check npm
if ! command_exists npm; then
    echo -e "${RED}Error: npm is not installed${NC}"
    exit 1
fi

NPM_VERSION=$(npm --version)
echo -e "${GREEN}✓ npm ${NPM_VERSION} found${NC}"
echo ""

# Check Ollama
echo "Checking Ollama installation..."
if ! command_exists ollama; then
    echo -e "${YELLOW}Warning: Ollama is not installed${NC}"
    echo "Ollama is required for LLM functionality."
    echo ""
    echo "To install Ollama:"
    if [ "$MACHINE" = "Mac" ]; then
        echo "  Visit: https://ollama.ai/download/mac"
    else
        echo "  curl -fsSL https://ollama.ai/install.sh | sh"
    fi
    echo ""
    read -p "Continue without Ollama? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo -e "${GREEN}✓ Ollama found${NC}"
fi
echo ""

# Install Tesseract (for OCR)
echo "Checking Tesseract OCR..."
if ! command_exists tesseract; then
    echo -e "${YELLOW}Warning: Tesseract OCR is not installed${NC}"
    echo "Tesseract is required for image processing."
    echo ""
    echo "To install Tesseract:"
    if [ "$MACHINE" = "Mac" ]; then
        echo "  brew install tesseract"
    else
        echo "  sudo apt-get install tesseract-ocr"
    fi
    echo ""
    read -p "Continue without Tesseract? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo -e "${GREEN}✓ Tesseract found${NC}"
fi
echo ""

# Setup Backend
echo "=================================="
echo "Setting up Backend..."
echo "=================================="
cd backend

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv
echo -e "${GREEN}✓ Virtual environment created${NC}"

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip --break-system-packages 2>/dev/null || pip install --upgrade pip

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt --break-system-packages 2>/dev/null || pip install -r requirements.txt

echo -e "${GREEN}✓ Backend setup complete${NC}"
echo ""

# Create data directories
echo "Creating data directories..."
mkdir -p data/uploads data/exports data/chromadb logs
echo -e "${GREEN}✓ Data directories created${NC}"
echo ""

# Setup Frontend
echo "=================================="
echo "Setting up Frontend..."
echo "=================================="
cd ../frontend

# Install npm dependencies
echo "Installing Node.js dependencies..."
npm install

echo -e "${GREEN}✓ Frontend setup complete${NC}"
echo ""

# Pull Ollama models
cd ..
if command_exists ollama; then
    echo "=================================="
    echo "Downloading Ollama Models..."
    echo "=================================="
    echo "This may take a few minutes..."
    
    echo "Pulling llama2:7b-chat-q4_0..."
    ollama pull llama2:7b-chat-q4_0
    
    echo "Pulling nomic-embed-text..."
    ollama pull nomic-embed-text
    
    echo -e "${GREEN}✓ Ollama models downloaded${NC}"
    echo ""
fi

# Create .env file if it doesn't exist
if [ ! -f backend/.env ]; then
    echo "Creating .env file..."
    cat > backend/.env << EOF
# Application Settings
APP_NAME=QA Test Case Generator
APP_VERSION=1.0.0

# Ollama Settings
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2:7b-chat-q4_0
EMBEDDING_MODEL=nomic-embed-text

# ChromaDB Settings
CHROMADB_PATH=./data/chromadb
CHROMADB_COLLECTION=qa_documents

# Processing Settings
CHUNK_SIZE=800
CHUNK_OVERLAP=150
TOP_K_RETRIEVAL=3

# File Settings
UPLOAD_DIR=./data/uploads
EXPORT_DIR=./data/exports
MAX_UPLOAD_SIZE=52428800

# Figma (Optional)
FIGMA_ACCESS_TOKEN=
EOF
    echo -e "${GREEN}✓ .env file created${NC}"
fi

echo ""
echo "=================================="
echo -e "${GREEN}Setup Complete!${NC}"
echo "=================================="
echo ""
echo "To start the application:"
echo ""
echo "Terminal 1 (Backend):"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "Terminal 2 (Frontend):"
echo "  cd frontend"
echo "  npm start"
echo ""
echo "Then open: http://localhost:3000"
echo ""

# Make run scripts executable
chmod +x run-backend.sh run-frontend.sh 2>/dev/null || true

echo "You can also use the convenience scripts:"
echo "  ./run-backend.sh   (start backend)"
echo "  ./run-frontend.sh  (start frontend)"
echo ""
