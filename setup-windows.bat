@echo off
REM Orion AI - Windows Quick Start Script
echo.
echo ============================================
echo   Orion AI - Windows Quick Start
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://www.python.org/
    pause
    exit /b 1
)
echo [OK] Python found

REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js 20+ from https://nodejs.org/
    pause
    exit /b 1
)
echo [OK] Node.js found

REM Check Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Docker is not installed
    echo You will need to install PostgreSQL and Qdrant manually
    echo.
) else (
    echo [OK] Docker found
    echo.
    echo Starting PostgreSQL and Qdrant with Docker...
    docker-compose up -d postgres qdrant
    echo Waiting for services to start...
    timeout /t 10 /nobreak >nul
)

REM Setup Backend
echo.
echo ============================================
echo   Setting up Backend...
echo ============================================
echo.

cd backend

REM Create .env if not exists
if not exist .env (
    echo Creating .env file...
    copy .env.example .env
    echo.
    echo [IMPORTANT] Please edit backend\.env and add your GEMINI_API_KEY
    echo Get your key from: https://aistudio.google.com/app/apikey
    echo.
    notepad .env
)

REM Create virtual environment
if not exist venv (
    echo Creating Python virtual environment...
    python -m venv venv
)

REM Activate and install dependencies
echo Installing Python packages...
call venv\Scripts\activate.bat
pip install -r requirements.txt

echo.
echo Backend setup complete!
echo.

cd ..

REM Setup Frontend
echo ============================================
echo   Setting up Frontend...
echo ============================================
echo.

cd frontend

echo Installing Node packages...
call npm install

echo.
echo Frontend setup complete!
echo.

cd ..

echo.
echo ============================================
echo   Setup Complete!
echo ============================================
echo.
echo To start the application:
echo.
echo 1. Open Terminal 1 (Backend):
echo    cd backend
echo    venv\Scripts\activate
echo    uvicorn app.main:app --reload
echo.
echo 2. Open Terminal 2 (Frontend):
echo    cd frontend
echo    npm run dev
echo.
echo 3. Open browser:
echo    Chat: http://localhost:3000
echo    Admin: http://localhost:3000/admin
echo.
echo Don't forget to:
echo - Add your GEMINI_API_KEY to backend\.env
echo - Create admin account at http://localhost:8000/docs
echo - Upload documents via Admin Panel
echo.
pause
