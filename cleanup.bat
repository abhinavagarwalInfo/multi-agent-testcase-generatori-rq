@echo off
REM ##############################################################################
REM QA Test Case Generator - Cleanup Script (Windows)
REM 
REM This script cleans up:
REM - Backend data (uploads, exports, ChromaDB)
REM - Backend logs
REM - Python virtual environment
REM - Python cache files
REM - Node modules (optional)
REM
REM Usage:
REM   cleanup.bat
REM   cleanup.bat --all
REM
REM Options:
REM   --all    Also remove node_modules
REM ##############################################################################

setlocal enabledelayedexpansion

REM Get script directory
set "SCRIPT_DIR=%~dp0"
set "BACKEND_DIR=%SCRIPT_DIR%backend"
set "FRONTEND_DIR=%SCRIPT_DIR%frontend"

echo ================================================
echo    QA Test Case Generator - Cleanup Script
echo ================================================
echo.

echo Calculating current storage usage...
echo.

REM Calculate sizes (simplified for Windows)
echo Current Storage:
if exist "%BACKEND_DIR%\data\uploads" (
    echo   Uploads:      [Present]
) else (
    echo   Uploads:      [Not Found]
)

if exist "%BACKEND_DIR%\data\exports" (
    echo   Exports:      [Present]
) else (
    echo   Exports:      [Not Found]
)

if exist "%BACKEND_DIR%\data\chroma_db" (
    echo   ChromaDB:     [Present]
) else (
    echo   ChromaDB:     [Not Found]
)

if exist "%BACKEND_DIR%\logs" (
    echo   Logs:         [Present]
) else (
    echo   Logs:         [Not Found]
)

if exist "%BACKEND_DIR%\venv" (
    echo   Venv:         [Present]
) else (
    echo   Venv:         [Not Found]
)

if "%1"=="--all" (
    if exist "%FRONTEND_DIR%\node_modules" (
        echo   Node Modules: [Present]
    ) else (
        echo   Node Modules: [Not Found]
    )
)

echo.
set /p CONFIRM="Are you sure you want to clean up? (Y/N): "
if /i not "%CONFIRM%"=="Y" (
    echo Cleanup cancelled.
    exit /b 1
)

echo.
echo Starting cleanup...
echo.

REM ==================== BACKEND CLEANUP ====================
echo [Backend Cleanup]
echo.

REM Clean uploads
if exist "%BACKEND_DIR%\data\uploads" (
    echo Clearing uploads...
    rd /s /q "%BACKEND_DIR%\data\uploads" 2>nul
    mkdir "%BACKEND_DIR%\data\uploads"
    echo [OK] Cleared uploads directory
) else (
    echo [SKIP] Uploads directory not found
)

REM Clean exports
if exist "%BACKEND_DIR%\data\exports" (
    echo Clearing exports...
    rd /s /q "%BACKEND_DIR%\data\exports" 2>nul
    mkdir "%BACKEND_DIR%\data\exports"
    echo [OK] Cleared exports directory
) else (
    echo [SKIP] Exports directory not found
)

REM Clean ChromaDB
if exist "%BACKEND_DIR%\data\chroma_db" (
    echo Clearing ChromaDB...
    rd /s /q "%BACKEND_DIR%\data\chroma_db" 2>nul
    echo [OK] Cleared ChromaDB data
) else (
    echo [SKIP] ChromaDB directory not found
)

REM Clean logs
if exist "%BACKEND_DIR%\logs" (
    echo Clearing logs...
    del /q "%BACKEND_DIR%\logs\*.*" 2>nul
    echo [OK] Cleared log files
) else (
    echo [SKIP] Logs directory not found
)

REM Clean Python cache
echo Cleaning Python cache files...
for /d /r "%BACKEND_DIR%" %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
del /s /q "%BACKEND_DIR%\*.pyc" 2>nul
del /s /q "%BACKEND_DIR%\*.pyo" 2>nul
for /d /r "%BACKEND_DIR%" %%d in (*.egg-info) do @if exist "%%d" rd /s /q "%%d"
echo [OK] Cleared Python cache files

REM Clean virtual environment
if exist "%BACKEND_DIR%\venv" (
    echo Removing virtual environment...
    rd /s /q "%BACKEND_DIR%\venv"
    echo [OK] Removed virtual environment
) else (
    echo [SKIP] Virtual environment not found
)

echo.

REM ==================== FRONTEND CLEANUP (Optional) ====================
if "%1"=="--all" (
    echo [Frontend Cleanup - --all flag detected]
    echo.
    
    if exist "%FRONTEND_DIR%\node_modules" (
        echo Removing node_modules...
        rd /s /q "%FRONTEND_DIR%\node_modules"
        echo [OK] Removed node_modules
    ) else (
        echo [SKIP] node_modules not found
    )
    
    if exist "%FRONTEND_DIR%\.next" (
        rd /s /q "%FRONTEND_DIR%\.next"
        echo [OK] Cleared Next.js cache
    )
    
    if exist "%FRONTEND_DIR%\build" (
        rd /s /q "%FRONTEND_DIR%\build"
        echo [OK] Cleared build directory
    )
    
    echo.
)

echo ================================================
echo          Cleanup Completed Successfully!
echo ================================================
echo.

echo Next Steps:
echo.
echo 1. Recreate virtual environment:
echo    cd backend
echo    python -m venv venv
echo    venv\Scripts\activate
echo    pip install -r requirements.txt
echo.

if "%1"=="--all" (
    echo 2. Reinstall frontend dependencies:
    echo    cd frontend
    echo    npm install
    echo.
)

echo Your project is now clean and ready to share! 
echo.

pause
