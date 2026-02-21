@echo off
REM QA Test Case Generator - Frontend Runner (Windows)

cd /d "%~dp0frontend"

REM Check if node_modules exists
if not exist "node_modules" (
    echo Error: node_modules not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

echo Starting frontend development server...
echo Application will be available at: http://localhost:3000
echo.

REM Start React development server
call npm start
