# 🎉 QA Test Case Generator - Version 1.1.0 Release

**Release Date:** February 11, 2026  
**Compatibility:** Windows 10/11, macOS 10.15+, Linux (Ubuntu 20.04+, Debian 11+, Fedora 35+)

---

## 📦 What's in This Release

This is a **complete, ready-to-use** package with:
- ✅ Full cross-platform support (Windows, macOS, Linux)
- ✅ All bug fixes applied
- ✅ Automated setup scripts
- ✅ Convenience run scripts
- ✅ Complete documentation (HTML & PDF)

---

## 🚀 Quick Start

### Step 1: Extract the Archive

**Windows:**
```
Right-click qa-testcase-generator.zip → Extract All
```

**macOS/Linux:**
```bash
unzip qa-testcase-generator.zip
cd qa-testcase-generator
```

### Step 2: Run Automated Setup

**macOS/Linux:**
```bash
chmod +x setup.sh
./setup.sh
```

**Windows:**
```cmd
setup.bat
```

The setup script will:
- ✅ Check all prerequisites (Python, Node.js, Ollama)
- ✅ Create Python virtual environment
- ✅ Install all backend dependencies
- ✅ Install all frontend dependencies
- ✅ Download Ollama models (llama2:7b-chat-q4_0, nomic-embed-text)
- ✅ Create data directories
- ✅ Generate .env configuration file

### Step 3: Start the Application

**macOS/Linux:**
```bash
# Terminal 1 - Backend
./run-backend.sh

# Terminal 2 - Frontend
./run-frontend.sh
```

**Windows:**
```cmd
# Terminal 1 - Backend
run-backend.bat

# Terminal 2 - Frontend
run-frontend.bat
```

### Step 4: Access the Application

Open your browser to: **http://localhost:3000**

---

## 📋 Prerequisites

Before running setup, ensure you have:

### All Platforms
- **Python 3.9+** - [python.org](https://www.python.org/downloads/)
- **Node.js 16+** - [nodejs.org](https://nodejs.org/)
- **Ollama** - [ollama.ai](https://ollama.ai/)

### Installation Links

**macOS:**
```bash
# Using Homebrew
brew install python node ollama
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv nodejs npm
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
- Python: [python.org/downloads](https://www.python.org/downloads/) - ✅ Check "Add to PATH"
- Node.js: [nodejs.org](https://nodejs.org/)
- Ollama: [ollama.ai/download/windows](https://ollama.ai/download/windows)

---

## 🆕 What's New in Version 1.1.0

### Major Additions

#### 1. Cross-Platform Support
- ✅ Full Windows 10/11 compatibility
- ✅ macOS (Intel & Apple Silicon) support
- ✅ Linux (Ubuntu, Debian, Fedora) support
- ✅ Platform-specific setup scripts
- ✅ Platform-specific run scripts

#### 2. Automated Setup
- **setup.sh** - One-command setup for macOS/Linux
- **setup.bat** - One-command setup for Windows
- Checks prerequisites, installs dependencies, downloads models

#### 3. Convenience Scripts
- **run-backend.sh** / **run-backend.bat** - Start backend server
- **run-frontend.sh** / **run-frontend.bat** - Start frontend dev server
- Automatic virtual environment activation
- Connectivity checks

#### 4. Professional Documentation
- **Architecture_Guide.html** - Beautiful, interactive HTML guide
- **Architecture_Guide.pdf** - PDF version for offline reading
- Complete technical documentation
- Diagrams, code examples, and flows

### Bug Fixes

#### 1. URL Processing Error ✅
- **Fixed:** "Constructor parameter should be str" error
- **Added:** URL validation (must start with http:// or https://)
- **Added:** Better error messages

#### 2. Favicon 404 Error ✅
- **Fixed:** Annoying 404 errors in backend logs
- **Added:** `/favicon.ico` endpoint

#### 3. BDD Export 422 Error ✅
- **Fixed:** "422 Unprocessable Entity" on BDD export
- **Simplified:** Request validation
- **Improved:** Error handling

---

## 📁 Project Structure

```
qa-testcase-generator/
│
├── setup.sh                      # Mac/Linux setup script
├── setup.bat                     # Windows setup script
├── run-backend.sh                # Mac/Linux backend runner
├── run-backend.bat               # Windows backend runner
├── run-frontend.sh               # Mac/Linux frontend runner
├── run-frontend.bat              # Windows frontend runner
│
├── Architecture_Guide.html       # Interactive HTML guide
├── Architecture_Guide.pdf        # PDF documentation
├── CHANGELOG.md                  # Version history
├── README.md                     # Main documentation
│
├── backend/                      # Python FastAPI backend
│   ├── app/
│   │   ├── agents/               # Multi-agent system
│   │   ├── models/               # Data models
│   │   └── main.py               # API server
│   ├── data/                     # Storage directories
│   ├── requirements.txt          # Python dependencies
│   └── .env                      # Configuration (auto-generated)
│
└── frontend/                     # React frontend
    ├── src/
    │   ├── components/           # UI components
    │   ├── services/             # API services
    │   └── App.js                # Main app
    ├── package.json              # Node dependencies
    └── public/                   # Static assets
```

---

## 🎯 Features

### Multi-Format Input
- 📝 Text (requirements, PRDs, specifications)
- 📄 PDF documents
- 📃 Word documents (.docx)
- 🖼️ Images (with OCR)
- 🔗 URLs (web scraping)
- 🎨 Figma designs

### Intelligent Test Generation
- ✅ Positive test cases
- ❌ Negative test cases
- ⚠️ Corner/edge cases
- 🎯 Smart prioritization
- 🔄 Deduplication
- ✨ RAG-powered context awareness

### Export Formats
- 📊 Excel (formatted)
- 📄 CSV (simple)
- 🥒 BDD/Gherkin (Cucumber/SpecFlow)

### Advanced Features
- 🧠 RAG using ChromaDB
- 🔒 100% local processing
- ⚙️ Configurable generation
- 🌐 Network accessible
- 📱 Mobile responsive

---

## 📖 Documentation

### For Users
1. **README.md** - Getting started, features, usage
2. **Architecture_Guide.html** - Technical deep dive (open in browser)
3. **Architecture_Guide.pdf** - Printable version

### For Developers
1. **CHANGELOG.md** - Version history and changes
2. **Architecture_Guide.html** - System architecture, agent communication, RAG implementation

### API Documentation
- **Auto-generated:** http://localhost:8000/docs
- Interactive Swagger UI
- Try API endpoints directly

---

## ⚡ Performance Tips

For faster generation (3-4x speed improvement):
```bash
# The optimized model is already configured in setup
# Model: llama2:7b-chat-q4_0 (quantized for speed)
```

---

## 🐛 Troubleshooting

### Issue: Setup script won't run (Mac/Linux)
```bash
chmod +x setup.sh
./setup.sh
```

### Issue: Ollama not found
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama
# Mac: brew services start ollama
# Linux: systemctl start ollama
# Windows: Check system tray
```

### Issue: Port already in use
```bash
# Kill process on port 8000 (backend)
# Mac/Linux: lsof -ti:8000 | xargs kill -9
# Windows: netstat -ano | findstr :8000

# Kill process on port 3000 (frontend)
# Mac/Linux: lsof -ti:3000 | xargs kill -9
# Windows: netstat -ano | findstr :3000
```

### Issue: Python/Node not found
Make sure you added them to PATH during installation:
- **Python:** Check "Add Python to PATH" during install
- **Node.js:** Automatically adds to PATH
- **Restart terminal** after installation

---

## ✅ Verification Checklist

After setup, verify:
- [ ] Backend starts: `./run-backend.sh` or `run-backend.bat`
- [ ] Frontend starts: `./run-frontend.sh` or `run-frontend.bat`
- [ ] Can access http://localhost:3000
- [ ] Can upload PDF file
- [ ] Can generate test cases
- [ ] Can export to Excel
- [ ] Can export to BDD (no 422 error)
- [ ] No favicon 404 errors in logs

---

## 🌐 Network Access

To access from other devices on your network:

### Find Your IP Address

**macOS/Linux:**
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
# or
ip addr show
```

**Windows:**
```cmd
ipconfig
# Look for "IPv4 Address"
```

### Access URL
```
http://YOUR_IP:3000
```

Example: `http://192.168.1.100:3000`

---

## 📊 System Requirements

### Minimum
- **RAM:** 8 GB
- **Disk:** 5 GB free space
- **CPU:** 4 cores
- **OS:** Windows 10, macOS 10.15, Ubuntu 20.04

### Recommended
- **RAM:** 16 GB
- **Disk:** 10 GB free space
- **CPU:** 8 cores
- **GPU:** Optional (for faster LLM inference)

---

## 🔄 Updating

To update to a newer version:
1. Backup your data: `cp -r backend/data backend_data_backup`
2. Extract new version
3. Restore data: `cp -r backend_data_backup/* backend/data/`
4. Run setup script again

---

## 📞 Support

### Documentation
- Check `README.md` for detailed instructions
- Read `CHANGELOG.md` for known issues
- Review `Architecture_Guide.html` for technical details

### Logs
- Backend logs: `backend/logs/app.log`
- Check console output from both terminals

### Debug Endpoint
```
http://localhost:8000/api/v1/debug/session/{session_id}
```

---

## 🎉 Getting Started

1. **Extract** the archive
2. **Run** `setup.sh` (Mac/Linux) or `setup.bat` (Windows)
3. **Start** backend: `./run-backend.sh` or `run-backend.bat`
4. **Start** frontend: `./run-frontend.sh` or `run-frontend.bat`
5. **Open** http://localhost:3000
6. **Generate** test cases!

---

## 🌟 Key Benefits

- 🚀 **Fast Setup** - One command to install everything
- 🔒 **Private** - All data stays local, no cloud
- 🎯 **Smart** - RAG-powered context awareness
- 📱 **Accessible** - Use from any device on network
- 🥒 **BDD Ready** - Export to Cucumber/SpecFlow
- 📚 **Well Documented** - Complete guides included

---

**Enjoy generating high-quality test cases with AI!** 🧪✨

For the complete technical architecture, open `Architecture_Guide.html` in your browser.

---

**Version:** 1.1.0  
**Released:** February 11, 2026  
**License:** MIT  
**Built with:** FastAPI, React, Ollama, ChromaDB
...