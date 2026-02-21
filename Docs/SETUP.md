# QA Test Case Generator - Setup & Deployment Guide

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Quick Start](#quick-start)
3. [Manual Setup](#manual-setup)
4. [Docker Setup](#docker-setup)
5. [Configuration](#configuration)
6. [Usage Examples](#usage-examples)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software

1. **Python 3.9+**
   ```bash
   python --version  # Should be 3.9 or higher
   ```

2. **Node.js 16+**
   ```bash
   node --version  # Should be 16 or higher
   npm --version
   ```

3. **Ollama (on Mac)**
   ```bash
   # Install Ollama
   brew install ollama
   
   # Or download from: https://ollama.ai
   ```

4. **Tesseract OCR** (Optional, for image processing)
   ```bash
   brew install tesseract
   ```

5. **Docker & Docker Compose** (Optional, for containerized deployment)
   ```bash
   docker --version
   docker-compose --version
   ```

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd qa-testcase-generator
```

### 1.1 update IP in frontend/.env
REACT_APP_API_URL=http://<Machine IP>:8000/api/v1

### 2. Setup Ollama

```bash
# Start Ollama service
ollama serve

# In another terminal, pull required models
ollama pull llama2
ollama pull nomic-embed-text

# Verify models are installed
ollama list
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp ../.env.example .env

# Edit .env if needed (defaults should work for local setup)

# Start backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`
API docs at: `http://localhost:8000/api/docs`

### 4. Frontend Setup

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start frontend
npm start
```

Frontend will be available at: `http://localhost:3000`

### 5. Verify Installation

1. Open `http://localhost:3000` in your browser
2. Try generating test cases with sample text
3. Check backend health: `http://localhost:8000/api/v1/health`

## Manual Setup

### Backend Setup (Detailed)

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p data/chromadb data/uploads data/exports logs

# Copy environment file
cp ../.env.example .env

# Configure environment variables (edit .env)
# Key settings:
# - OLLAMA_BASE_URL=http://localhost:11434
# - OLLAMA_MODEL=llama2
# - EMBEDDING_MODEL=nomic-embed-text

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup (Detailed)

```bash
cd frontend

# Install dependencies
npm install

# Create .env file (optional, for custom API URL)
echo "REACT_APP_API_URL=http://localhost:8000/api/v1" > .env

# Start development server
npm start

# For production build
npm run build
```

## Docker Setup

### Option 1: Using Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# After first start, pull Ollama models
docker exec -it ollama ollama pull llama2
docker exec -it ollama ollama pull nomic-embed-text
```

Services will be available at:
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- Ollama: `http://localhost:11434`

### Option 2: Individual Docker Containers

#### Backend

```bash
cd backend
docker build -t qa-testcase-backend .
docker run -p 8000:8000 \
  -e OLLAMA_BASE_URL=http://host.docker.internal:11434 \
  -v $(pwd)/data:/app/data \
  qa-testcase-backend
```

#### Frontend

```bash
cd frontend
docker build -t qa-testcase-frontend .
docker run -p 3000:3000 qa-testcase-frontend
```

## Configuration

### Environment Variables

Create `.env` file in the backend directory:

```env
# Application
APP_NAME=QA Test Case Generator
DEBUG=true

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
EMBEDDING_MODEL=nomic-embed-text

# ChromaDB
CHROMADB_PATH=./data/chromadb

# RAG Settings
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RETRIEVAL=5

# File Upload
MAX_UPLOAD_SIZE=52428800  # 50MB

# Figma (optional)
FIGMA_ACCESS_TOKEN=your_token_here
```

### Ollama Models

You can use different models based on your requirements:

**Text Generation:**
- `llama2` (Default, 7B)
- `llama2:13b` (Better quality, slower)
- `mistral` (Fast, good quality)
- `codellama` (For technical docs)

**Embeddings:**
- `nomic-embed-text` (Default, recommended)
- `all-minilm` (Faster, less accurate)

To change models:
```bash
# Pull new model
ollama pull mistral

# Update .env
OLLAMA_MODEL=mistral
```

## Usage Examples

### 1. Generate from Text

```python
import requests

response = requests.post('http://localhost:8000/api/v1/generate', json={
    "input_type": "text",
    "content": """
    User Login Feature:
    - Users can login with email and password
    - Password must be at least 8 characters
    - Account locks after 3 failed attempts
    - Supports "Remember me" functionality
    """
})

print(response.json())
```

### 2. Generate from PDF

```bash
# First upload the PDF
curl -X POST http://localhost:8000/api/v1/upload \
  -F "file=@requirements.pdf" \
  -F "input_type=pdf"

# Response will include session_id
# Use session_id to generate test cases
curl -X POST http://localhost:8000/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "input_type": "pdf",
    "session_id": "your-session-id-here"
  }'
```

### 3. Generate from URL

```bash
curl -X POST http://localhost:8000/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "input_type": "url",
    "content": "https://example.com/api-docs"
  }'
```

### 4. Export Test Cases

```bash
curl -X POST http://localhost:8000/api/v1/export \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your-session-id",
    "format": "excel",
    "include_metadata": true
  }'
```

## Troubleshooting

### Ollama Connection Issues

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If not running, start it
ollama serve

# Check if models are pulled
ollama list

# Re-pull models if needed
ollama pull llama2
ollama pull nomic-embed-text
```

### Port Already in Use

```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
uvicorn app.main:app --port 8001
```

### ChromaDB Issues

```bash
# Clear ChromaDB database
rm -rf backend/data/chromadb/*

# Restart backend server
```

### Memory Issues

If Ollama runs out of memory:

```bash
# Use smaller model
ollama pull llama2:7b-chat-q4_0

# Update .env
OLLAMA_MODEL=llama2:7b-chat-q4_0
```

### Python Dependencies

```bash
# If installation fails, try:
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt --no-cache-dir

# For M1/M2 Macs
arch -arm64 pip install -r requirements.txt
```

### OCR Not Working

```bash
# Install tesseract
brew install tesseract

# Set path in .env
TESSERACT_CMD=/usr/local/bin/tesseract

# Verify installation
tesseract --version
```

## Performance Optimization

### 1. Use Quantized Models

```bash
# Pull quantized version (faster, less memory)
ollama pull llama2:7b-chat-q4_0
```

### 2. Adjust Chunk Sizes

In `.env`:
```env
CHUNK_SIZE=500  # Smaller chunks = faster processing
TOP_K_RETRIEVAL=3  # Fewer retrievals = faster
```

### 3. Enable Caching

ChromaDB caches embeddings automatically. For best performance:
- Don't delete ChromaDB data between sessions
- Reuse session IDs when possible

## Production Deployment

### 1. Using Docker Compose

```bash
# Build for production
docker-compose -f docker-compose.prod.yml up -d

# With nginx reverse proxy
# See docker-compose.prod.yml for full setup
```

### 2. Environment Setup

```env
DEBUG=false
LOG_LEVEL=WARNING
ALLOWED_ORIGINS=https://yourdomain.com
```

### 3. Security Considerations

- Use HTTPS in production
- Set up proper CORS origins
- Implement rate limiting
- Add authentication if needed
- Regularly update dependencies

## Support

For issues:
1. Check logs: `backend/logs/app.log`
2. Verify Ollama: `curl http://localhost:11434/api/tags`
3. Test API: `http://localhost:8000/api/docs`
4. Create GitHub issue with error details

## Next Steps

1. Customize test case templates in `backend/app/agents/test_generator.py`
2. Add custom features or validations
3. Integrate with your CI/CD pipeline
4. Connect to test management tools (Jira, TestRail)

---

**Happy Testing! 🧪**
