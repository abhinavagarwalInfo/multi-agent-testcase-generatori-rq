# QA Test Case Generator - Architecture & Design

## System Architecture

### High-Level Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                    Client Devices                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Mac (Local)  │  │   Windows    │  │   Other      │          │
│  │ :3000        │  │   :3000      │  │   Devices    │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
└─────────┼──────────────────┼──────────────────┼──────────────────┘
          │                  │                  │
          │ Network (HTTP)   │                  │
          └──────────────────┼──────────────────┘
                             ↓
┌──────────────────────────────────────────────────────────────────┐
│                  Frontend (React) - Port 3000                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Components:                                                │ │
│  │  - Upload Interface                                         │ │
│  │  - Test Case Viewer                                         │ │
│  │  - Export Panel                                             │ │
│  │  - Queue Status Monitor                                     │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Services:                                                  │ │
│  │  - apiConfig.js (URL fixing, network handling)             │ │
│  │  - api.js (API calls, POST methods)                        │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────┬───────────────────────────────────────┘
                           │ REST API (HTTP)
                           ↓
┌──────────────────────────────────────────────────────────────────┐
│                Backend (FastAPI) - Port 8000                     │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  API Layer:                                                 │ │
│  │  - CORS Middleware (allows network access)                 │ │
│  │  - Request validation                                       │ │
│  │  - Response formatting (relative URLs)                     │ │
│  │  - File serving (FileResponse)                             │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │           Orchestrator Agent                                │ │
│  │  (Coordinates workflow & manages state)                     │ │
│  └──────────┬─────────────────────────────────────────────────┘ │
│             │                                                    │
│  ┌──────────▼────────────────────────────────────────────────┐ │
│  │  Multi-Agent System (7 Agents)                            │ │
│  │                                                             │ │
│  │  ┌────────────────┐  ┌────────────────┐                   │ │
│  │  │   Document     │  │   Context      │                   │ │
│  │  │   Processor    │─▶│   Analyzer     │                   │ │
│  │  │   Agent        │  │   (RAG)        │                   │ │
│  │  └────────────────┘  └───────┬────────┘                   │ │
│  │                              │                             │ │
│  │                              ▼                             │ │
│  │                      ┌────────────────┐                    │ │
│  │                      │   Test Case    │                    │ │
│  │                      │   Generator    │                    │ │
│  │                      │   Agent        │                    │ │
│  │                      └───────┬────────┘                    │ │
│  │                              │                             │ │
│  │                              ▼                             │ │
│  │  ┌────────────────┐  ┌────────────────┐                   │ │
│  │  │   Validator    │  │  BDD/Step Def  │                   │ │
│  │  │   Agent        │  │  Converters    │                   │ │
│  │  └───────┬────────┘  └───────┬────────┘                   │ │
│  │          │                   │                             │ │
│  │          └───────────┬───────┘                             │ │
│  │                      ▼                                     │ │
│  │              ┌────────────────┐                            │ │
│  │              │   Export       │                            │ │
│  │              │   Agent        │                            │ │
│  │              └────────────────┘                            │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────┬──────────────────┬──────────────────┬───────────────┘
           │                  │                  │
           ↓                  ↓                  ↓
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │   ChromaDB   │  │    Ollama    │  │  Redis + RQ  │
    │  (Vector DB) │  │    (LLM)     │  │   (Queue)    │
    │   Port: N/A  │  │  Port: 11434 │  │  Port: 6379  │
    └──────────────┘  └──────────────┘  └──────────────┘
```

## Network Access Architecture

### Problem: Local-Only vs Network Access

**Original Design**: Frontend calls `localhost:8000`
- ✅ Works on Mac where backend runs
- ❌ Fails on Windows/other devices

**Network-Enabled Design**: Frontend uses Mac's IP
- ✅ Works on Mac
- ✅ Works on Windows/other devices on same network

### Solution Components

#### 1. Frontend Configuration (`apiConfig.js`)

```javascript
Purpose: Centralized URL handling
Responsibilities:
  - Read backend URL from .env
  - Convert relative URLs (/api/v1/...) to absolute
  - Replace localhost with configured IP
  - Fix port mismatches (3000 → 8000)
  
Flow:
  Backend returns: '/api/v1/download/file.xlsx'
  apiConfig fixes: 'http://192.168.1.100:8000/api/v1/download/file.xlsx'
  Result: Works from any device
```

#### 2. API Service (`api.js`)

```javascript
Purpose: HTTP client with automatic URL fixing
Responsibilities:
  - Make API calls (POST for exports)
  - Call apiConfig for URL fixing
  - Handle responses
  - Return fixed download URLs
  
Features:
  - POST /api/v1/export (not GET)
  - POST body contains session_id, format
  - Automatic URL fixing via apiConfig
```

#### 3. Backend CORS Configuration

```python
Purpose: Allow cross-origin requests
Configuration:
  allow_origins = ["*"]  # Development
  allow_origins = [specific_IPs]  # Production
  
Why Needed:
  Frontend on port 3000 calls backend on port 8000
  Different ports = different origins
  CORS allows this
```

#### 4. Backend Binding

```python
Purpose: Listen on all network interfaces
Configuration:
  uvicorn app.main:app --host 0.0.0.0 --port 8000
  
Why Needed:
  Default: localhost only (127.0.0.1)
  Network: 0.0.0.0 (all interfaces)
  Allows connections from other machines
```

### URL Transformation Flow

```
┌─────────────────────────────────────────────────────────────┐
│ Step 1: Backend generates relative URL                      │
│ Backend: return {download_url: '/api/v1/download/file.xlsx'} │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 2: API service receives response                       │
│ api.js: response.data.download_url = '/api/v1/download/...' │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 3: apiConfig fixes URL                                 │
│ apiConfig.fixDownloadUrl():                                 │
│   - Detects relative URL (starts with /)                    │
│   - Prepends baseDomain: http://192.168.1.100:8000          │
│   Result: 'http://192.168.1.100:8000/api/v1/download/...'  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 4: Frontend opens fixed URL                            │
│ window.open('http://192.168.1.100:8000/api/v1/download/...') │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 5: Browser downloads from backend                      │
│ GET http://192.168.1.100:8000/api/v1/download/file.xlsx     │
│ Backend serves file via FileResponse                         │
│ File downloads to user's machine ✅                          │
└─────────────────────────────────────────────────────────────┘
```

## Queue System Architecture

### Redis + Python-RQ

```
┌─────────────────────────────────────────────────────────────┐
│                     Client Request                           │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│            FastAPI Endpoint (/api/v1/generate)               │
│  - Validates request                                         │
│  - Enqueues job to Redis                                     │
│  - Returns job_id immediately                                │
│  - Processing time: 15-30 min (doesn't block!)               │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                    Redis Queue                               │
│  - Job storage                                               │
│  - Status tracking (queued → started → finished)             │
│  - Result caching                                            │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                    RQ Worker(s)                              │
│  - Picks job from queue                                      │
│  - Executes agent workflow                                   │
│  - Updates status every 5 seconds                            │
│  - Stores results in Redis                                   │
│                                                              │
│  Capacity:                                                   │
│  - 1 worker: 2-3 jobs/hour                                   │
│  - 10 workers: 20-30 jobs/hour                               │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│              Client Polls Status (every 5s)                  │
│  GET /api/v1/job/{job_id}                                    │
│  - Returns: {status: "started", progress: 45%}               │
│  - When done: {status: "finished", result: {...}}            │
└─────────────────────────────────────────────────────────────┘
```

### Benefits of Queue System

1. **Non-Blocking**: API responds immediately
2. **Scalable**: Add more workers for concurrency
3. **Resilient**: Jobs survive server restarts
4. **User-Friendly**: Can close browser, check back later
5. **Fair**: FIFO processing order

### Concurrent User Handling

```
User 1 → Job 1 (enqueued at 10:00) → Worker processes → Done at 10:20
User 2 → Job 2 (enqueued at 10:05) → Waits in queue    → Done at 10:45
User 3 → Job 3 (enqueued at 10:10) → Waits in queue    → Done at 11:10

With 3 workers:
User 1 → Worker 1 → Done at 10:20
User 2 → Worker 2 → Done at 10:30
User 3 → Worker 3 → Done at 10:40
(All process in parallel!)
```

## Agent System Design

### 1. Orchestrator Agent

**Responsibility**: Workflow coordination and state management

**Key Functions**:
- Manages agent execution sequence
- Handles session state
- Coordinates data flow between agents
- Provides health monitoring
- Handles error recovery
- Enqueues long-running tasks to Redis

**Workflow**:
```
Input → Document Processing → Context Analysis → 
Test Generation → Validation → Export → Queue Result
```

### 2. Document Processor Agent

**Responsibility**: Extract content from various input formats

**Supported Formats**:
- **Text**: Direct processing
- **PDF**: PyPDF2 extraction
- **DOCX**: python-docx parsing
- **Images**: Tesseract OCR
- **URLs**: BeautifulSoup web scraping
- **Figma**: Figma API integration (optional)

**Output**: Normalized text content for RAG processing

**Processing Time**: 1-2 minutes (varies by size)

### 3. Context Analyzer Agent (RAG)

**Responsibility**: Semantic understanding using RAG

**Components**:
- **Chunking**: Splits documents with overlap (1000 chars, 200 overlap)
- **Embedding**: Ollama nomic-embed-text (768 dimensions)
- **Storage**: ChromaDB vector database
- **Retrieval**: Semantic search for context (top-5 chunks)

**RAG Pipeline**:
```
Document → Chunk → Embed → Store in ChromaDB → 
Query → Retrieve Similar Chunks → Provide Context
```

**Processing Time**: 2-5 minutes (depends on document size)

**Why RAG?**:
- Handles large documents (500+ pages)
- Provides relevant context for each test case
- Better quality than generic prompts
- Enables semantic understanding

### 4. Test Case Generator Agent

**Responsibility**: Generate comprehensive test cases

**Test Case Types**:
- **Positive**: Happy path scenarios (60%)
- **Negative**: Error handling, invalid inputs (30%)
- **Corner/Edge**: Boundary conditions, extreme cases (10%)

**Generation Process**:
1. Extract features from requirements (via LLM)
2. For each feature:
   - Retrieve relevant context from RAG (top-5 chunks)
   - Generate test cases using LLM with context
   - Parse LLM output into structured format
   - Assign priorities based on keywords
3. Organize by feature

**Priority Assignment**:
- **HIGH**: Security, auth, payment, data loss keywords
- **MEDIUM**: UX, validation, performance keywords
- **LOW**: Nice-to-have features

**Processing Time**: 15-25 minutes (main bottleneck)

**Optimization**:
- Batch processing per feature
- Parallel generation (future)
- Cached embeddings

### 5. Validator Agent

**Responsibility**: Quality assurance of test cases

**Validation Checks**:
- **Completeness**: All required fields present
- **Duplicate Detection**: Remove identical test cases
- **Content Quality**: No placeholders, meaningful content
- **Length Requirements**: Minimum characters per field
- **Coverage Analysis**: Ensure positive/negative/corner balance

**Outputs**: Clean, validated test case set

**Processing Time**: 1-2 minutes

### 6. BDD Converter Agent

**Responsibility**: Convert test cases to Gherkin format

**Output**:
```gherkin
Feature: User Login

  Scenario: Successful login with valid credentials
    Given user is on login page
    When user enters valid email "user@example.com"
    And user enters valid password
    And user clicks login button
    Then user should be redirected to dashboard
    And user should see welcome message

  @negative
  Scenario: Login fails with invalid password
    Given user is on login page
    When user enters valid email "user@example.com"
    And user enters invalid password
    Then user should see error message "Invalid credentials"
    And user should remain on login page
```

**Processing Time**: < 1 minute

### 7. Step Definition Generator Agent

**Responsibility**: Generate Java Cucumber step definitions

**Output**:
```java
public class LoginSteps {
    
    @Given("user is on login page")
    public void userIsOnLoginPage() {
        // TODO: Navigate to login page
    }
    
    @When("user enters valid email {string}")
    public void userEntersValidEmail(String email) {
        // TODO: Enter email in email field
    }
    
    @Then("user should be redirected to dashboard")
    public void userShouldBeRedirectedToDashboard() {
        // TODO: Verify URL is dashboard
    }
}
```

**Processing Time**: < 1 minute

### 8. Export Agent

**Responsibility**: Format test cases for export

**Export Formats**:

#### Excel (.xlsx)
- **Test Cases** sheet: All test cases with formatting
- **Summary** sheet: Statistics, feature breakdown
- **Metadata** sheet: Session info, generation params
- **Conditional formatting**: Priority-based colors
- **File size**: 10-50 KB (100-200 cases)

#### CSV (.csv)
- Simple comma-separated format
- Easy to import to other tools
- File size: 5-20 KB

#### BDD/Gherkin (.zip)
- Multiple .feature files (one per feature)
- Cucumber-compatible format
- Tagged scenarios (@positive, @negative, @edge)

#### Java Step Definitions (.zip)
- Multiple .java files (one per feature)
- Cucumber step definition stubs
- Organized in package structure

**Processing Time**: < 1 minute per format

## RAG Implementation Details

### Chunking Strategy

```python
# Parameters
CHUNK_SIZE = 1000        # characters per chunk
CHUNK_OVERLAP = 200      # overlap for context continuity

# Process
Document → Split by sentences → Group into chunks with overlap
→ Each chunk: ~1000 chars, overlaps 200 chars with neighbors

# Why overlap?
- Context isn't lost at boundaries
- Semantic continuity
- Better retrieval quality
```

### Embedding Model

```
Model: nomic-embed-text
- Dimensions: 768
- Context window: 8192 tokens
- Optimized for: Retrieval tasks
- Speed: ~100 chunks/second on M2
```

### Vector Database (ChromaDB)

```python
# Collection structure
{
  "ids": ["session_chunk_0", "session_chunk_1", ...],
  "documents": ["chunk text 1", "chunk text 2", ...],
  "embeddings": [[0.1, 0.2, ...], [0.3, 0.4, ...], ...],
  "metadatas": [
    {"session_id": "abc", "chunk_index": 0, "source": "requirements.pdf"},
    {"session_id": "abc", "chunk_index": 1, "source": "requirements.pdf"},
    ...
  ]
}

# Storage
Location: backend/data/chromadb/
Persistence: Automatic
Size: ~100MB per 1000 chunks
Retrieval speed: <50ms per query
```

### Retrieval Process

```python
# For each feature to test:
1. Generate query embedding from feature description
   query_emb = embed("User login with email and password")

2. Search ChromaDB for similar chunks (cosine similarity)
   results = chromadb.query(query_emb, n_results=5)

3. Extract relevant text chunks
   context = [result.document for result in results]

4. Use as context for test generation
   prompt = f"Feature: {feature}\nContext: {context}\nGenerate test cases..."
   test_cases = llm.generate(prompt)
```

**Why top-5?**:
- Balance between context and prompt length
- More chunks = better context, but slower
- Empirically optimal for our use case

## LLM Integration (Ollama)

### Model Selection

**Text Generation** (llama2):
- **Use**: Feature extraction, test case generation
- **Size**: 7B parameters (Q4 quantized)
- **Temperature**: 0.3-0.7 (varies by task)
- **Max tokens**: 2000 per request
- **Speed**: ~5-10 tokens/second on M2

**Embeddings** (nomic-embed-text):
- **Use**: Document chunking, semantic search
- **Output**: 768-dimensional vectors
- **Speed**: ~100 chunks/second

### Prompt Engineering

**Feature Extraction**:
```
System: You are an expert requirements analyst.

User: Analyze the following requirements and extract distinct testable features.
Focus on:
- User-facing features
- System functionalities
- API endpoints
- User workflows
- Business rules

Requirements:
{document_text}

Output format:
Feature 1: [description]
Feature 2: [description]
...
```

**Test Case Generation**:
```
System: You are an expert QA engineer specializing in test case design.

User: Generate {n} test cases for the following feature.

Feature: {feature_description}

Relevant Context:
{rag_context}

Test types:
- Positive (happy path)
- Negative (error cases)
- Corner/Edge cases

Output format:
Test Case 1:
Description: [clear description]
Steps:
1. [step 1]
2. [step 2]
...
Test Data: [key: value pairs]
Expected Result: [expected outcome]
Priority: [HIGH/MEDIUM/LOW]
```

## Data Flow

### Complete Flow Example

```
┌─────────────────────────────────────────────────────────────┐
│ 1. User uploads PDF requirements (50 pages)                 │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. Document Processor: Extract text from PDF                │
│    Time: 1 minute                                            │
│    Output: 25,000 words of text                              │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. Context Analyzer (RAG):                                   │
│    - Split into chunks: 50 chunks × 1000 chars              │
│    - Generate embeddings: 50 × 768 dims                      │
│    - Store in ChromaDB                                       │
│    - Extract features via LLM: 20 features found             │
│    Time: 3 minutes                                           │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. Test Generator: For each of 20 features                   │
│    Loop (20 iterations):                                     │
│      - Retrieve context (5 chunks) from ChromaDB             │
│      - Generate 3 positive cases                             │
│      - Generate 2 negative cases                             │
│      - Generate 1 corner case                                │
│    Result: 20 features × 6 cases = 120 test cases            │
│    Time: 20 minutes (main bottleneck)                        │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. Validator:                                                │
│    - Remove 5 duplicates → 115 unique                        │
│    - Validate completeness → All pass                        │
│    - Check quality → All pass                                │
│    Time: 1 minute                                            │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ 6. Export:                                                   │
│    - Excel: 115 test cases + metadata                        │
│    - BDD: 20 feature files                                   │
│    - Step Defs: 20 Java files                                │
│    Time: < 1 minute                                          │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ 7. User downloads files (works from Mac/Windows!) ✅         │
└─────────────────────────────────────────────────────────────┘

Total Time: ~25 minutes
```

## Performance Analysis

### Timing Breakdown

| Agent | Time | % of Total | Bottleneck? |
|-------|------|-----------|-------------|
| Document Processor | 1 min | 4% | No |
| Context Analyzer | 3 min | 12% | No |
| **Test Generator** | **20 min** | **80%** | **Yes** |
| Validator | 1 min | 4% | No |
| Export | <1 min | <1% | No |

**Total**: 25 minutes

### Optimization Strategies

1. **Parallel Generation** (Future):
   - Generate test cases for multiple features in parallel
   - Could reduce time by 50-70%
   - Requires: Multiple Ollama instances or GPU

2. **Caching**:
   - ChromaDB caches embeddings (already implemented)
   - Reuse embeddings for similar documents
   - 3-minute savings on repeated documents

3. **Model Optimization**:
   - Use quantized models (Q4) - already implemented
   - GPU acceleration for Ollama
   - Could improve by 2-3x

4. **Batch Processing**:
   - Process multiple features in single LLM call
   - Reduces overhead
   - Potential 20-30% improvement

### Scalability

**Current Capacity** (M2 Pro 32GB, single worker):
- Test cases per request: 100-200
- Processing time: 15-30 minutes
- Daily capacity: 2,000-3,000 test cases
- Concurrent users: Unlimited (queue-based)

**Scaled Capacity** (10 workers):
- Concurrent jobs: 10
- Processing time: Same per job
- Hourly capacity: 20-30 jobs
- Daily capacity: 400-600 jobs × 150 cases = 60,000-90,000 test cases

## API Design

### RESTful Endpoints

```
# Upload
POST /api/v1/upload
POST /api/v1/upload-multiple

# Generation
POST /api/v1/generate          → Returns job_id
GET  /api/v1/job/{job_id}      → Poll status

# Export (POST, not GET!)
POST /api/v1/export            → Excel/CSV
POST /api/v1/export/bdd        → BDD features
POST /api/v1/export/step-definitions → Java step defs

# Download (relative URLs from backend)
GET  /api/v1/download/{filename}

# Health
GET  /api/v1/health
```

### Request/Response Models

**Generate Request**:
```json
{
  "input_type": "text",
  "content": "Requirements text here...",
  "test_cases_per_feature": 3,
  "session_id": "optional-existing-session"
}
```

**Generate Response** (queued):
```json
{
  "status": "queued",
  "job_id": "abc-123",
  "session_id": "xyz-789",
  "message": "Job queued for processing"
}
```

**Job Status Response**:
```json
{
  "job_id": "abc-123",
  "status": "started",  // queued | started | finished | failed
  "progress": 45,
  "current_step": "Generating test cases...",
  "result": null  // Available when finished
}
```

**Export Response**:
```json
{
  "session_id": "xyz-789",
  "download_url": "/api/v1/download/test_cases_xyz_20260216.xlsx",
  "format": "excel",
  "file_name": "test_cases_xyz_20260216.xlsx",
  "file_size": 15234
}
```

Note: `download_url` is relative - frontend fixes to absolute!

## Security Considerations

### Data Privacy
- ✅ All processing happens locally (Ollama)
- ✅ No data sent to external APIs
- ✅ Files deleted after processing (configurable)
- ✅ Vector DB isolated per session

### Network Security
- CORS configured (restrict in production)
- Input validation (file types, sizes)
- Parameterized queries (ChromaDB, Redis)
- File sanitization

### Production Recommendations
```python
# CORS - specific origins only
allow_origins = [
    "https://yourdomain.com",
    "https://app.yourdomain.com"
]

# File size limits
MAX_UPLOAD_SIZE = 50MB

# Rate limiting (add middleware)
limiter = Limiter(key_func=get_remote_address)
@limiter.limit("10/minute")
```

## Deployment Considerations

### Development
```bash
# 5 terminals
Terminal 1: ollama serve
Terminal 2: uvicorn app.main:app --reload --host 0.0.0.0
Terminal 3: python -m app.worker
Terminal 4: npm start
Terminal 5: redis-server
```

### Production (Docker Compose)
```yaml
services:
  ollama:
    image: ollama/ollama
    volumes:
      - ollama_data:/root/.ollama
  
  backend:
    build: ./backend
    environment:
      - OLLAMA_BASE_URL=http://ollama:11434
      - REDIS_HOST=redis
    depends_on:
      - ollama
      - redis
  
  worker:
    build: ./backend
    command: python -m app.worker
    depends_on:
      - redis
      - ollama
  
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
  
  redis:
    image: redis:alpine
```

## Monitoring & Logging

### Metrics to Track
- Request latency (per endpoint)
- Test case generation time
- Ollama response time
- ChromaDB query performance
- Queue length (Redis)
- Worker utilization
- Error rates

### Logging Strategy
```python
# Structured logging with Loguru
from loguru import logger

logger.info("Job started", job_id=job_id, session_id=session_id)
logger.success("Test cases generated", count=120, time=25.5)
logger.error("Generation failed", error=str(e), job_id=job_id)
```

### Health Checks
```bash
# Backend health
curl http://localhost:8000/api/v1/health

# Ollama health
curl http://localhost:11434/api/tags

# Redis health
redis-cli ping

# Worker health (check logs)
tail -f logs/worker.log
```

## Future Enhancements

1. **Parallel Processing**: GPU cluster for faster generation
2. **Advanced RAG**: Hybrid search, reranking
3. **Custom Templates**: User-defined test case formats
4. **Integration**: TestRail, Jira, Azure DevOps APIs
5. **Analytics**: Coverage metrics, quality scores
6. **Collaboration**: Team workspaces, sharing
7. **CI/CD**: GitHub Actions integration
8. **Mobile App**: iOS/Android clients

---

## Architecture Benefits

✅ **Modularity**: Agent-based design, easy to extend
✅ **Scalability**: Queue system, multiple workers
✅ **Context-Aware**: RAG provides relevant context
✅ **Privacy**: 100% local processing
✅ **Network-Enabled**: Works across your network
✅ **User-Friendly**: Non-blocking, progress updates
✅ **Maintainable**: Clear separation of concerns
✅ **Testable**: Each agent independently testable

---

**Built for enterprise QA teams** 🚀
