# QA Test Case Generator - Architecture & Design

## System Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (React)                      │
│  - User Interface                                            │
│  - File Upload                                               │
│  - Test Case Visualization                                   │
└────────────────────┬────────────────────────────────────────┘
                     │ REST API
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           Orchestrator Agent                         │   │
│  │  (Coordinates workflow & manages state)              │   │
│  └──────────┬───────────────────────────────────────────┘   │
│             │                                                │
│  ┌──────────▼──────────────────────────────────────────┐    │
│  │  Multi-Agent System                                  │    │
│  │                                                       │    │
│  │  ┌────────────────┐  ┌────────────────┐             │    │
│  │  │   Document     │  │   Context      │             │    │
│  │  │   Processor    │─▶│   Analyzer     │             │    │
│  │  │   Agent        │  │   (RAG)        │             │    │
│  │  └────────────────┘  └───────┬────────┘             │    │
│  │                              │                       │    │
│  │                              ▼                       │    │
│  │                      ┌────────────────┐             │    │
│  │                      │   Test Case    │             │    │
│  │                      │   Generator    │             │    │
│  │                      │   Agent        │             │    │
│  │                      └───────┬────────┘             │    │
│  │                              │                       │    │
│  │                              ▼                       │    │
│  │                      ┌────────────────┐             │    │
│  │                      │   Validator    │             │    │
│  │                      │   Agent        │             │    │
│  │                      └───────┬────────┘             │    │
│  │                              │                       │    │
│  │                              ▼                       │    │
│  │                      ┌────────────────┐             │    │
│  │                      │   Export       │             │    │
│  │                      │   Agent        │             │    │
│  │                      └────────────────┘             │    │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────┬───────────────────┬───────────────────┘
                      │                   │
                      ▼                   ▼
              ┌──────────────┐    ┌──────────────┐
              │   ChromaDB   │    │   Ollama     │
              │  (Vector DB) │    │   (LLM)      │
              └──────────────┘    └──────────────┘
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

**Workflow**:
```
Input → Document Processing → Context Analysis → 
Test Generation → Validation → Export
```

### 2. Document Processor Agent
**Responsibility**: Extract content from various input formats

**Supported Formats**:
- **Text**: Direct processing
- **PDF**: PyPDF2 extraction
- **DOCX**: python-docx parsing
- **Images**: Tesseract OCR
- **URLs**: BeautifulSoup web scraping
- **Figma**: Figma API integration

**Output**: Normalized text content

### 3. Context Analyzer Agent (RAG)
**Responsibility**: Semantic understanding using RAG

**Components**:
- **Chunking**: Splits documents with overlap
- **Embedding**: Ollama embedding model
- **Storage**: ChromaDB vector database
- **Retrieval**: Semantic search for context

**RAG Pipeline**:
```
Document → Chunk → Embed → Store → Retrieve → Context
```

**Features**:
- Intelligent chunking (1000 chars, 200 overlap)
- Semantic embeddings via nomic-embed-text
- Efficient vector similarity search
- Feature extraction using LLM

### 4. Test Case Generator Agent
**Responsibility**: Generate comprehensive test cases

**Test Case Types**:
- **Positive**: Happy path scenarios
- **Negative**: Error handling, invalid inputs
- **Corner/Edge**: Boundary conditions, extreme cases

**Generation Process**:
1. For each feature identified
2. Retrieve relevant context from RAG
3. Generate test cases using LLM with structured prompts
4. Parse LLM output into structured format
5. Assign priorities based on keywords

**Priority Assignment**:
- **HIGH**: Security, authentication, payment, data loss
- **MEDIUM**: UX, validation, performance
- **LOW**: Nice-to-have features

### 5. Validator Agent
**Responsibility**: Quality assurance of test cases

**Validation Checks**:
- Completeness (all required fields)
- Duplicate detection
- Content quality (no placeholders)
- Minimum length requirements
- Coverage analysis

**Outputs**: Clean, validated test case set

### 6. Export Agent
**Responsibility**: Format test cases for export

**Formats**:
- **Excel**: Multi-sheet with formatting
  - Test Cases sheet
  - Summary sheet
  - Metadata sheet
  - Conditional formatting
- **CSV**: Simple comma-separated

## RAG Implementation Details

### Chunking Strategy

```python
# Chunk parameters
CHUNK_SIZE = 1000  # characters
CHUNK_OVERLAP = 200  # characters for context continuity

# Process
Document → Sentences → Chunks (with overlap) → Embeddings
```

**Why overlap?**: Ensures context isn't lost at chunk boundaries

### Embedding Model

```
nomic-embed-text
- Dimension: 768
- Context window: 8192 tokens
- Optimized for retrieval tasks
```

### Vector Database (ChromaDB)

```python
# Collection structure
{
  "ids": ["session_chunk_0", "session_chunk_1", ...],
  "documents": ["chunk text", ...],
  "embeddings": [[0.1, 0.2, ...], ...],
  "metadatas": [{"session_id": "...", "chunk_index": 0}, ...]
}
```

### Retrieval Process

```python
# For each feature to test:
1. Generate query embedding
2. Search ChromaDB (cosine similarity)
3. Return top K most relevant chunks
4. Use as context for test generation
```

## LLM Integration

### Ollama Models

**Text Generation** (llama2):
- Used for: Feature extraction, test case generation
- Temperature: 0.3-0.7 depending on task
- Max tokens: 2000 per request

**Embeddings** (nomic-embed-text):
- Used for: Document chunking, semantic search
- Fixed-size output: 768 dimensions

### Prompt Engineering

**Feature Extraction Prompt**:
```
Analyze requirements and extract distinct features.
Focus on: user-facing features, system functionalities,
API endpoints, user workflows, business rules.
```

**Test Case Generation Prompt**:
```
Given feature: [FEATURE]
Context: [RELEVANT_CHUNKS]

Generate [N] test cases with:
- Description
- Steps (numbered)
- Test Data (key-value)
- Expected Output

Format: Structured template
```

## Data Flow

### Complete Flow Example

```
1. User uploads PDF requirements
   ↓
2. Document Processor extracts text
   ↓
3. Context Analyzer:
   - Chunks document
   - Generates embeddings
   - Stores in ChromaDB
   - Extracts features via LLM
   ↓
4. For each feature:
   - Retrieve relevant context
   - Generate positive test cases
   - Generate negative test cases
   - Generate corner cases
   ↓
5. Validator:
   - Remove duplicates
   - Validate completeness
   - Check quality
   ↓
6. Export:
   - Format as Excel/CSV
   - Add metadata
   - Return download link
```

## API Design

### RESTful Endpoints

```
POST /api/v1/upload          - Upload files
POST /api/v1/generate        - Generate test cases
GET  /api/v1/testcases/:id   - Retrieve test cases
POST /api/v1/export          - Export to Excel/CSV
GET  /api/v1/download/:file  - Download exported file
GET  /api/v1/health          - Health check
```

### Request/Response Models

All models use Pydantic for validation:
- `GenerateRequest`
- `GenerateResponse`
- `TestCase`
- `ExportRequest`
- etc.

## Performance Considerations

### Optimization Strategies

1. **Caching**: ChromaDB persists embeddings
2. **Batch Processing**: Process multiple features in parallel
3. **Streaming**: Use Ollama streaming for large documents
4. **Quantized Models**: Use Q4 models for speed

### Scalability

**Current Limits**:
- File size: 50MB
- Concurrent sessions: Based on Ollama capacity
- Vector DB: ChromaDB handles millions of vectors

**Scaling Options**:
- Horizontal: Multiple Ollama instances
- Vertical: GPU acceleration for Ollama
- Distributed ChromaDB for larger datasets

## Security

### Data Privacy
- No data leaves local infrastructure
- All processing happens locally via Ollama
- Uploaded files stored temporarily

### Input Validation
- File type checking
- Size limits
- Content sanitization
- SQL injection prevention (ChromaDB parameterized queries)

## Error Handling

### Agent-Level
- Try-catch blocks
- Graceful degradation
- Detailed logging

### API-Level
- HTTP status codes
- Structured error responses
- Retry mechanisms

## Testing Strategy

### Unit Tests
- Individual agent functions
- Model validation
- Utility functions

### Integration Tests
- Agent workflow
- API endpoints
- RAG pipeline

### End-to-End Tests
- Complete user flows
- Multiple input types
- Export functionality

## Deployment

### Development
```bash
# Backend: uvicorn with reload
# Frontend: npm start (dev server)
# Ollama: Local instance
```

### Production
```bash
# Docker Compose
# Nginx reverse proxy
# Ollama with GPU
# Persistent volumes
```

## Monitoring

### Metrics
- Request latency
- Test case generation time
- Ollama response time
- ChromaDB query performance
- Error rates

### Logging
- Structured logging (Loguru)
- Agent execution traces
- Request/response logging
- Error stack traces

## Future Enhancements

1. **Batch Processing**: Handle multiple files
2. **CI/CD Integration**: Export to TestRail, Jira
3. **Custom Templates**: User-defined test case formats
4. **AI Training**: Fine-tune models on user data
5. **Collaborative Features**: Team sharing
6. **Advanced Analytics**: Coverage metrics, quality scores

---

This architecture ensures:
- ✅ Modularity (agent-based)
- ✅ Scalability (local LLM, vector DB)
- ✅ Context-awareness (RAG)
- ✅ Privacy (local processing)
- ✅ Extensibility (plugin architecture)
