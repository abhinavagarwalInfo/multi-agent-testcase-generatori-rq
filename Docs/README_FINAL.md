# QA Test Case Generator

**AI-Powered Multi-Agent Test Case Generation System with Network Access**

Generate comprehensive test cases from requirements documents using local AI models. Works on Mac, Windows, and across your network!

## ✨ Features

- 🤖 **Multi-Agent AI System**: 7 specialized agents working together
- 📄 **Multiple Input Formats**: PDF, DOCX, Images (OCR), URLs, Text, Figma designs
- 🧠 **RAG-Powered**: Context-aware generation using ChromaDB vector database
- 🎯 **Intelligent Test Coverage**: Positive, negative, and corner case scenarios
- 📊 **Multiple Export Formats**: Excel, CSV, BDD/Gherkin, Java Step Definitions
- 🌐 **Network Access**: Works from any machine on your network
- ⚡ **Queue-Based Processing**: Handles unlimited concurrent users
- 🔒 **100% Private**: All processing happens locally (Ollama)
- 📈 **Scalable**: Generates 100-200+ test cases per request

## 🚀 Quick Start

### Prerequisites

- **Mac** with 16GB+ RAM (32GB recommended)
- **Python 3.9+**
- **Node.js 16+**
- **Redis** (for queue system)
- **Ollama** (for local AI)

### Installation (15 Minutes)

```bash
# 1. Clone repository
git clone <repository-url>
cd qa-testcase-generator

# 2. Install Ollama
brew install ollama

# 3. Pull AI models
ollama pull llama2
ollama pull nomic-embed-text

# 4. Install Redis
brew install redis

# 5. Setup backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 6. Setup frontend
cd ../frontend
npm install

# 7. Configure network access (see below)
```

## 🌐 Network Access Setup

### For Local Mac Use Only

**Skip this section if you only use on Mac!**

### For Network Access (Mac + Windows/Other Machines)

#### Step 1: Get Your Mac's IP Address

```bash
ifconfig | grep "inet " | grep -v 127.0.0.1 | awk '{print $2}'
```

Example output: `192.168.1.100`

#### Step 2: Create Frontend Environment File

```bash
cd frontend

# Replace 192.168.1.100 with YOUR Mac's IP!
echo "REACT_APP_API_URL=http://192.168.1.100:8000/api/v1" > .env

# Verify
cat .env
```

#### Step 3: Update Backend CORS

Edit `backend/app/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🎯 Execution

### Terminal Layout

You'll need **5 terminals**:

```
Terminal 1: Ollama
Terminal 2: Backend API
Terminal 3: RQ Worker
Terminal 4: Frontend
Terminal 5: Redis Server
```

### Terminal 1: Start Ollama

```bash
ollama serve
```

**Leave this running!**

### Terminal 2: Start Backend

```bash
cd backend
source venv/bin/activate

# For Mac-only use:
uvicorn app.main:app --reload

# For network access:
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Backend running at:** `http://localhost:8000` (or `http://YOUR_IP:8000`)

### Terminal 3: Start RQ Worker

```bash
cd backend
source venv/bin/activate

# For Mac
python -m app.worker

# For macOS (if you get fork errors):
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
python -m app.worker
```

### Terminal 4: Start Frontend

```bash
cd frontend
npm start
```

**Frontend running at:** `http://localhost:3000`

### Terminal 5: Start Redis

```bash
redis-server
```

**Or if installed via Homebrew:**
```bash
brew services start redis
```

## 🌍 Accessing from Other Machines

### From Windows or Other Devices on Same Network:

1. **Find your Mac's IP** (e.g., `192.168.1.100`)
2. **Open browser** on Windows
3. **Navigate to:** `http://192.168.1.100:3000`
4. **Use normally!** All features work including exports

## 📊 Usage

### 1. Generate Test Cases

1. **Upload File** or **Enter Text**
   - Supported: PDF, DOCX, Images, URLs, Text
   - Max size: 50MB

2. **Configure Generation**
   - Test cases per feature: 3-5 (recommended)
   - Total: 100-200+ test cases

3. **Click "Generate Test Cases"**
   - Processing time: 15-30 minutes
   - Status updates every 5 seconds
   - Can close browser - job continues!

4. **View Results**
   - Test cases appear in UI
   - Organized by feature
   - Includes priority, steps, data

### 2. Export Test Cases

**Four Export Formats:**

#### Excel (.xlsx)
- Multiple sheets (Test Cases, Summary, Metadata)
- Conditional formatting
- Professional layout

#### CSV (.csv)
- Simple comma-separated
- Easy to import elsewhere

#### BDD/Gherkin Features (.zip)
- Cucumber-compatible .feature files
- Given-When-Then format
- Tagged scenarios

#### Java Step Definitions (.zip)
- Cucumber step definition stubs
- Ready for implementation
- Organized by feature

**All exports work from Mac AND Windows!** ✅

## 🏗️ System Architecture

### Multi-Agent System (7 Agents)

```
Orchestrator
    ↓
Document Processor → Context Analyzer (RAG)
    ↓                       ↓
Test Generator ← Retrieves Context
    ↓
Validator
    ↓
Export Agent
```

### Technology Stack

- **Frontend**: React 18, Axios, Modern UI
- **Backend**: FastAPI, Python 3.9+
- **Queue**: Redis + RQ (Python-RQ)
- **AI**: Ollama (llama2, nomic-embed-text)
- **Vector DB**: ChromaDB (768-dim embeddings)
- **Export**: openpyxl, pandas, Jinja2

### RAG (Retrieval-Augmented Generation)

```
Document → Chunks (1000 chars) → Embeddings (768-dim) 
    ↓
ChromaDB Vector Store
    ↓
Semantic Search (top-5 chunks) → Context for Generation
```

## 📈 System Capacity

### Current Setup (M2 Pro 32GB)

- **Test Cases per Request**: 100-200
- **Processing Time**: 15-30 minutes
- **Concurrent Users**: Unlimited (queue-based)
- **Document Size**: 500+ pages
- **Daily Capacity**: 2,000-3,000 test cases (single worker)

### Scalability Options

**Standard** (50-100 cases):
- Single worker
- 5-10 minutes
- 1-5 concurrent users

**Enhanced** (100-200 cases) ← **Current**:
- Single worker
- 15-30 minutes
- 5-10 concurrent users

**Maximum** (200-500 cases):
- Multiple workers
- 30-60 minutes
- 10-20 concurrent users

**Enterprise** (1000+ cases):
- Worker pool
- Kubernetes
- GPU acceleration
- 50+ concurrent users

## 🔧 Configuration

### Environment Variables

**Backend** (`backend/.env`):

```env
# Ollama
OLLAMA_MODEL=llama2
OLLAMA_BASE_URL=http://localhost:11434
EMBEDDING_MODEL=nomic-embed-text

# RAG Settings
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RETRIEVAL=5

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Network (for remote access)
HOST=0.0.0.0  # Listen on all interfaces
PORT=8000
```

**Frontend** (`frontend/.env`):

```env
# For local Mac only:
# (Leave empty or don't create .env)

# For network access:
REACT_APP_API_URL=http://YOUR_MAC_IP:8000/api/v1
```

## 🐛 Troubleshooting

### Issue 1: Ollama Connection Failed

```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# If not, start it
ollama serve

# Verify models
ollama list

# Re-pull if needed
ollama pull llama2
ollama pull nomic-embed-text
```

### Issue 2: Redis Connection Error

```bash
# Check Redis is running
redis-cli ping
# Should respond: PONG

# If not running
redis-server
# Or
brew services start redis
```

### Issue 3: Worker Fork Error (macOS)

```bash
# Set environment variable before starting worker
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
python -m app.worker
```

### Issue 4: Exports Don't Download (Network)

**Symptom**: Export button works but file doesn't download

**Fix**: Make sure you have all 3 files correctly placed:

1. **frontend/.env** with Mac's IP
2. **frontend/src/services/apiConfig.js** (apiConfig_FINAL.js)
3. **frontend/src/services/api.js** (api_CORRECTED.js)

**Verify**:
```bash
# Check .env
cat frontend/.env
# Should show: REACT_APP_API_URL=http://YOUR_IP:8000/api/v1

# Check apiConfig imports
grep "import apiConfig" frontend/src/services/api.js
# Should show the import

# Restart frontend after changes
cd frontend
rm -rf node_modules/.cache
npm start
```

### Issue 5: ERR_CONNECTION_REFUSED (Windows)

**Symptom**: Windows can't connect to Mac

**Fix**:
1. Check Mac's firewall (System Preferences → Security & Privacy → Firewall)
2. Temporarily disable or add Python to allowed apps
3. Verify Mac IP hasn't changed (DHCP)
4. Restart backend with `--host 0.0.0.0`

### Issue 6: 404 Not Found on Export

**Symptom**: 404 error when exporting

**Fix**: Your backend uses POST (not GET) for exports. Make sure `api.js` uses POST:

```javascript
// Correct (POST with body):
exportTestCases: async (sessionId, format) => {
  const response = await axios.post(`${API_BASE_URL}/export`, {
    session_id: sessionId,
    format: format
  });
  return response.data;
}
```

## 📚 API Documentation

### Generate Test Cases

```bash
POST /api/v1/generate
Content-Type: application/json

{
  "input_type": "text",
  "content": "Your requirements here",
  "test_cases_per_feature": 3
}
```

### Export Test Cases

```bash
POST /api/v1/export
Content-Type: application/json

{
  "session_id": "your-session-id",
  "format": "excel",
  "include_metadata": true
}
```

### Check Job Status

```bash
GET /api/v1/job/{job_id}
```

**Interactive API docs**: `http://localhost:8000/docs`

## 🧹 Maintenance

### Clear Old Data

```bash
# Backend cleanup script
cd backend
python scripts/cleanup.py

# Or manually
rm -rf data/uploads/*
rm -rf data/exports/*
rm -rf data/chromadb/*
```

### Redis Queue Management

```bash
# View queue dashboard
rq-dashboard

# Clear failed jobs
redis-cli FLUSHDB
```

## 🚀 Production Deployment

### Docker Deployment

```bash
# Build and start all services
docker-compose up -d

# Pull Ollama models
docker exec -it ollama ollama pull llama2
docker exec -it ollama ollama pull nomic-embed-text

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Environment-Specific Settings

**Development**:
```env
DEBUG=true
CORS_ORIGINS=*
```

**Production**:
```env
DEBUG=false
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com
HOST=0.0.0.0
PORT=8000
```

## 📊 Performance Tips

### 1. Use Quantized Models (Faster)

```bash
ollama pull llama2:7b-chat-q4_0
```

Update `.env`:
```env
OLLAMA_MODEL=llama2:7b-chat-q4_0
```

### 2. Multiple Workers

```bash
# Terminal 3
python -m app.worker

# Terminal 6 (new)
python -m app.worker

# Terminal 7 (new)
python -m app.worker
```

**Scaling**: 1 worker = 2-3 jobs/hour, 10 workers = 20-30 jobs/hour

### 3. Optimize RAG

```env
CHUNK_SIZE=500  # Smaller = faster
TOP_K_RETRIEVAL=3  # Fewer chunks = faster
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

[Your License Here]

## 🙏 Acknowledgments

- **Ollama**: Local AI models
- **ChromaDB**: Vector database
- **FastAPI**: Modern Python API framework
- **React**: Frontend framework

## 📞 Support

- **Documentation**: See `docs/` folder
- **Issues**: GitHub Issues
- **Architecture**: See `ARCHITECTURE.md`
- **Setup Details**: See `SETUP.md`

---

## 🎯 Quick Reference

### File Structure

```
qa-testcase-generator/
├── backend/
│   ├── app/
│   │   ├── agents/          # 7 AI agents
│   │   ├── services/        # Core services
│   │   ├── routers/         # API routes (if any)
│   │   ├── main.py          # FastAPI app
│   │   └── worker.py        # RQ worker
│   ├── data/
│   │   ├── chromadb/        # Vector DB
│   │   ├── uploads/         # Temporary files
│   │   └── exports/         # Generated exports
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── services/        # API service, apiConfig
│   │   └── App.js
│   ├── .env                 # Network config (create this!)
│   └── package.json
└── README.md
```

### Network Files Required

For network access, ensure these 3 files exist:

1. **frontend/.env**
   ```
   REACT_APP_API_URL=http://YOUR_MAC_IP:8000/api/v1
   ```

2. **frontend/src/services/apiConfig.js**
   - Handles URL fixing (relative → absolute)
   - Fixes port (3000 → 8000)
   - Fixes localhost → Mac IP

3. **frontend/src/services/api.js**
   - Uses POST for exports (not GET)
   - Calls apiConfig to fix URLs
   - Returns fixed download URLs

### Essential Commands

```bash
# Start everything (5 terminals):
ollama serve                           # Terminal 1
uvicorn app.main:app --reload --host 0.0.0.0  # Terminal 2
python -m app.worker                   # Terminal 3
npm start                              # Terminal 4
redis-server                           # Terminal 5

# Access:
# Mac: http://localhost:3000
# Windows: http://MAC_IP:3000
```

---

**Built with ❤️ for QA Engineers**

**Version**: 2.0 (Network-Enabled)
