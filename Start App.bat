@echo off
setlocal enabledelayedexpansion
title Google Sheets Automation - Startup
cd /d "%~dp0"

echo ========================================================================
echo   Google Sheets Automation - Windows Startup (Was made by Oleh Datsyk)
echo ========================================================================
echo.

REM ------------------------------------------------------------------
REM 1. Check Python is installed
REM ------------------------------------------------------------------
echo [1/7] Checking for Python...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo [ERROR] Python was not found on your system.
    echo         Please install Python 3.12 or newer from:
    echo         https://www.python.org/downloads/
    echo         IMPORTANT: During installation, check "Add Python to PATH".
    echo.
    echo         See INSTRUCTION.md section 1 for a full walkthrough.
    echo.
    pause
    exit /b 1
)
for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PY_VERSION=%%v
echo       Found Python %PY_VERSION%
echo.

REM ------------------------------------------------------------------
REM 2. Check / create virtual environment
REM ------------------------------------------------------------------
echo [2/7] Checking virtual environment...
if not exist "venv\Scripts\activate.bat" (
    echo       No virtual environment found. Creating one now...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create the virtual environment.
        pause
        exit /b 1
    )
    echo       Virtual environment created.
) else (
    echo       Virtual environment already exists.
)
echo.

REM ------------------------------------------------------------------
REM 3. Activate virtual environment
REM ------------------------------------------------------------------
echo [3/7] Activating virtual environment...
call "venv\Scripts\activate.bat"
if errorlevel 1 (
    echo [ERROR] Failed to activate the virtual environment.
    pause
    exit /b 1
)
echo       Activated.
echo.

REM ------------------------------------------------------------------
REM 4. Install / verify dependencies
REM ------------------------------------------------------------------
echo [4/7] Installing dependencies (this can take a minute the first time)...
python -m pip install --upgrade pip --quiet
python -m pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies. Check your internet connection.
    pause
    exit /b 1
)
echo       Dependencies installed.
echo.

REM ------------------------------------------------------------------
REM 5. Verify .env file
REM ------------------------------------------------------------------
echo [5/7] Checking for .env configuration file...
if not exist ".env" (
    echo       No .env file found. Creating one from .env.example...
    copy ".env.example" ".env" >nul
    echo.
    echo       -----------------------------------------------------
    echo       IMPORTANT: A new .env file was created for you.
    echo       Open it in VS Code and add your OpenAI API key and
    echo       Google credentials before using AI or Sheets features.
    echo       See INSTRUCTION.md sections 9-11 for help.
    echo       -----------------------------------------------------
    echo.
) else (
    echo       .env file found.
)

findstr /C:"sk-your-openai-api-key-here" ".env" >nul
if not errorlevel 1 (
    echo.
    echo       [WARNING] Your OpenAI API key still looks like the placeholder.
    echo                 AI features will not work until you set a real key
    echo                 in the .env file. See INSTRUCTION.md section 10.
    echo.
)
if not exist "credentials\client_secret.json" (
    echo.
    echo       [WARNING] Google credentials file not found at
    echo                 credentials\client_secret.json
    echo                 Google Sheets features will not work until you
    echo                 complete setup. See INSTRUCTION.md section 11.
    echo.
)
echo.

REM ------------------------------------------------------------------
REM 6. Start the application
REM ------------------------------------------------------------------
echo [6/7] Starting the application...
echo       Once started, open your browser to:  http://localhost:8000/docs
echo       Press CTRL+C in this window to stop the server.
echo.
echo [7/7] Launching Uvicorn server...
echo ============================================================
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

if errorlevel 1 (
    echo.
    echo ============================================================
    echo [ERROR] The application exited with an error.
    echo         Review the messages above for details.
    echo         See INSTRUCTION.md section 21-22 for common fixes.
    echo ============================================================
    pause
    exit /b 1
)

echo.
echo Application stopped.
pause
