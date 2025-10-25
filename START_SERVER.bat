@echo off
echo ========================================
echo   Code Quest - Starting Server
echo ========================================
echo.

REM Kill any existing Python processes
echo Stopping any existing Python processes...
taskkill /F /IM python.exe /T 2>nul
timeout /t 2 /nobreak >nul

echo.
echo Starting Flask server on http://127.0.0.1:5000
echo Press CTRL+C to stop the server
echo.
echo ========================================

REM Start the Flask server
python run.py

pause
