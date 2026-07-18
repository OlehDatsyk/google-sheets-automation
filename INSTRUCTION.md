# INSTRUCTION.md - Complete Beginner's Setup Guide

Welcome! This guide assumes you have **never** used Python, Visual Studio
Code, Git, FastAPI, the OpenAI API, n8n, Zapier, or Make before. Follow the
steps in order - don't skip ahead. Every step includes exact commands and
what you should expect to see.

> 📸 Wherever you see `[SCREENSHOT: ...]`, imagine a picture of that exact
> screen. Your own screen will look the same (version numbers may differ
> slightly).

---

## Table of Contents

1. [Installing Python](#1-installing-python)
2. [Installing Visual Studio Code](#2-installing-visual-studio-code)
3. [Installing Git](#3-installing-git)
4. [Installing required VS Code extensions](#4-installing-required-vs-code-extensions)
5. [Opening the project](#5-opening-the-project)
6. [Creating a virtual environment](#6-creating-a-virtual-environment)
7. [Activating the virtual environment](#7-activating-the-virtual-environment)
8. [Installing dependencies](#8-installing-dependencies)
9. [Creating the .env file](#9-creating-the-env-file)
10. [Obtaining OpenAI API keys](#10-obtaining-openai-api-keys)
11. [Setting up Google Cloud](#11-setting-up-google-cloud)
12. [Setting up a Telegram Bot (optional)](#12-setting-up-a-telegram-bot-optional)
13. [Setting up a Discord Bot (optional)](#13-setting-up-a-discord-bot-optional)
14. [Configuring OAuth credentials](#14-configuring-oauth-credentials)
15. [Running the application](#15-running-the-application)
16. [Running the automation workflows](#16-running-the-automation-workflows)
17. [Importing the n8n workflow](#17-importing-the-n8n-workflow)
18. [Importing the Zapier workflow](#18-importing-the-zapier-workflow)
19. [Importing the Make scenario](#19-importing-the-make-scenario)
20. [Testing every feature](#20-testing-every-feature)
21. [Common errors](#21-common-errors)
22. [Troubleshooting](#22-troubleshooting)
23. [Project architecture](#23-project-architecture)
24. [Folder structure](#24-folder-structure)
25. [FAQ](#25-faq)
26. [Security best practices](#26-security-best-practices)
27. [Next learning steps](#27-next-learning-steps)

---

## 1. Installing Python

This project requires **Python 3.12 or newer**.

### Windows

1. Go to <https://www.python.org/downloads/>.
2. Click the yellow **Download Python 3.x.x** button.
3. Run the downloaded installer.
4. **Critical:** On the first installer screen, check the box
   **"Add python.exe to PATH"** at the bottom before clicking Install.
   `[SCREENSHOT: Python installer with "Add python.exe to PATH" checked]`
5. Click **Install Now** and wait for it to finish.
6. Click **Close**.

### macOS

1. Go to <https://www.python.org/downloads/> and download the macOS installer,
   **or** if you have [Homebrew](https://brew.sh/) installed, run:
   ```bash
   brew install python@3.12
   ```
2. Run the downloaded `.pkg` installer and follow the prompts (Next -> Next -> Install).

### Verify the installation

Open a terminal (see [Section 15](#15-running-the-application) for how) and run:

```bash
python --version
```

**Expected output:**
```
Python 3.12.x
```

> If you see `command not found` on macOS, try `python3 --version` instead.
> If you see nothing or an older version on Windows, restart your computer
> and try again (PATH changes need a restart to take effect).

---

## 2. Installing Visual Studio Code

1. Go to <https://code.visualstudio.com/>.
2. Click **Download** for your operating system.
3. Run the installer:
   - **Windows:** double-click the `.exe`, accept the agreement, keep all
     default options checked (especially "Add to PATH"), click **Next**
     through to **Install**.
   - **macOS:** open the downloaded `.zip`, drag `Visual Studio Code.app`
     into your **Applications** folder.
4. Launch VS Code.

`[SCREENSHOT: VS Code welcome screen on first launch]`

---

## 3. Installing Git

Git lets you download (clone) this project and track changes.

### Windows

1. Go to <https://git-scm.com/download/win> (download starts automatically).
2. Run the installer, keeping all default options, clicking **Next** through
   every screen, then **Install**.

### macOS

Open **Terminal** (press `Cmd+Space`, type `Terminal`, press Enter) and run:

```bash
git --version
```

If Git isn't installed, macOS will prompt you to install the **Command Line
Developer Tools** - click **Install** and wait for it to finish.

### Verify

```bash
git --version
```

**Expected output:**
```
git version 2.4x.x
```

---

## 4. Installing required VS Code extensions

1. Open VS Code.
2. Click the **Extensions** icon in the left sidebar (looks like four squares).
3. Search for and install each of the following:

| Extension | Publisher | Purpose |
|-----------|-----------|---------|
| Python | Microsoft | Python language support, debugging, virtual environments |
| Pylance | Microsoft | Fast, smart Python autocomplete |
| REST Client | Huachao Mao | Send HTTP requests directly from VS Code (optional but handy) |

`[SCREENSHOT: VS Code Extensions panel with "Python" installed]`

> This project already includes a `.vscode/extensions.json` file - VS Code
> may show you a popup saying **"This workspace has extension
> recommendations"** with an **Install All** button. You can simply click
> that instead of searching manually.

---

## 5. Opening the project

### Option A - You already have the project folder

1. In VS Code, go to **File -> Open Folder...**
2. Select the `google-sheets-automation` folder.
3. Click **Select Folder** (Windows) / **Open** (macOS).

### Option B - Cloning from GitHub

Open a terminal (**Terminal -> New Terminal** in VS Code) and run:

```bash
git clone https://github.com/your-username/google-sheets-automation.git
cd google-sheets-automation
code .
```

The last command reopens the folder in VS Code.

`[SCREENSHOT: VS Code Explorer sidebar showing the project's file tree]`

---

## 6. Creating a virtual environment

A **virtual environment** is an isolated folder that keeps this project's
Python packages separate from everything else on your computer.

Open a terminal inside VS Code: **Terminal -> New Terminal**.

```bash
python -m venv venv
```

**Expected output:** no output; after a few seconds you'll see a new `venv/`
folder appear in the Explorer sidebar.

> macOS users: if `python` isn't recognized, use `python3 -m venv venv`.

---

## 7. Activating the virtual environment

You must activate the virtual environment **every time** you open a new
terminal to work on this project.

### Windows (Command Prompt / PowerShell)

```bash
venv\Scripts\activate
```

### macOS / Linux

```bash
source venv/bin/activate
```

**Expected output:** your terminal prompt now starts with `(venv)`, e.g.:

```
(venv) C:\projects\google-sheets-automation>
```

> If PowerShell shows a script-execution error, run this once:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then try activating again.

---

## 8. Installing dependencies

With the virtual environment activated:

```bash
pip install -r requirements.txt
```

**Expected output (abbreviated):**
```
Collecting fastapi==0.115.6
...
Successfully installed fastapi-0.115.6 uvicorn-0.34.0 pydantic-2.10.4 ...
```

This installs FastAPI, Uvicorn, the Google API client, the OpenAI SDK, and
everything else the project needs - nothing more.

---

## 9. Creating the .env file

The `.env` file stores your secret API keys and configuration. It is never
uploaded to GitHub (it's listed in `.gitignore`).

```bash
cp .env.example .env # macOS/Linux
copy .env.example .env # Windows
```

Open `.env` in VS Code (click it in the Explorer sidebar) and you'll see:

```env
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-4.1-mini
GOOGLE_CLIENT_SECRET_FILE=credentials/client_secret.json
GOOGLE_TOKEN_FILE=credentials/token.json
...
```

You'll fill in the real values in the next two sections.

---

## 10. Obtaining OpenAI API keys

1. Go to <https://platform.openai.com/signup> and create an account (or log
   in if you already have one).
2. Go to <https://platform.openai.com/api-keys>.
3. Click **+ Create new secret key**.
4. Give it a name, e.g. `google-sheets-automation`.
5. Click **Create secret key**.
6. **Copy the key immediately** - it starts with `sk-` and is only shown once.

`[SCREENSHOT: OpenAI API Keys page with "Create new secret key" button]`

7. Open `.env` in VS Code and replace the placeholder:

```env
OPENAI_API_KEY=sk-REPLACE-WITH-YOUR-REAL-KEY
```

8. Save the file (`Ctrl+S` / `Cmd+S`).

> **Billing:** OpenAI requires a payment method on file for API usage beyond
> any free trial credits. Check <https://platform.openai.com/account/billing>.

---

## 11. Setting up Google Cloud

This is required for the **Read/Write/Update Sheets** features (not needed
for AI-only usage on data you paste manually).

Full walkthrough: **[docs/GOOGLE_CLOUD_SETUP.md](docs/GOOGLE_CLOUD_SETUP.md)**

Quick summary:

| Step | Where |
|------|-------|
| 1. Create a project | [console.cloud.google.com](https://console.cloud.google.com/) |
| 2. Enable the Google Sheets API | APIs & Services -> Library |
| 3. Configure the OAuth consent screen | APIs & Services -> OAuth consent screen |
| 4. Create an OAuth Client ID (type: **Desktop app**) | APIs & Services -> Credentials |
| 5. Download the JSON, rename to `client_secret.json` | Save into `credentials/` folder |

---

## 12. Setting up a Telegram Bot (optional)

Not required to run this project. If you want to send AI report results to
a Telegram chat as part of your automation (e.g. via n8n or Make):

1. Open Telegram and search for **@BotFather**.
2. Send `/newbot` and follow the prompts (choose a name and username).
3. BotFather replies with a **bot token**, e.g. `123456789:ABCdefGhIJKlmNoPQRstuVWXyz`.
4. Use this token inside your n8n/Zapier/Make Telegram node - this project
   itself does not need it.

---

## 13. Setting up a Discord Bot (optional)

Also not required. If you want automation results posted to a Discord
channel:

1. Go to <https://discord.com/developers/applications>.
2. Click **New Application**, name it, click **Create**.
3. Go to the **Bot** tab -> **Add Bot**.
4. Under **Token**, click **Reset Token** / **Copy** to get your bot token.
5. Use a **Webhook** instead for simple message posting: in your Discord
   server, go to **Channel Settings -> Integrations -> Webhooks -> New
   Webhook**, copy the Webhook URL, and use it directly in n8n/Make's HTTP
   or Discord node.

---

## 14. Configuring OAuth credentials

After downloading `client_secret.json` (Section 11) and placing it in
`credentials/`:

1. Make sure the path matches your `.env`:
   ```env
   GOOGLE_CLIENT_SECRET_FILE=credentials/client_secret.json
   GOOGLE_TOKEN_FILE=credentials/token.json
   ```
2. That's it for setup - the actual sign-in happens automatically the first
   time you call a `/sheets/*` endpoint (see next section). A browser
   window will open asking you to log in and approve access.
3. After approving, a `credentials/token.json` file is created automatically
   - you won't be asked again.

Full explanation of what's happening: **[docs/OAUTH_GUIDE.md](docs/OAUTH_GUIDE.md)**

---

## 15. Running the application

Make sure your virtual environment is activated (Section 7), then:

```bash
uvicorn app.main:app --reload
```

**Expected output:**
```
INFO:     Will watch for changes in these directories: [...]
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
2026-07-18 10:00:00 | INFO     | app.main | Google Sheets Automation v1.0.0 starting up (env=development)
```

Open your browser to **<http://localhost:8000/docs>** - you'll see the
interactive Swagger UI with every endpoint listed.

`[SCREENSHOT: Swagger UI /docs page listing all endpoints]`

Alternatively, double-click **`Start App.bat`** (Windows) or
**`Start App (Mac).command`** (macOS) to do all of Sections 6-9 and this
step automatically.

To stop the server, press `Ctrl+C` in the terminal.

---

## 16. Running the automation workflows

Once the FastAPI app is running locally on port 8000, any of the three
automation platforms below can call it over HTTP. If the platform runs in
the cloud (Zapier, Make, or n8n Cloud) rather than on your own machine, you
must expose your local server publicly first, e.g. with
[ngrok](https://ngrok.com/):

```bash
ngrok http 8000
```

This gives you a public URL like `https://abcd1234.ngrok.app` to use in
place of `http://localhost:8000` in the workflow examples below.

---

## 17. Importing the n8n workflow

1. Open your n8n instance (self-hosted or [n8n.cloud](https://n8n.cloud)).
2. Click **Workflows -> Add Workflow -> Import from File**.
3. Select `workflows/n8n/google_sheets_ai_workflow.json` from this project.
4. Open the **Read Spreadsheet** and **Generate AI Report** nodes and
   replace `YOUR_SPREADSHEET_ID` and `localhost:8000` with your real values.
5. Click **Save**, then toggle **Active**.

`[SCREENSHOT: n8n canvas showing the imported 4-node workflow]`

---

## 18. Importing the Zapier workflow

Zapier doesn't support JSON import - follow the manual, step-by-step guide
in **[workflows/zapier/zapier_workflow_guide.md](workflows/zapier/zapier_workflow_guide.md)**
(takes about 5 minutes).

---

## 19. Importing the Make scenario

1. Log in to [make.com](https://www.make.com/).
2. Click **Create a new scenario**.
3. Click the **...** menu (top right) -> **Import Blueprint**.
4. Select `workflows/make/make_scenario.json` from this project.
5. Update the `YOUR_SERVER_HOST` and `YOUR_SPREADSHEET_ID` placeholders in
   the HTTP modules.
6. Click **Save**, then toggle the scenario **ON**.

`[SCREENSHOT: Make.com scenario editor showing the imported 4-module flow]`

---

## 20. Testing every feature

With the app running (Section 15), open **<http://localhost:8000/docs>**
and try each endpoint using the **Try it out** button, or use these
`curl` commands in a terminal:

```bash
# Health check
curl http://localhost:8000/health

# Read a spreadsheet
curl -X POST http://localhost:8000/sheets/read \
  -H "Content-Type: application/json" \
  -d '{"spreadsheet_id":"YOUR_ID","sheet_name":"Sheet1","has_header":true}'

# AI summary
curl -X POST http://localhost:8000/ai/summarize \
  -H "Content-Type: application/json" \
  -d '{"spreadsheet_id":"YOUR_ID","sheet_name":"Sheet1","max_sentences":3}'

# Generate a chart
curl -X POST http://localhost:8000/reports/chart \
  -H "Content-Type: application/json" \
  -d '{"spreadsheet_id":"YOUR_ID","sheet_name":"Sheet1","category_column":"Product","value_column":"Revenue","chart_type":"bar"}'
```

You can also run the automated test suite:

```bash
pip install -r requirements-dev.txt
pytest
```

**Expected output:**
```
tests/test_ai_service.py ...                                          [ 33%]
tests/test_health.py ..                                                [ 55%]
tests/test_sheets_service.py .......                                    [100%]
============================== 12 passed in 1.2s ===============================
```

---

## 21. Common errors

| Error Message | Cause | Fix |
|----------------|-------|-----|
| `'python' is not recognized as an internal or external command` | Python not on PATH | Reinstall Python, check "Add to PATH" (Section 1) |
| `ModuleNotFoundError: No module named 'fastapi'` | Dependencies not installed, or venv not activated | Run Section 7, then Section 8 |
| `ConfigurationError: OPENAI_API_KEY is not set` | `.env` missing or key still a placeholder | Complete Section 10 |
| `ConfigurationError: Google client secret file not found` | `client_secret.json` missing | Complete Section 11 |
| `Address already in use` | Port 8000 already used by another program | Run `uvicorn app.main:app --reload --port 8001` instead |
| `SpreadsheetNotFoundError` | Wrong spreadsheet ID, sheet name, or no access | Double-check the ID/name and that your Google account has access |

---

## 22. Troubleshooting

**The server starts but `/docs` won't load.**
Confirm the terminal shows `Uvicorn running on http://0.0.0.0:8000` with no
errors above it. Try `http://127.0.0.1:8000/docs` instead of `localhost`.

**AI requests return a 502 error.**
Check your OpenAI account has available credit/billing set up, and that the
key in `.env` is correct and has no extra spaces.

**Google Sheets requests hang or open a blank browser tab.**
The OAuth consent flow opens `http://localhost:<random-port>` briefly to
capture the response - make sure no firewall is blocking local
connections, and that you're clicking through the consent screen promptly.

**Changes to `.env` don't seem to apply.**
Restart the Uvicorn server (`Ctrl+C`, then re-run) - environment variables
are only read at startup.

**Still stuck?** Re-read the specific setup doc in `docs/` for the feature
you're using, or open an issue on the project's GitHub repository.

---

## 23. Project architecture

This project uses **Clean Architecture** - see
**[docs/AUTOMATION_DESIGN.md](docs/AUTOMATION_DESIGN.md)** for the full
diagram and explanation. In short:

- **`app/domain`** - pure business entities and API schemas, no framework code.
- **`app/services`** - business logic (talks to Google Sheets, OpenAI, charts, reports).
- **`app/repositories`** - SQLite persistence for report history.
- **`app/api`** - FastAPI routers that expose services over HTTP.
- **`app/core`** - settings, logging, and shared exceptions.

---

## 24. Folder structure

```
google-sheets-automation/
├── app/
│   ├── main.py
│   ├── core/ # (config.py, logging.py, exceptions.py)
│   ├── domain/ # (models.py, schemas.py)
│   ├── services/ # (google_sheets_service.py, openai_service.py,
│   │ # report_service.py, chart_service.py, database_service.py)
│   ├── repositories/ # (sqlite_repository.py)
│   ├── api/
│   │   ├── dependencies.py
│   │   └── routes/ # (health.py, sheets.py, ai.py, reports.py)
│   └── utils/ # (validators.py)
├── credentials/ # (your local secrets - gitignored)
├── data/ # (SQLite database - gitignored)
├── docs/                                  (GOOGLE_CLOUD_SETUP.md, OAUTH_GUIDE.md, ...)
├── tests/ # (pytest test suite)
├── workflows/
│   ├── n8n/                                    (google_sheets_ai_workflow.json)
│   ├── zapier/                                   (zapier_workflow_guide.md)
│   └── make/                                       (make_scenario.json)
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── Start App.bat
├── Start App (Mac).command
├── README.md
└── INSTRUCTION.md
```

---

## 25. FAQ

**Q: Do I need a Google Cloud subscription?**
No - the Google Sheets API has a generous free tier suitable for personal
and small-team automation.

**Q: Do I need to pay for OpenAI?**
Yes, API usage is billed per token after any free trial credit runs out.
Costs for typical spreadsheet analysis are usually a few cents per request.

**Q: Can I use a different AI model?**
Yes - change `OPENAI_MODEL` in `.env` to any model your account has access
to that supports the Responses API.

**Q: Can I deploy this to the cloud?**
Yes - it's a standard FastAPI app. Deploy it to any platform that runs
Python (Render, Railway, Fly.io, AWS, etc.) and set the same environment
variables there.

**Q: Where is data stored?**
Report history is stored locally in a SQLite file at `data/app.db`.
Spreadsheet data itself always lives in Google Sheets - this app never
duplicates your data anywhere else.

**Q: Is my OpenAI key or Google token ever sent anywhere else?**
No. They are read from your local `.env`/`credentials/` files and used only
to call OpenAI's and Google's own APIs directly from your machine or server.

---

## 26. Security best practices

- **Never commit** `.env`, `credentials/client_secret.json`, or
  `credentials/token.json` to Git or GitHub. They're already excluded via
  `.gitignore` - don't remove those lines.
- **Rotate keys** if you ever accidentally expose one (OpenAI dashboard ->
  revoke key; Google Cloud Console -> delete/recreate OAuth client).
- **Restrict CORS** in production: set `CORS_ALLOWED_ORIGINS` in `.env` to
  your actual frontend/automation domain(s) instead of `*`.
- **Use scoped Google accounts**: consider using a dedicated Google account
  (not your personal one) for automation, with access only to the specific
  spreadsheets it needs.
- **Keep dependencies updated**: periodically run
  `pip list --outdated` and update `requirements.txt` versions after testing.
- **Don't expose the app publicly without authentication** if it will
  handle sensitive spreadsheet data - add an API key or reverse-proxy auth
  layer before deploying beyond local/internal use.

---

## 27. Next learning steps

Now that you have a working AI + Sheets automation platform, here's where
to go next:

| Topic | Why | Resource |
|-------|-----|----------|
| FastAPI basics | Understand how routes, dependencies, and Pydantic models work | <https://fastapi.tiangolo.com/tutorial/> |
| Python fundamentals | Strengthen the language skills used throughout `app/` | <https://docs.python.org/3/tutorial/> |
| Google Sheets API guides | Go beyond read/write into formatting, charts, and permissions | <https://developers.google.com/sheets/api/guides/concepts> |
| OpenAI Responses API | Explore structured outputs, tools, and streaming | <https://platform.openai.com/docs/api-reference/responses> |
| n8n / Make / Zapier | Build more advanced multi-step automations | Each platform's official documentation |
| Git & GitHub | Track changes and collaborate on this project | <https://docs.github.com/en/get-started> |

Congratulations - you've gone from zero to a fully running, production-style
AI automation platform! 🎉
