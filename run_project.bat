@echo off
echo ==================================================
echo   AMAZON GEN-AI PROJECT - AUTO INSTALLER
echo ==================================================
echo.

:: 1. Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo CRITICAL ERROR: Python is not installed or not in PATH.
    echo Please install Python from python.org and check "Add to PATH".
    pause
    exit
)

:: 2. Create a Virtual Environment (Fixes the "Fatal Error")
if not exist "venv" (
    echo [1/3] Creating isolated Python environment...
    python -m venv venv
)

:: 3. Activate the Environment
call venv\Scripts\activate

:: 4. Install Libraries (Gradio Client for Free AI)
echo [2/3] Installing Free AI tools...
python -m pip install --upgrade pip
pip install fastapi uvicorn python-multipart gradio_client

:: 5. Start the Server
echo.
echo [3/3] STARTING SERVER...
echo ==================================================
echo   Open your website (index.html) now!
echo   Server is running on: http://127.0.0.1:8000
echo ==================================================
python backend.py
pause