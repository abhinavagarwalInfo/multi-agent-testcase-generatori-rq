# QA Test Case Generator - Complete Setup & Execution Guide

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Quick Start (Local Mac Only)](#quick-start-local-mac-only)
3. [Network Access Setup](#network-access-setup-mac--windows)
4. [Complete Execution Steps](#complete-execution-steps)
5. [Network Files Configuration](#network-files-configuration)
6. [Usage Examples](#usage-examples)
7. [Troubleshooting](#troubleshooting)
8. [Production Deployment](#production-deployment)

## Prerequisites

### System Requirements

**Minimum**:
- macOS (for Ollama)
- 16GB RAM
- 50GB free disk space
- Network connection

**Recommended**:
- macOS with Apple Silicon (M1/M2)
- 32GB RAM
- 100GB free disk space
- Wired network connection

### Required Software

#### 1. Python 3.9+
```bash
python3 --version  # Should be 3.9 or higher
```

**Install if needed**:
```bash
brew install python@3.9
```

#### 2. Node.js 16+
```bash
node --version  # Should be 16 or higher
npm --version
```

**Install if needed**:
```bash
brew install node
```

#### 3. Ollama
```bash
# Install
brew install ollama

# Or download from https://ollama.ai
```

#### 4. Redis
```bash
# Install
brew install redis

# Verify
redis-cli --version
```

#### 5. Tesseract OCR (Optional)
```bash
# For image processing
brew install tesseract
```

## Quick Start (Local Mac Only)

**Use this section if you ONLY need it on Mac!**

### 1. Clone Repository

```bash
git clone <repository-url>
cd qa-testcase-generator
```

### 2. Setup Ollama

```bash
# Pull models (one-time, ~10 minutes)
ollama pull llama2
ollama pull nomic-embed-text

# Verify
ollama list
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies (~5 minutes)
pip install -r requirements.txt

# Create directories
mkdir -p data/chromadb data/uploads data/exports logs

# Start backend (Terminal 2)
uvicorn app.main:app --reload
```

### 4. Frontend Setup

```bash
# New terminal
cd frontend

# Install dependencies (~3 minutes)
npm install

# Start frontend (Terminal 4)
npm start
```

### 5. Redis & Worker

```bash
# Terminal 5: Redis
redis-server

# Terminal 3: Worker
cd backend
source venv/bin/activate
python -m app.worker
```

### 6. Start Ollama

```bash
# Terminal 1
ollama serve
```

**Access**: `http://localhost:3000`

---

## Network Access Setup (Mac + Windows)

**Use this section if you want to access from Windows or other devices!**

### Why Network Setup?

- ✅ Access from Windows machines
- ✅ Access from tablets/phones
- ✅ Multiple users on same network
- ✅ Team collaboration

### 🌐 Complete Network Configuration

#### Step 1: Find Your Mac's IP Address (30 seconds)

```bash
# Get Mac IP
ifconfig | grep "inet " | grep -v 127.0.0.1 | awk '{print $2}'
```

**Example output**: `192.168.1.100`

**Write this down! You'll need it multiple times.**

#### Step 2: Create Frontend Environment File (1 minute)

```bash
cd frontend

# Replace 192.168.1.100 with YOUR Mac's IP!
echo "REACT_APP_API_URL=http://192.168.1.100:8000/api/v1" > .env

# Verify
cat .env
```

**Should show**:
```
REACT_APP_API_URL=http://192.168.1.100:8000/api/v1
```

#### Step 3: Create/Update apiConfig.js (2 minutes)

**Create file**: `frontend/src/services/apiConfig.js`

```javascript
/**
 * API Configuration - Handles network access
 * Converts relative URLs to absolute with correct IP and port
 */

class ApiConfig {
  constructor() {
    this.apiBaseUrl = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';
    this.baseDomain = this.apiBaseUrl.replace('/api/v1', '');
    
    const urlMatch = this.apiBaseUrl.match(/:(\d+)/);
    this.backendPort = urlMatch ? urlMatch[1] : '8000';
    
    console.log('🌐 API Configuration:');
    console.log('   API Base URL:', this.apiBaseUrl);
    console.log('   Base Domain:', this.baseDomain);
    console.log('   Backend Port:', this.backendPort);
  }

  getApiBaseUrl() {
    return this.apiBaseUrl;
  }

  getBaseDomain() {
    return this.baseDomain;
  }

  fixDownloadUrl(url) {
    if (!url) return url;

    let fixedUrl = url;

    // Fix 1: Convert relative URL to absolute
    if (url.startsWith('/')) {
      fixedUrl = this.baseDomain + url;
      console.log('🔧 Fixed relative URL:', { original: url, fixed: fixedUrl });
      return fixedUrl;
    }

    // Fix 2: Replace localhost with configured domain
    const localhostPattern = /http:\/\/localhost:\d+/g;
    if (localhostPattern.test(fixedUrl)) {
      fixedUrl = fixedUrl.replace(localhostPattern, this.baseDomain);
      console.log('🔧 Fixed localhost:', { original: url, fixed: fixedUrl });
      return fixedUrl;
    }

    // Fix 3: Replace wrong port with backend port
    const portPattern = /http:\/\/([^:]+):(\d+)/;
    const match = fixedUrl.match(portPattern);
    
    if (match) {
      const currentPort = match[2];
      if (currentPort !== this.backendPort) {
        const host = match[1];
        fixedUrl = fixedUrl.replace(
          `http://${host}:${currentPort}`,
          `http://${host}:${this.backendPort}`
        );
        console.log('🔧 Fixed port:', { 
          original: url, 
          wrongPort: currentPort, 
          correctPort: this.backendPort,
          fixed: fixedUrl 
        });
      }
    }

    return fixedUrl;
  }

  downloadFile(url) {
    const fixedUrl = this.fixDownloadUrl(url);
    if (!fixedUrl) {
      console.error('Cannot download: Invalid URL');
      return;
    }
    console.log('📥 Opening download:', fixedUrl);
    window.open(fixedUrl, '_blank');
  }
}

const apiConfig = new ApiConfig();
export default apiConfig;
export { ApiConfig };
```

#### Step 4: Create/Update api.js (3 minutes)

**Create file**: `frontend/src/services/api.js`

```javascript
/**
 * API Service - All API calls go through here
 * Uses POST for exports (not GET!)
 * Automatically fixes download URLs
 */

import axios from 'axios';
import apiConfig from './apiConfig';

const API_BASE_URL = apiConfig.getApiBaseUrl();

console.log('🚀 API Service initialized with base URL:', API_BASE_URL);

const apiService = {
  uploadFile: async (file, inputType) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('input_type', inputType);
    
    const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  },

  uploadMultipleFiles: async (files) => {
    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });
    
    const response = await axios.post(`${API_BASE_URL}/upload-multiple`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  },

  generateTestCases: async (data) => {
    const response = await axios.post(`${API_BASE_URL}/generate`, data);
    return response.data;
  },

  getJobStatus: async (jobId) => {
    const response = await axios.get(`${API_BASE_URL}/job/${jobId}`);
    return response.data;
  },

  // IMPORTANT: Backend uses POST (not GET) for exports!
  exportTestCases: async (sessionId, format, includeMetadata = true) => {
    try {
      console.log(`📊 Exporting ${format} for session ${sessionId}`);
      
      // POST request with body
      const response = await axios.post(`${API_BASE_URL}/export`, {
        session_id: sessionId,
        format: format,
        include_metadata: includeMetadata
      });
      
      console.log('Export response:', response.data);
      
      // Fix download URL before returning
      if (response.data.download_url) {
        response.data.download_url = apiConfig.fixDownloadUrl(response.data.download_url);
        console.log('Fixed download URL:', response.data.download_url);
      }
      
      return response.data;
    } catch (error) {
      console.error('Export failed:', error.response?.data || error.message);
      throw error;
    }
  },

  exportBDDFeatures: async (sessionId) => {
    try {
      console.log(`🥒 Exporting BDD features for session ${sessionId}`);
      
      const response = await axios.post(`${API_BASE_URL}/export/bdd`, {
        session_id: sessionId
      });
      
      if (response.data.download_url) {
        response.data.download_url = apiConfig.fixDownloadUrl(response.data.download_url);
      }
      
      return response.data;
    } catch (error) {
      console.error('BDD export failed:', error.response?.data || error.message);
      throw error;
    }
  },

  exportStepDefinitions: async (sessionId) => {
    try {
      console.log(`☕ Exporting step definitions for session ${sessionId}`);
      
      const response = await axios.post(`${API_BASE_URL}/export/step-definitions`, {
        session_id: sessionId
      });
      
      if (response.data.download_url) {
        response.data.download_url = apiConfig.fixDownloadUrl(response.data.download_url);
      }
      
      return response.data;
    } catch (error) {
      console.error('Step definitions export failed:', error.response?.data || error.message);
      throw error;
    }
  },

  downloadFile: (url) => {
    apiConfig.downloadFile(url);
  }
};

export default apiService;
```

#### Step 5: Update Backend CORS (1 minute)

**Edit**: `backend/app/main.py`

**Find CORS middleware** (around line 20-40):

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # OLD
    ...
)
```

**Replace with**:

```python
import socket

# Get local IP
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

local_ip = get_local_ip()
print(f"🌐 Local IP: {local_ip}")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print(f"🔓 CORS: Allowing all origins (development mode)")
```

#### Step 6: Update Backend .env (Optional)

**File**: `backend/.env`

```env
# Network configuration
HOST=0.0.0.0  # Listen on all interfaces
PORT=8000
DEBUG=true

# Your other settings...
OLLAMA_MODEL=llama2
```

### 🔧 File Structure Check

After network setup, you should have:

```
frontend/
├── .env                              ← Created (has Mac IP)
├── src/
│   ├── services/
│   │   ├── apiConfig.js             ← Created (URL fixing)
│   │   └── api.js                   ← Created (POST exports)
│   └── components/
│       └── ExportPanel.js           ← No changes needed
```

---

## Complete Execution Steps

### Terminal Layout

You need **5 terminals** open simultaneously:

```
┌─────────────┬─────────────┬─────────────┐
│ Terminal 1  │ Terminal 2  │ Terminal 3  │
│   Ollama    │   Backend   │   Worker    │
│             │             │             │
├─────────────┴─────────────┴─────────────┤
│ Terminal 4          │ Terminal 5        │
│  Frontend           │  Redis            │
│                     │                   │
└─────────────────────┴───────────────────┘
```

### Terminal 1: Start Ollama

```bash
# Start Ollama server
ollama serve

# Expected output:
# time=2026-02-16T12:00:00.000Z level=INFO msg="Ollama starting"
# time=2026-02-16T12:00:00.000Z level=INFO msg="Listening on [::]:11434"
```

**✅ Leave this terminal running!**

### Terminal 2: Start Backend

```bash
cd backend
source venv/bin/activate

# For LOCAL Mac only:
uvicorn app.main:app --reload

# For NETWORK access (Mac + Windows):
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected output**:
```
🌐 Local IP: 192.168.1.100
🔓 CORS: Allowing all origins
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**✅ Backend running at**: 
- Mac: `http://localhost:8000`
- Network: `http://192.168.1.100:8000`
- API docs: `http://localhost:8000/docs`

### Terminal 3: Start RQ Worker

```bash
cd backend
source venv/bin/activate

# For macOS (M1/M2) - prevents fork error
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES

# Start worker
python -m app.worker
```

**Expected output**:
```
Worker started: default on rq-worker-mac.local
Listening on default...
```

**✅ Leave running - processes queue jobs!**

**Multiple workers** (optional, for more capacity):
```bash
# Terminal 6
python -m app.worker

# Terminal 7
python -m app.worker
```

### Terminal 4: Start Frontend

```bash
cd frontend
npm start
```

**Expected output**:
```
Compiled successfully!

You can now view qa-testcase-generator in the browser.

  Local:            http://localhost:3000
  On Your Network:  http://192.168.1.100:3000

webpack compiled with 0 warnings
```

**✅ Frontend running at**:
- Mac: `http://localhost:3000`
- Network: `http://192.168.1.100:3000`

### Terminal 5: Start Redis

```bash
# Option 1: Direct
redis-server

# Option 2: Via Homebrew (runs in background)
brew services start redis

# Verify running
redis-cli ping
# Should respond: PONG
```

**Expected output**:
```
Ready to accept connections on port 6379
```

---

## Network Files Configuration

### Essential Files for Network Access

You must have these 3 files correctly configured:

#### 1. frontend/.env

```env
REACT_APP_API_URL=http://192.168.1.100:8000/api/v1
```

**Verify**:
```bash
cat frontend/.env
# Should show your Mac's IP
```

#### 2. frontend/src/services/apiConfig.js

**Purpose**: Fixes URLs (relative → absolute, localhost → IP, port 3000 → 8000)

**Verify**:
```bash
grep "fixDownloadUrl" frontend/src/services/apiConfig.js
# Should show the function exists
```

#### 3. frontend/src/services/api.js

**Purpose**: Makes API calls (POST for exports, not GET)

**Verify**:
```bash
grep "import apiConfig" frontend/src/services/api.js
# Should show: import apiConfig from './apiConfig';

grep "axios.post.*export" frontend/src/services/api.js
# Should show POST requests (not GET)
```

### Verification Checklist

```bash
# Run all checks
echo "=== File Checks ==="

echo "1. .env file:"
test -f frontend/.env && echo "✅ Exists" || echo "❌ Missing"
cat frontend/.env

echo "2. apiConfig.js:"
test -f frontend/src/services/apiConfig.js && echo "✅ Exists" || echo "❌ Missing"

echo "3. api.js:"
test -f frontend/src/services/api.js && echo "✅ Exists" || echo "❌ Missing"

echo "4. Backend CORS:"
grep -A5 "CORSMiddleware" backend/app/main.py | head -10
```

---

## Usage Examples

### 1. Access from Mac

1. Open browser: `http://localhost:3000`
2. Upload file or enter text
3. Click "Generate Test Cases"
4. Wait 15-30 minutes
5. Export as needed

### 2. Access from Windows

1. **Find Mac IP**: Ask Mac user or check network settings
2. **Open browser**: `http://192.168.1.100:3000` (use actual Mac IP)
3. **Use normally**: All features work!
4. **Exports work**: Files download to Windows machine ✅

### 3. Generate Test Cases

```bash
# Via API (from any machine)
curl -X POST http://192.168.1.100:8000/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "input_type": "text",
    "content": "User can login with email and password",
    "test_cases_per_feature": 3
  }'

# Response
{
  "status": "queued",
  "job_id": "abc-123",
  "session_id": "xyz-789"
}
```

### 4. Check Job Status

```bash
curl http://192.168.1.100:8000/api/v1/job/abc-123

# Response while running
{
  "status": "started",
  "progress": 45,
  "current_step": "Generating test cases..."
}

# Response when done
{
  "status": "finished",
  "result": {
    "test_cases": [...],
    "total_count": 120
  }
}
```

### 5. Export Test Cases

All exports use POST (not GET!):

```bash
# Excel
curl -X POST http://192.168.1.100:8000/api/v1/export \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "xyz-789",
    "format": "excel",
    "include_metadata": true
  }'

# BDD
curl -X POST http://192.168.1.100:8000/api/v1/export/bdd \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "xyz-789"
  }'

# Step Definitions
curl -X POST http://192.168.1.100:8000/api/v1/export/step-definitions \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "xyz-789"
  }'
```

---

## Troubleshooting

### Issue 1: Ollama Connection Failed

**Symptom**:
```
Connection error: Cannot connect to Ollama at http://localhost:11434
```

**Diagnosis**:
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Should return JSON with model list
```

**Fix**:
```bash
# Start Ollama
ollama serve

# In another terminal, verify models
ollama list

# Re-pull if needed
ollama pull llama2
ollama pull nomic-embed-text
```

### Issue 2: Redis Connection Error

**Symptom**:
```
redis.exceptions.ConnectionError: Error connecting to Redis
```

**Diagnosis**:
```bash
# Check Redis
redis-cli ping
# Should respond: PONG
```

**Fix**:
```bash
# Start Redis
redis-server

# Or via Homebrew
brew services start redis
```

### Issue 3: Worker Fork Error (macOS)

**Symptom**:
```
objc[xxxxx]: +[__NSCFConstantString initialize] may have been in progress...
```

**Fix**:
```bash
# Set environment variable before starting worker
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
python -m app.worker
```

**Permanent fix** (add to `~/.zshrc` or `~/.bash_profile`):
```bash
echo 'export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES' >> ~/.zshrc
source ~/.zshrc
```

### Issue 4: ERR_CONNECTION_REFUSED (Windows)

**Symptom**: Windows browser can't connect to `http://192.168.1.100:3000`

**Diagnosis**:
```bash
# On Mac, check if backend is listening on 0.0.0.0
lsof -i :8000
# Should show: *:8000 (LISTEN)

# Check Mac firewall
# System Preferences → Security & Privacy → Firewall
```

**Fix**:
```bash
# 1. Restart backend with network binding
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 2. Disable Mac firewall (temporarily for testing)
# Or add Python to allowed apps

# 3. Verify Mac IP hasn't changed
ifconfig | grep "inet " | grep -v 127.0.0.1
```

### Issue 5: Exports Don't Download (Network)

**Symptom**: Export button works, but file doesn't download

**Diagnosis**:
```bash
# Check if files required for network access exist
ls -la frontend/.env
ls -la frontend/src/services/apiConfig.js
ls -la frontend/src/services/api.js

# Check browser console (F12)
# Look for: "🔧 Fixed relative URL" or "🔧 Fixed port"
```

**Fix**:
```bash
# 1. Verify .env has Mac IP
cat frontend/.env
# Should show: REACT_APP_API_URL=http://YOUR_MAC_IP:8000/api/v1

# 2. Verify apiConfig.js exists and has fixDownloadUrl function
grep -A5 "fixDownloadUrl" frontend/src/services/apiConfig.js

# 3. Verify api.js imports apiConfig
grep "import apiConfig" frontend/src/services/api.js

# 4. Clear cache and restart
cd frontend
rm -rf node_modules/.cache
npm start

# 5. Hard refresh browser on Windows
# Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)
```

### Issue 6: 404 Not Found on Export

**Symptom**:
```
POST /api/v1/export/xyz/excel 404 Not Found
```

**Diagnosis**: Your backend uses POST /api/v1/export (with body), not GET with URL params

**Fix**: Make sure `api.js` uses POST:

```javascript
// Correct:
exportTestCases: async (sessionId, format) => {
  const response = await axios.post(`${API_BASE_URL}/export`, {
    session_id: sessionId,
    format: format
  });
  return response.data;
}

// Wrong:
const response = await axios.get(`${API_BASE_URL}/export/${sessionId}/${format}`);
```

### Issue 7: URL Shows Port 3000 Instead of 8000

**Symptom**: Download URL opens as `http://IP:3000/download/...` instead of `:8000`

**Diagnosis**: apiConfig.js not fixing port correctly

**Fix**:
```bash
# 1. Verify apiConfig_FINAL.js is in place
grep "backendPort" frontend/src/services/apiConfig.js
# Should show code about backendPort

# 2. If not, replace file
cp apiConfig_FINAL.js frontend/src/services/apiConfig.js

# 3. Clear cache thoroughly
rm -rf frontend/node_modules/.cache
rm -rf frontend/.cache

# 4. Restart
cd frontend
npm start

# 5. Check browser console for:
# "🌐 API Configuration: ... Backend Port: 8000"
# "🔧 Fixed port: { wrongPort: '3000', correctPort: '8000' }"
```

### Issue 8: Browser Console Shows Extension Errors

**Symptom**:
```
contentScript.js:139 TypeError...
A listener indicated an asynchronous response...
```

**Fix**: **IGNORE THESE!** They're from browser extensions (Grammarly, etc.), not your app.

**Focus on**: 
- Network tab (F12 → Network) showing Status 200
- Files actually downloading
- Mac Terminal 2 showing logs

### Issue 9: Slow Generation (30+ minutes)

**Diagnosis**: Check worker and Ollama performance

**Optimize**:
```bash
# 1. Use quantized model (faster)
ollama pull llama2:7b-chat-q4_0

# Update backend/.env
OLLAMA_MODEL=llama2:7b-chat-q4_0

# 2. Add more workers
# Terminal 6, 7, 8...
python -m app.worker

# 3. Reduce chunk size (backend/.env)
CHUNK_SIZE=500
TOP_K_RETRIEVAL=3
```

### Issue 10: Port Already in Use

**Symptom**:
```
ERROR: Address already in use
```

**Fix**:
```bash
# Kill process on port
lsof -ti:8000 | xargs kill -9  # Backend
lsof -ti:3000 | xargs kill -9  # Frontend

# Or use different ports
uvicorn app.main:app --port 8001
npm start -- --port 3001
```

---

## Production Deployment

### Docker Compose Setup

**File**: `docker-compose.yml`

```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    volumes:
      - ollama_data:/root/.ollama
    ports:
      - "11434:11434"

  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  backend:
    build: ./backend
    environment:
      - OLLAMA_BASE_URL=http://ollama:11434
      - REDIS_HOST=redis
      - HOST=0.0.0.0
    ports:
      - "8000:8000"
    depends_on:
      - ollama
      - redis
    volumes:
      - ./backend/data:/app/data

  worker:
    build: ./backend
    command: python -m app.worker
    environment:
      - OLLAMA_BASE_URL=http://ollama:11434
      - REDIS_HOST=redis
    depends_on:
      - redis
      - ollama
    volumes:
      - ./backend/data:/app/data

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_API_URL=http://localhost:8000/api/v1

volumes:
  ollama_data:
  redis_data:
```

**Start**:
```bash
# Build and start
docker-compose up -d

# Pull Ollama models
docker exec -it ollama ollama pull llama2
docker exec -it ollama ollama pull nomic-embed-text

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Environment-Specific Settings

**Development** (`.env`):
```env
DEBUG=true
CORS_ORIGINS=*
HOST=0.0.0.0
```

**Production** (`.env.production`):
```env
DEBUG=false
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=WARNING
```

---

## Performance Tips

### 1. Multiple Workers (Parallel Processing)

```bash
# Add more workers for higher throughput
# Terminal 3
python -m app.worker

# Terminal 6
python -m app.worker

# Terminal 7
python -m app.worker
```

**Capacity**: 1 worker = 2-3 jobs/hour, 10 workers = 20-30 jobs/hour

### 2. Use Faster Models

```bash
# Quantized models (4-bit, faster)
ollama pull llama2:7b-chat-q4_0
```

**Update** `backend/.env`:
```env
OLLAMA_MODEL=llama2:7b-chat-q4_0
```

### 3. Optimize RAG Settings

**Edit** `backend/.env`:
```env
CHUNK_SIZE=500         # Smaller chunks = faster
CHUNK_OVERLAP=100      # Less overlap = faster
TOP_K_RETRIEVAL=3      # Fewer chunks = faster
```

### 4. GPU Acceleration (if available)

```bash
# Use GPU-enabled Ollama
# Automatic on M1/M2 Macs

# For external GPU
ollama run llama2 --gpu 0
```

---

## Maintenance

### Daily Cleanup

```bash
# Clear old uploads (optional)
rm -rf backend/data/uploads/*

# Clear old exports (keep last 7 days)
find backend/data/exports -mtime +7 -delete

# Clear Redis queue (if needed)
redis-cli FLUSHDB
```

### Monitor Queue

```bash
# Install RQ dashboard
pip install rq-dashboard

# Run dashboard
rq-dashboard

# Access at: http://localhost:9181
```

### Check Logs

```bash
# Backend logs
tail -f backend/logs/app.log

# Worker logs
# Check Terminal 3 output

# Redis logs
redis-cli INFO
```

---

## Quick Reference

### Essential Commands

```bash
# Start everything (5 terminals)
ollama serve                           # T1
uvicorn app.main:app --reload --host 0.0.0.0  # T2
python -m app.worker                   # T3
npm start                              # T4
redis-server                           # T5

# Stop everything
# Ctrl+C in each terminal

# Check health
curl http://localhost:8000/api/v1/health
curl http://localhost:11434/api/tags
redis-cli ping
```

### URLs

- **Frontend (Mac)**: http://localhost:3000
- **Frontend (Network)**: http://YOUR_MAC_IP:3000
- **Backend API**: http://localhost:8000 or http://YOUR_MAC_IP:8000
- **API Docs**: http://localhost:8000/docs
- **RQ Dashboard**: http://localhost:9181

### File Locations

- **Uploads**: `backend/data/uploads/`
- **Exports**: `backend/data/exports/`
- **ChromaDB**: `backend/data/chromadb/`
- **Logs**: `backend/logs/`

---

## Support

**Issues?**
1. Check [Troubleshooting](#troubleshooting) section
2. Verify all 5 terminals are running
3. Check logs in Terminal 2 and 3
4. Test API health: `http://localhost:8000/api/v1/health`

**Need Help?**
- GitHub Issues
- Documentation: See `README.md`, `ARCHITECTURE.md`

---

**Happy Testing! 🧪**

**Version**: 2.0 (Network-Enabled)
**Last Updated**: February 2026
