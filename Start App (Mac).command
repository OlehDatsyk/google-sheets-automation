#!/usr/bin/env bash
# ============================================================
#   Google Sheets Automation - macOS Startup
#   Double-click this file (after allowing it in System
#   Settings) to install, configure, and launch the app.
# ============================================================

# Always run from the folder this script lives in.
cd "$(dirname "$0")" || exit 1

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "======================================================================"
echo "  Google Sheets Automation - macOS Startup (Was made by Oleh Datsyk)"
echo "======================================================================"
echo

fail() {
    echo -e "${RED}[ERROR]${NC} $1"
    echo
    echo "Press Enter to close this window..."
    read -r
    exit 1
}

# ------------------------------------------------------------------
# 1. Check Python is installed
# ------------------------------------------------------------------
echo "[1/7] Checking for Python..."
if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="python3"
else
    fail "Python was not found. Install Python 3.12+ from https://www.python.org/downloads/ \
or 'brew install python@3.12', then re-run this script. See INSTRUCTION.md section 1."
fi
PY_VERSION=$($PYTHON_BIN --version 2>&1)
echo "      Found $PY_VERSION"
echo

# ------------------------------------------------------------------
# 2. Check / create virtual environment
# ------------------------------------------------------------------
echo "[2/7] Checking virtual environment..."
if [ ! -f "venv/bin/activate" ]; then
    echo "      No virtual environment found. Creating one now..."
    $PYTHON_BIN -m venv venv || fail "Failed to create the virtual environment."
    echo "      Virtual environment created."
else
    echo "      Virtual environment already exists."
fi
echo

# ------------------------------------------------------------------
# 3. Activate virtual environment
# ------------------------------------------------------------------
echo "[3/7] Activating virtual environment..."
# shellcheck disable=SC1091
source venv/bin/activate || fail "Failed to activate the virtual environment."
echo "      Activated."
echo

# ------------------------------------------------------------------
# 4. Install / verify dependencies
# ------------------------------------------------------------------
echo "[4/7] Installing dependencies (this can take a minute the first time)..."
python -m pip install --upgrade pip --quiet
python -m pip install -r requirements.txt --quiet || fail "Failed to install dependencies. Check your internet connection."
echo "      Dependencies installed."
echo

# ------------------------------------------------------------------
# 5. Verify .env file
# ------------------------------------------------------------------
echo "[5/7] Checking for .env configuration file..."
if [ ! -f ".env" ]; then
    echo "      No .env file found. Creating one from .env.example..."
    cp ".env.example" ".env"
    echo
    echo -e "      ${YELLOW}-----------------------------------------------------${NC}"
    echo -e "      ${YELLOW}IMPORTANT: A new .env file was created for you.${NC}"
    echo "      Open it in VS Code and add your OpenAI API key and"
    echo "      Google credentials before using AI or Sheets features."
    echo "      See INSTRUCTION.md sections 9-11 for help."
    echo -e "      ${YELLOW}-----------------------------------------------------${NC}"
    echo
else
    echo "      .env file found."
fi

if grep -q "sk-your-openai-api-key-here" ".env" 2>/dev/null; then
    echo
    echo -e "      ${YELLOW}[WARNING]${NC} Your OpenAI API key still looks like the placeholder."
    echo "                AI features will not work until you set a real key"
    echo "                in the .env file. See INSTRUCTION.md section 10."
    echo
fi
if [ ! -f "credentials/client_secret.json" ]; then
    echo
    echo -e "      ${YELLOW}[WARNING]${NC} Google credentials file not found at"
    echo "                credentials/client_secret.json"
    echo "                Google Sheets features will not work until you"
    echo "                complete setup. See INSTRUCTION.md section 11."
    echo
fi
echo

# ------------------------------------------------------------------
# 6/7. Start the application
# ------------------------------------------------------------------
echo "[6/7] Starting the application..."
echo -e "      Once started, open your browser to: ${GREEN}http://localhost:8000/docs${NC}"
echo "      Press CTRL+C in this window to stop the server."
echo
echo "[7/7] Launching Uvicorn server..."
echo "============================================================"
echo

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
STATUS=$?

if [ $STATUS -ne 0 ]; then
    echo
    echo "============================================================"
    echo -e "${RED}[ERROR]${NC} The application exited with an error (code $STATUS)."
    echo "        Review the messages above for details."
    echo "        See INSTRUCTION.md sections 21-22 for common fixes."
    echo "============================================================"
    echo "Press Enter to close this window..."
    read -r
    exit 1
fi

echo
echo "Application stopped. Press Enter to close this window..."
read -r
