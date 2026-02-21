# 🧪 QA Test Case Generator - Multi-Agent System

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Node.js](https://img.shields.io/badge/Node.js-16+-green.svg)](https://nodejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A sophisticated multi-agent system that generates **context-aware, non-generic test cases** from various input formats using RAG (Retrieval-Augmented Generation) and local LLMs via Ollama.

---

## 🌟 Key Features

### Multi-Format Input Support
- 📝 **Text** - Plain text requirements, PRDs, or specifications
- 📄 **PDF** - Product requirement documents
- 📃 **DOCX** - Word documents and templates
- 🖼️ **Images** - Screenshots with OCR support
- 🔗 **URLs** - Web pages and documentation
- 🎨 **Figma** - Design files via API integration

### Intelligent Test Generation
- ✅ **Positive Test Cases** - Happy path scenarios
- ❌ **Negative Test Cases** - Error handling and validation
- ⚠️ **Corner/Edge Cases** - Boundary conditions and extreme values
- 🎯 **Smart Prioritization** - Auto-assigns High/Medium/Low priority
- 📊 **Standard Format** - Industry-standard test case structure
- 🥒 **BDD/Gherkin Export** - Automatic conversion to Cucumber/SpecFlow format

### Advanced Capabilities
- 🧠 **RAG-Powered** - Context-aware using ChromaDB vector database
- 🔒 **100% Local** - No data sent to cloud, complete privacy
- ⚙️ **Configurable** - Full control over generation options
- 🌐 **Network Access** - Access from any device on your network
- 📱 **Mobile Ready** - Responsive UI for phones and tablets
- 📊 **Professional Export** - Excel with formatting or CSV
- 🥒 **BDD/Gherkin Format** - Export as Cucumber-ready feature files

---

## 💻 Platform Support

This application works on:
- ✅ **macOS** (Intel & Apple Silicon)
- ✅ **Linux** (Ubuntu, Debian, Fedora, etc.)
- ✅ **Windows** (10/11)

Platform-specific setup scripts are provided for easy installation.

---

## 🏗️ Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface (React)                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  Input   │  │  Config  │  │   Test   │  │  Export  │       │
│  │  Form    │  │  Panel   │  │   Cases  │  │  Panel   │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└────────────────────────┬────────────────────────────────────────┘
                         │ REST API
┌────────────────────────▼────────────────────────────────────────┐
│                    FastAPI Backend                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Orchestrator Agent                           │  │
│  │         (Coordinates the workflow)                        │  │
│  └────┬──────┬──────┬──────┬──────┬──────┬──────┬──────────┘  │
│       │      │      │      │      │      │      │              │
│  ┌────▼──┐┌─▼───┐┌─▼───┐┌─▼───┐┌─▼───┐┌─▼───┐┌─▼─────────┐  │
│  │ Doc   ││ Ctx ││ Test││ Val ││ BDD ││ Step││  Export   │  │
│  │ Proc  ││ Anl ││ Gen ││ idr ││ Conv││ Def ││  Agent    │  │
│  └───┬───┘└──┬──┘└──┬──┘└──┬──┘└──┬──┘└──┬──┘└───────────┘  │
│      │       │      │      │      │      │                    │
└──────┼───────┼──────┼──────┼──────┼──────┼────────────────────┘
       │       │      │      │      │      │
   ┌───▼───────▼──────▼──────▼──────▼──────▼───┐
   │         External Services                   │
   │  ┌────────┐  ┌──────────┐  ┌────────────┐ │
   │  │ Ollama │  │ ChromaDB │  │ Tesseract  │ │
   │  │  LLM   │  │  Vector  │  │    OCR     │ │
   │  └────────┘  └──────────┘  └────────────┘ │
   └────────────────────────────────────────────┘
```

### Agent Workflow

```
┌──────────────┐
│   Input      │
│  (Any Format)│
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│ Document Processor   │  ← Handles PDF, DOCX, Images, URLs, Figma
│ - Extracts content   │
│ - Multiple file support│
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Context Analyzer     │  ← RAG Implementation
│ - Chunks documents   │
│ - Creates embeddings │
│ - Vector storage     │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Test Generator       │  ← Creates test cases
│ - Positive cases     │
│ - Negative cases     │
│ - Corner cases       │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Validator            │  ← Quality checks
│ - Completeness       │
│ - Consistency        │
│ - Best practices     │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ BDD Converter        │  ← Converts to Gherkin
│ - Feature files      │
│ - Scenarios          │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Step Def Generator   │  ← Java step definitions
│ - Parse BDD steps    │
│ - Generate methods   │
│ - Cucumber format    │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Export Agent         │  ← Multiple formats
│ - Excel, CSV         │
│ - BDD ZIP            │
│ - Step Defs ZIP      │
└──────┬───────────────┘
       │
       ▼
┌──────────────┐
│   Output     │
│ (4 formats)  │
└──────────────┘
```

### Technology Stack

### Backend
- **FastAPI** (0.109+): Modern Python web framework
- **Ollama**: Local LLM inference (llama2, nomic-embed-text)
- **ChromaDB**: Vector database for RAG
- **PyPDF2**: PDF processing
- **python-docx**: DOCX processing
- **Pillow + Tesseract**: Image OCR
- **BeautifulSoup4**: HTML/URL scraping
- **OpenPyXL**: Excel generation
- **Pydantic**: Data validation
- **Loguru**: Structured logging

### Frontend
- **React** (18.2): UI framework
- **React Toastify**: Notifications
- **Modern CSS**: Enterprise-grade styling
- **Axios**: HTTP client

### Infrastructure
- **Docker & Docker Compose**: Containerization
- **Uvicorn**: ASGI server
- **CORS Middleware**: API security

### AI/ML
- **Ollama**: Local LLM (privacy-first)
  - Text Generation: llama2, mistral, codellama
  - Embeddings: nomic-embed-text
- **ChromaDB**: Vector storage and similarity search
- **Sentence Transformers**: Text embeddings

---

## 📋 Prerequisites

Before you begin, ensure you have the following installed on your system:

### All Platforms

| Software | Version | Purpose |
|----------|---------|---------|
| **Python** | 3.9+ | Backend runtime |
| **Node.js** | 16+ | Frontend runtime |
| **Ollama** | Latest | Local LLM inference |
| **Tesseract** | Latest | OCR (Optional) |

### Platform-Specific Installation

<details>
<summary><b>🍎 macOS Installation</b></summary>

```bash
# Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python

# Install Node.js
brew install node

# Install Ollama
brew install ollama

# Install Tesseract (Optional - for image OCR)
brew install tesseract
```

</details>

<details>
<summary><b>🐧 Linux Installation (Ubuntu/Debian)</b></summary>

```bash
# Update package list
sudo apt update

# Install Python
sudo apt install python3 python3-pip python3-venv

# Install Node.js (using NodeSource)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Install Tesseract (Optional - for image OCR)
sudo apt install tesseract-ocr
```

</details>

<details>
<summary><b>🪟 Windows Installation</b></summary>

**Python:**
1. Download from [python.org](https://www.python.org/downloads/)
2. Run installer
3. ✅ Check "Add Python to PATH"
4. Click "Install Now"

**Node.js:**
1. Download from [nodejs.org](https://nodejs.org/)
2. Run installer (LTS version recommended)
3. Follow installation wizard

**Ollama:**
1. Download from [ollama.ai/download/windows](https://ollama.ai/download/windows)
2. Run installer
3. Ollama will start automatically

**Tesseract (Optional):**
1. Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
2. Run installer
3. Add to PATH: `C:\Program Files\Tesseract-OCR`

</details>

### Verify Installation

```bash
# Check Python
python --version  # or python3 --version

# Check Node.js
node --version

# Check npm
npm --version

# Check Ollama
ollama --version
```

---

## 🚀 Quick Start (Check SETUP.md file)

### Automated Setup (Recommended)

We provide platform-specific setup scripts that automate the entire installation process.

#### macOS / Linux

```bash
# 1. Extract the project
unzip qa-testcase-generator.zip
cd qa-testcase-generator

# 2. Make setup script executable
chmod +x setup.sh

# 3. Run automated setup
./setup.sh

# 4. Start the application
./run-backend.sh    # Terminal 1
./run-frontend.sh   # Terminal 2
```

#### Windows

```cmd
# 1. Extract the project
# Right-click qa-testcase-generator.zip > Extract All

# 2. Open Command Prompt or PowerShell
cd qa-testcase-generator

# 3. Run automated setup
setup.bat

# 4. Start the application
run-backend.bat    # Terminal 1
run-frontend.bat   # Terminal 2
```

### What the Setup Script Does

✅ Checks all prerequisites
✅ Creates Python virtual environment
✅ Installs backend dependencies
✅ Installs frontend dependencies
✅ Downloads Ollama models (llama2:7b-chat-q4_0, nomic-embed-text)
✅ Creates data directories
✅ Generates .env configuration file

### Manual Setup

If you prefer manual installation or encounter issues with automated setup:

<details>
<summary><b>Manual Installation Steps</b></summary>

**Step 1: Clone/Extract**
```bash
cd qa-testcase-generator
```

**Step 2: Backend Setup**

macOS/Linux:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt --break-system-packages
mkdir -p data/uploads data/exports data/chromadb logs
```

Windows:
```cmd
cd backend
python -m venv venv
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
mkdir data\uploads data\exports data\chromadb logs
```

**Step 3: Frontend Setup**
```bash
cd frontend
npm install
```

**Step 4: Download Ollama Models**
```bash
ollama pull llama2:7b-chat-q4_0
ollama pull nomic-embed-text
```

**Step 5: Start Services**

Terminal 1 (Backend):
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Terminal 2 (Frontend):
```bash
cd frontend
npm start
```

</details>

---

## 🌐 Accessing the Application

Once both servers are running:

- **Local Access:** http://localhost:3000
- **Network Access:** http://YOUR_IP:3000
- **API Docs:** http://localhost:8000/docs

### Find Your IP Address

**macOS/Linux:**
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
# or
ip addr show | grep "inet "
```

**Windows:**
```cmd
ipconfig
# Look for "IPv4 Address" under your active network adapter
```

---

## ⚡ Performance Optimization

For **3-4x faster** test case generation, run the optimization script:

```bash
chmod +x optimize-speed.sh
./optimize-speed.sh
```

This script will:
- ✅ Install optimized quantized model (`llama2:7b-chat-q4_0`)
- ✅ Update backend configuration for speed
- ✅ Optimize chunk sizes and retrieval settings
- ✅ Backup original configuration

**Performance Comparison:**

| Configuration | Time | Quality |
|--------------|------|---------|
| Before Optimization | 90-120s | Excellent |
| After Optimization | 25-35s | Excellent |
| Ultra-Fast Mode | 10-15s | Good |

**Manual Optimization:**

Edit `backend/.env`:
```env
# Use faster model
OLLAMA_MODEL=llama2:7b-chat-q4_0

# Optimize chunking
CHUNK_SIZE=800
CHUNK_OVERLAP=150
TOP_K_RETRIEVAL=3

# Reduce limits
MAX_TEST_CASES_PER_FEATURE=6
MIN_TEST_CASES_PER_FEATURE=2
```

Then restart the backend server.

---

## 🎯 Usage Guide

### Via Web Interface

1. **Navigate to** http://localhost:3000 (or http://YOUR_IP:3000)

2. **Configure Options** (Optional)
   - Click "⚙️ Generation Options" to expand
   - Adjust test case limits, types, and quality settings
   - Set priority filters and detail level

3. **Choose Input Type**
   - 📝 Text - Paste your requirements
   - 📄 PDF/DOCX - Upload files
   - 🖼️ Image - Upload screenshots
   - 🔗 URL - Enter web address
   - 🎨 Figma - Provide file key

4. **Generate Test Cases**
   - Click "✨ Generate Test Cases"
   - Wait 25-35 seconds (optimized) or 90-120 seconds (default)
   - Review generated test cases

5. **Export Results**
   - Click "📊 Export to Excel" or "📑 Export to CSV"
   - Click "🥒 Export to BDD (Gherkin)" for Cucumber/SpecFlow format
   - Download and use in your test management tool

### Via API

**Generate from Text:**
```bash
curl -X POST http://localhost:8000/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "input_type": "text",
    "content": "User login with email and password. Password must be 8+ characters.",
    "options": {
      "maxTestCases": 6,
      "includePositive": true,
      "includeNegative": true
    }
  }'
```

**Upload and Generate from PDF:**
```bash
# 1. Upload file
curl -X POST http://localhost:8000/api/v1/upload \
  -F "file=@requirements.pdf" \
  -F "input_type=pdf"

# 2. Generate (use session_id from response)
curl -X POST http://localhost:8000/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "input_type": "pdf",
    "session_id": "SESSION_ID_HERE"
  }'
```

**Export to Excel:**
```bash
curl -X POST http://localhost:8000/api/v1/export \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "SESSION_ID_HERE",
    "format": "excel",
    "include_metadata": true
  }'
```

### Using Docker

```bash
# Start all services
docker-compose up -d

# Pull Ollama models (one-time)
docker exec -it ollama ollama pull llama2:7b-chat-q4_0
docker exec -it ollama ollama pull nomic-embed-text

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Access at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/api/docs

---

## 📊 Test Case Format

Generated test cases follow this standard structure:

```json
{
  "test_case_id": "TC_LOGIN_POS_001",
  "description": "Verify user can login with valid credentials",
  "feature": "User Authentication",
  "module": "Login",
  "type": "POSITIVE",
  "priority": "HIGH",
  "preconditions": [
    "User account exists and is active",
    "User is not already logged in"
  ],
  "steps": [
    "1. Navigate to login page",
    "2. Enter valid email in email field",
    "3. Enter valid password in password field",
    "4. Click on 'Login' button"
  ],
  "test_data": {
    "email": "test@example.com",
    "password": "ValidPass123!"
  },
  "expected_output": "User is successfully logged in and redirected to dashboard",
  "postconditions": [
    "User session is active",
    "User is on dashboard page"
  ],
  "tags": ["authentication", "login", "smoke"]
}
```

---

## ⚙️ Configuration Options

The Configuration Panel provides full control over test generation:

### Test Case Limits
- **Max Test Cases** (1-50): Maximum per feature
- **Min Test Cases** (1-20): Minimum per feature

### Test Case Types
- ✅ **Positive** - Happy path scenarios
- ❌ **Negative** - Error handling
- ⚠️ **Corner/Edge** - Boundary conditions

### Priority Filter
- **All Priorities** - Include all test cases
- **High Only** - Critical tests only
- **High & Medium** - Skip low priority
- **Medium & Low** - Skip high priority

### Quality Controls
- **Remove Duplicates** - Automatic deduplication
- **Validate Completeness** - Ensure all fields filled
- **Strict Validation** - Reject low-quality cases

### Advanced Options
- **Detail Level**: Brief / Standard / Detailed
- **Include Test Data**: Sample data generation
- **Include Preconditions**: Prerequisites section

### Configuration Examples

**Quick Smoke Tests:**
```
Max: 3, Min: 1
Types: Positive only
Priority: High only
Detail: Brief
⏱️ Time: 15-25 seconds
```

**Comprehensive Testing:**
```
Max: 10, Min: 3
Types: All enabled
Priority: All
Detail: Detailed
Strict Validation: On
⏱️ Time: 50-70 seconds
```

---

## 🌐 Network Access

Access the application from **any device** on your network!

**Setup:**
1. Servers are already configured for network access
2. Find your IP: `ifconfig | grep "inet "` (Mac/Linux)
3. Access from any device: `http://YOUR_IP:3000`

**Works on:**
- 💻 Other computers on same network
- 📱 Phones and tablets
- 🖥️ Any device with a browser

**Firewall Configuration (if needed):**
```bash
# Mac: System Preferences > Security & Privacy > Firewall
# Windows: Windows Defender Firewall > Advanced Settings
# Allow ports 3000 and 8000
```

---

## 📁 Project Structure

```
qa-testcase-generator/
│
├── README.md                    # This file
├── SETUP.md                     # Detailed setup guide
├── PROJECT_SUMMARY.md           # Project overview
├── cleanup.sh                   # Unix/Mac cleanup script
├── cleanup.bat                  # Windows cleanup script
├── docker-compose.yml           # Docker orchestration
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules
│
├── backend/                     # Python FastAPI Backend
│   ├── app/
│   │   ├── agents/              # Multi-Agent System
│   │   │   ├── base.py                      # Base agent class
│   │   │   ├── orchestrator.py              # Workflow coordinator
│   │   │   ├── document_processor.py        # Input handling (PDF, DOCX, Images, URLs)
│   │   │   ├── context_analyzer.py          # RAG with ChromaDB
│   │   │   ├── test_generator.py            # Test case generation
│   │   │   ├── validator.py                 # Quality validation
│   │   │   ├── bdd_converter.py             # BDD/Gherkin conversion
│   │   │   ├── step_definition_generator.py # Java step definitions
│   │   │   └── export_agent.py              # Excel/CSV export
│   │   │
│   │   ├── core/
│   │   │   └── config.py         # Configuration settings
│   │   │
│   │   ├── models/
│   │   │   └── schemas.py        # Pydantic models
│   │   │
│   │   └── main.py               # FastAPI application
│   │
│   ├── data/                     # Data storage (gitignored)
│   │   ├── uploads/              # Uploaded files
│   │   ├── exports/              # Generated exports
│   │   └── chroma_db/            # Vector database
│   │
│   ├── logs/                     # Application logs (gitignored)
│   ├── requirements.txt          # Python dependencies
│   ├── Dockerfile               # Backend container
│   └── .env                     # Environment variables
│
├── frontend/                    # React Frontend
│   ├── public/
│   │   └── index.html
│   │
│   ├── src/
│   │   ├── components/
│   │   │   ├── InputForm.js              # Input interface
│   │   │   ├── TestCaseList.js           # Display test cases
│   │   │   ├── ExportPanel.js            # Export controls (Enterprise UI)
│   │   │   └── ConfigurationPanel.js     # Generation options
│   │   │
│   │   ├── services/
│   │   │   └── api.js            # API client
│   │   │
│   │   ├── App.js               # Main application
│   │   ├── App.css             # Global styles
│   │   └── index.js            # Entry point
│   │
│   ├── package.json            # Node dependencies
│   ├── Dockerfile             # Frontend container
│   └── .env                   # Environment variables
│
├── tests/
│   └── test_api.py            # API test suite
│
└── examples/
    ├── sample_requirements.txt
    └── sample_prd.pdf
```

---

## 🧪 Testing

### Run Test Suite

```bash
# Ensure backend is running
cd tests
python test_api.py
```

### Manual Testing

1. **Test with Example:**
```bash
cat examples/sample_requirements.txt
# Copy content and paste in UI
```

2. **Test Each Input Type:**
- Text input
- PDF upload
- URL scraping
- Image OCR

3. **Verify Export:**
- Generate test cases
- Export to Excel
- Open in Excel/Google Sheets
- Verify formatting

---

## 🔧 Customization

### Add Custom Agent

```python
# Create: backend/app/agents/custom_agent.py
from app.agents.base import BaseAgent
from app.models.schemas import AgentContext

class CustomAgent(BaseAgent):
    def __init__(self):
        super().__init__("CustomAgent")
    
    async def execute(self, context: AgentContext) -> AgentContext:
        # Your custom logic here
        self.logger.info("Executing custom agent")
        
        # Modify context
        context.metadata['custom_field'] = "value"
        
        return context
```

### Modify Test Templates

Edit `backend/app/agents/test_generator.py`:

```python
# Customize prompt templates
prompt = f"""
Your custom instructions for test generation...
Feature: {feature}
Context: {context}
Generate {num_cases} test cases following this format:
...
"""
```

### Change UI Theme

Edit `frontend/src/App.css`:

```css
:root {
  --primary-color: #667eea;  /* Change primary color */
  --secondary-color: #764ba2;
  --success-color: #2ecc71;
  --error-color: #e74c3c;
}
```

---

## 🥒 BDD/Gherkin Export

### What is it?

The system automatically converts all test cases to **BDD/Gherkin format** - the industry standard for behavior-driven development used by Cucumber, SpecFlow, Behave, and other frameworks.

### How it Works

1. **Automatic Conversion** - Test cases are converted during generation
2. **Smart Categorization** - Steps automatically categorized as Given/When/Then
3. **Module Organization** - Separate `.feature` files for each module
4. **Complete Gherkin** - Includes scenarios, data tables, tags, and scenario outlines

### Example

**Standard Test Case:**
```json
{
  "description": "Verify user login with valid credentials",
  "steps": ["Navigate to login", "Enter credentials", "Click login"],
  "expected_output": "User logged in successfully"
}
```

**BDD/Gherkin Output:**

```gherkin
Feature: User Login
  As a user
  I want to login to the system
  So that I can access my account

  Scenario: Successful login with valid credentials
    Given the user is on the login page
    When the user enters "john@example.com" as email
    And the user enters "SecurePass123" as password
    And the user clicks the login button
    Then the user should be redirected to dashboard
    And the user should see "Welcome back" message
```

### Java Step Definitions (.java files)

```java
package stepdefinitions;

import io.cucumber.java.en.Given;
import io.cucumber.java.en.When;
import io.cucumber.java.en.Then;

public class UserLoginStepDefinitions {
    
    @Given("the user is on the login page")
    public void theUserIsOnTheLoginPage() {
        throw new io.cucumber.java.PendingException("Step not yet implemented");
    }
    
    @When("the user enters {string} as email")
    public void theUserEntersAsEmail(String param0) {
        throw new io.cucumber.java.PendingException("Step not yet implemented");
    }
    
    @Then("the user should be redirected to dashboard")
    public void theUserShouldBeRedirectedToDashboard() {
        throw new io.cucumber.java.PendingException("Step not yet implemented");
    }
}
```

### Export Format

- **ZIP File** containing multiple `.feature` files
- **One file per module** (e.g., `user_authentication.feature`, `payment_processing.feature`)
- **Ready to use** with Cucumber, SpecFlow, Behave, Playwright

### Integration

```bash
# Extract the ZIP
unzip bdd_features_SESSION_ID.zip

# Copy to your test project
cp *.feature /path/to/your/project/features/

# Run with your BDD framework
cucumber  # or behave, or dotnet test, etc.
```

### Benefits

✅ **Standards Compliant** - Industry-standard Gherkin format
✅ **Business Readable** - Non-technical stakeholders can understand
✅ **Framework Ready** - Works with Cucumber, SpecFlow, Behave, Behat
✅ **Well Organized** - Module-based file structure
✅ **Complete** - Includes tags, data tables, scenario outlines

**See BDD_FEATURE_GUIDE.md for detailed documentation.**

---

## 🐛 Troubleshooting

### Common Issues

**1. Ollama not responding**
```bash
# Check if running
curl http://localhost:11434/api/tags

# Restart
pkill ollama
ollama serve

# Check models
ollama list
```

**2. Backend won't start - Missing modules**
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt --break-system-packages
```

**3. Port already in use**
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
uvicorn app.main:app --port 8001
```

**4. ChromaDB errors**
```bash
# Clear database
rm -rf backend/data/chromadb/*

# Restart backend
```

**5. Slow generation**
```bash
# Run optimizer
./optimize-speed.sh

# Or manually install faster model
ollama pull llama2:7b-chat-q4_0
```

**6. Can't access from other devices**
```bash
# Check firewall allows ports 3000 and 8000
# Verify same WiFi network
# Check IP address is correct
```

**7. Frontend proxy errors**
```bash
# Ensure backend is running first
# Check backend URL in frontend/package.json
```

### Getting Help

1. Check logs: `backend/logs/app.log`
2. Review documentation files
3. Test API: http://localhost:8000/api/docs
4. Check Ollama: `ollama ps`
5. Verify environment: `cat backend/.env`

---

## 📚 Documentation

| File | Description |
|------|-------------|
| **README.md** | This file - complete guide |
| **SETUP.md** | Detailed installation steps |
| **ARCHITECTURE.md** | System design and internals |
| **PROJECT_SUMMARY.md** | Quick reference |
| **PERFORMANCE_FIX_GUIDE.md** | Speed optimization |
| **NETWORK_AND_CONFIG_GUIDE.md** | Network access setup |
| **BDD_FEATURE_GUIDE.md** | BDD/Gherkin export guide |

---

## 🎯 Use Cases

### For Product Managers
- Convert PRDs to comprehensive test suites
- Validate requirements completeness
- Generate acceptance criteria

### For QA Engineers
- Rapid test case creation
- Coverage analysis
- Regression test suite generation

### For Developers
- Generate test scenarios from specs
- API endpoint testing
- Edge case identification

### For Business Analysts
- Requirement validation
- Gap analysis
- Documentation review

---

## 🚀 Production Deployment

### Environment Configuration

```env
# Production .env
DEBUG=false
LOG_LEVEL=WARNING

# Security
ALLOWED_ORIGINS=https://yourdomain.com

# Performance
OLLAMA_MODEL=llama2:7b-chat-q4_0
CHUNK_SIZE=800
TOP_K_RETRIEVAL=3
```

### Using Docker Compose

```bash
# Production deployment
docker-compose -f docker-compose.yml up -d

# With nginx reverse proxy
# Configure SSL/TLS certificates
# Set up domain name
```

### Monitoring

```bash
# View logs
docker-compose logs -f

# Check health
curl http://localhost:8000/api/v1/health

# Monitor Ollama
ollama ps
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create feature branch: `git checkout -b feature/AmazingFeature`
3. Commit changes: `git commit -m 'Add AmazingFeature'`
4. Push to branch: `git push origin feature/AmazingFeature`
5. Open Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

Built with amazing open-source technologies:
- [Ollama](https://ollama.ai) - Local LLM inference
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [React](https://reactjs.org/) - UI framework
- [LangChain](https://www.langchain.com/) - LLM orchestration

---

## 📞 Support

- 📖 **Documentation**: Read the included guides
- 🐛 **Issues**: Report bugs via GitHub Issues
- 💡 **Feature Requests**: Open a discussion
- 📧 **Contact**: [Your contact info]

---

## 🎉 Quick Start Summary

```bash
# 1. Setup Ollama
ollama serve &
ollama pull llama2:7b-chat-q4_0
ollama pull nomic-embed-text

# 2. Quick Setup
chmod +x quickstart.sh
./quickstart.sh

# 3. Optimize for Speed (Optional)
chmod +x optimize-speed.sh
./optimize-speed.sh

# 4. Start Servers
# Terminal 1:
cd backend && source venv/bin/activate && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2:
cd frontend && npm start

# 5. Access
# Same computer: http://localhost:3000
# Other devices: http://YOUR_IP:3000
```

# If Nothing Works — Complete Restart

### 0. update IP in frontend/.env
REACT_APP_API_URL=http://<Machine IP>:8000/api/v1

### 1. Stop everything
pkill ollama
pkill -f uvicorn
redis-cli shutdown

### 2. Restart Ollama (Terminal 1)
OLLAMA_NUM_PARALLEL=4 ollama serve

### 3. Restart Redis (Terminal 3)
redis-server

### 4. Restart Backend (Terminal 2)
cd backend && source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

### 5. Restart Worker (Terminal 4)
cd backend
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
rq worker testcase-generation --worker-class rq.worker.SimpleWorker --with-scheduler

### 6. Restart Frontend (Terminal 5)
cd frontend && rm -rf node_modules/.cache && npm start

### 7. Restart RQ-Dashboard (Terminal 6)
cd backend
rq-dashboard

### 8. Hard refresh browser

---

**🎊 Happy Testing! Built with ❤️ for QA Engineers**

*Generate comprehensive test cases in seconds, not hours.*
