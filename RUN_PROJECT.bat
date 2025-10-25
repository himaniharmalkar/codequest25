@echo off
title Code Quest - Quick Start
color 0A

echo.
echo  ╔═══════════════════════════════════════════╗
echo  ║           Code Quest Quick Start          ║
echo  ╚═══════════════════════════════════════════╝
echo.

REM Check if Python is installed
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ Python %PYTHON_VERSION% is installed
echo.

REM Check and install dependencies
echo [2/5] Checking dependencies...
python -c "import flask, jwt, bcrypt, flask_cors" >nul 2>&1
if errorlevel 1 (
    echo 📦 Installing required packages...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ ERROR: Failed to install dependencies
        echo.
        echo Try running: pip install --upgrade pip
        echo Then run this script again
        echo.
        pause
        exit /b 1
    )
    echo ✅ Dependencies installed successfully
) else (
    echo ✅ All dependencies are already installed
)
echo.

REM Create users.json if it doesn't exist
echo [3/5] Initializing database...
if not exist "users.json" (
    echo {} > users.json
    echo ✅ User database initialized
) else (
    echo ✅ User database already exists
)
echo.

echo [4/5] Starting servers...
echo.
echo 🚀 Starting Code Quest Backend Server...
echo.

REM Start backend in a new window
start "Code Quest Backend" cmd /k "echo Backend Server Running on http://127.0.0.1:5000 && echo. && echo Keep this window open! && echo. && python run.py"

REM Wait a moment for backend to start
timeout /t 5 /nobreak >nul

echo [5/5] Opening browser...
echo.

REM Open the application in default browser
start http://127.0.0.1:5000

echo ✅ Code Quest is now running!
echo.
echo 📋 Quick Access URLs:
echo • Homepage: http://127.0.0.1:5000
echo • Login: http://127.0.0.1:5000/login  
echo • Signup: http://127.0.0.1:5000/signup
echo.
echo 🔧 Server Information:
echo • Flask Application: http://127.0.0.1:5000
echo.
echo 📝 Next Steps:
echo 1. Create an account by clicking "Sign Up"
echo 2. Login with your credentials
echo 3. Start taking programming tests!
echo.
echo ⚠️  Important: Keep the server window open while using the application
echo.
echo Press any key to close this window...
pause >nul
