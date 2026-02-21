@echo off
REM QA Test Case Generator - Setup Script for Windows
REM This script automates the installation and setup process

echo ==================================
echo QA Test Case Generator - Setup
echo Platform: Windows
echo ==================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3 is not installed
    echo Please install Python 3.8 or higher from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% found
echo.

REM Check Node.js
echo Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed
    echo Please install Node.js 16+ from https://nodejs.org/
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('node --version') do set NODE_VERSION=%%i
echo [OK] Node.js %NODE_VERSION% found
echo.

REM Check npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm is not installed
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('npm --version') do set NPM_VERSION=%%i
echo [OK] npm %NPM_VERSION% found
echo.

REM Check Ollama
echo Checking Ollama installation...
ollama --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Ollama is not installed
    echo Ollama is required for LLM functionality.
    echo.
    echo To install Ollama:
    echo   Visit: https://ollama.ai/download/windows
    echo.
    choice /C YN /M "Continue without Ollama"
    if errorlevel 2 exit /b 1
) else (
    echo [OK] Ollama found
)
echo.

REM Check Tesseract
echo Checking Tesseract OCR...
tesseract --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Tesseract OCR is not installed
    echo Tesseract is required for image processing.
    echo.
    echo To install Tesseract:
    echo   Download from: https://github.com/UB-Mannheim/tesseract/wiki
    echo   Add to PATH after installation
    echo.
    choice /C YN /M "Continue without Tesseract"
    if errorlevel 2 exit /b 1
) else (
    echo [OK] Tesseract found
)
echo.

REM Setup Backend
echo ==================================
echo Setting up Backend...
echo ==================================
cd backend

REM Create virtual environment
echo Creating Python virtual environment...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment created

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing Python dependencies...
echo This may take a few minutes...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo [OK] Backend setup complete
echo.

REM Create data directories
echo Creating data directories...
if not exist "data\uploads" mkdir data\uploads
if not exist "data\exports" mkdir data\exports
if not exist "data\chromadb" mkdir data\chromadb
if not exist "logs" mkdir logs
echo [OK] Data directories created
echo.

REM Setup Frontend
echo ==================================
echo Setting up Frontend...
echo ==================================
cd ..\frontend

REM Install npm dependencies
echo Installing Node.js dependencies...
echo This may take a few minutes...
call npm install
if errorlevel 1 (
    echo [ERROR] Failed to install frontend dependencies
    pause
    exit /b 1
)

echo [OK] Frontend setup complete
echo.

REM Pull Ollama models
cd ..
ollama --version >nul 2>&1
if not errorlevel 1 (
    echo ==================================
    echo Downloading Ollama Models...
    echo ==================================
    echo This may take a few minutes...
    
    echo Pulling llama2:7b-chat-q4_0...
    ollama pull llama2:7b-chat-q4_0
    
    echo Pulling nomic-embed-text...
    ollama pull nomic-embed-text
    
    echo [OK] Ollama models downloaded
    echo.
)

REM Create .env file if it doesn't exist
if not exist "backend\.env" (
    echo Creating .env file...
    (
        echo # Application Settings
        echo APP_NAME=QA Test Case Generator
        echo APP_VERSION=1.0.0
        echo.
        echo # Ollama Settings
        echo OLLAMA_BASE_URL=http://localhost:11434
        echo OLLAMA_MODEL=llama2:7b-chat-q4_0
        echo EMBEDDING_MODEL=nomic-embed-text
        echo.
        echo # ChromaDB Settings
        echo CHROMADB_PATH=./data/chromadb
        echo CHROMADB_COLLECTION=qa_documents
        echo.
        echo # Processing Settings
        echo CHUNK_SIZE=800
        echo CHUNK_OVERLAP=150
        echo TOP_K_RETRIEVAL=3
        echo.
        echo # File Settings
        echo UPLOAD_DIR=./data/uploads
        echo EXPORT_DIR=./data/exports
        echo MAX_UPLOAD_SIZE=52428800
        echo.
        echo # Figma (Optional^)
        echo FIGMA_ACCESS_TOKEN=
    ) > backend\.env
    echo [OK] .env file created
)

echo.
echo ==================================
echo Setup Complete!
echo ==================================
echo.
echo To start the application:
echo.
echo Terminal 1 (Backend^):
echo   cd backend
echo   venv\Scripts\activate
echo   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
echo.
echo Terminal 2 (Frontend^):
echo   cd frontend
echo   npm start
echo.
echo Then open: http://localhost:3000
echo.
echo You can also use the convenience scripts:
echo   run-backend.bat   (start backend^)
echo   run-frontend.bat  (start frontend^)
echo.
pause
