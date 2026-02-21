@echo off
REM QA Test Case Generator - Backend Runner (Windows)

cd /d "%~dp0backend"

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if Ollama is running
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo Warning: Ollama doesn't seem to be running on port 11434
    echo Make sure Ollama is started before using the application
    echo.
)

echo Starting backend server...
echo API will be available at: http://localhost:8000
echo API docs: http://localhost:8000/docs
echo.

REM Start uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
