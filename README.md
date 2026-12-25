# Google Sheets Automation

An AI-powered Google Sheets automation platform built with **FastAPI**,
the **Google Sheets API**, and the **OpenAI Responses API**. Read and write
spreadsheet data, run AI-powered analysis and summaries, generate reports
and charts, and wire it all into **n8n**, **Zapier**, or **Make** - all
through a clean, modular REST API.

> New to Python, VS Code, or APIs? Read **[INSTRUCTION.md](INSTRUCTION.md)**
> instead - it's a complete beginner's walkthrough from zero to running app.

---

## Features

| Feature | Endpoint | Description |
|---------|----------|--------------|
| Read Spreadsheet | `POST /sheets/read` | Read any range of a Google Sheet as structured JSON |
| Write Spreadsheet | `POST /sheets/write` | Write a 2D array of values to a range |
| Update Rows | `POST /sheets/update-rows` | Batch-update specific, non-contiguous rows |
| AI Analysis | `POST /ai/analyze` | Ask the AI a free-form question about your data |
| Summaries | `POST /ai/summarize` | Get a short AI-generated summary of your data |
| Generate Reports | `POST /reports/generate` | Generate & persist a full AI report (summary/analysis) |
| Charts | `POST /reports/chart` | Generate a dependency-free SVG bar/line/pie chart |
| Report History | `GET /reports/history` | Browse previously generated reports |
| Health Check | `GET /health` | Verify the service and its configuration status |

## Architecture

This project follows **Clean Architecture**: business logic is isolated
from frameworks and external services, making it easy to test and extend.

```
app/
├── main.py # FastAPI app creation & wiring
├── core/ # Settings, logging, exceptions (cross-cutting)
├── domain/ # Framework-independent entities & Pydantic schemas
├── services/ # Business logic (Sheets, OpenAI, Reports, Charts)
├── repositories/ # SQLite persistence
└── api/
    ├── dependencies.py # Dependency-injection wiring
    └── routes/ # FastAPI routers (one per feature area)
```

See **[docs/AUTOMATION_DESIGN.md](docs/AUTOMATION_DESIGN.md)** for a full
architecture diagram and extension guide.

## Quickstart

**Prerequisites:** Python 3.12+, an OpenAI API key, and (optionally) a
Google Cloud OAuth client for Sheets access.

```bash
# 1. Clone and enter the project
git clone https://github.com/your-username/google-sheets-automation.git
cd google-sheets-automation

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env # then edit .env with your keys

# 5. Run the app
uvicorn app.main:app --reload
```

Open **http://localhost:8000/docs** for interactive API documentation
(Swagger UI).

### Windows / macOS one-click startup

- **Windows:** double-click `Start App.bat`
- **macOS:** double-click `Start App (Mac).command`

Both scripts create the virtual environment, install dependencies, verify
your `.env`, and launch the server automatically.

## Configuration

All configuration is via environment variables (see `.env.example`):

| Variable | Description |
|----------|--------------|
| `OPENAI_API_KEY` | Your OpenAI API key ([get one here](https://platform.openai.com/api-keys)) |
| `OPENAI_MODEL` | Model used for the Responses API (default: `gpt-4.1-mini`) |
| `GOOGLE_CLIENT_SECRET_FILE` | Path to your Google OAuth client secret JSON |
| `GOOGLE_TOKEN_FILE` | Path where the OAuth token cache is stored |
| `DATABASE_URL` | SQLite connection string for report history |
| `CORS_ALLOWED_ORIGINS` | Comma-separated allowed CORS origins |

Full Google Cloud + OAuth setup: **[docs/GOOGLE_CLOUD_SETUP.md](docs/GOOGLE_CLOUD_SETUP.md)**
and **[docs/OAUTH_GUIDE.md](docs/OAUTH_GUIDE.md)**.

## Example Request

```bash
curl -X POST http://localhost:8000/ai/summarize \
  -H "Content-Type: application/json" \
  -d '{
        "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
        "sheet_name": "Sheet1",
        "max_sentences": 3
      }'
```

## Automation Workflows

Ready-to-import example workflows are provided for three platforms:

| Platform | File | Import Method |
|----------|------|----------------|
| n8n | `workflows/n8n/google_sheets_ai_workflow.json` | Workflows -> Import from File |
| Make | `workflows/make/make_scenario.json` | Scenarios -> ... -> Import Blueprint |
| Zapier | `workflows/zapier/zapier_workflow_guide.md` | Manual step-by-step guide (Zapier has no JSON import) |

## Testing

```bash
pip install -r requirements-dev.txt
pytest
```

The tests mock Google Sheets and OpenAI, so they run offline with no keys.
GitHub Actions runs them on every push to `main` and every pull request.

## Project Structure

```
google-sheets-automation/
├── app/ # Application source code (Clean Architecture)
├── credentials/ # Local-only Google OAuth secrets (gitignored)
├── data/ # SQLite database file (gitignored)
├── docs/ # In-depth technical documentation
├── tests/ # Pytest test suite
├── workflows/ # n8n / Zapier / Make automation examples
├── .env.example # Environment variable template
├── requirements.txt # Production dependencies
├── requirements-dev.txt # + testing dependencies
├── Start App.bat # Windows one-click launcher
├── Start App (Mac).command # macOS one-click launcher
├── INSTRUCTION.md # Complete beginner's setup guide
└── README.md # This file
```

## Documentation

- [INSTRUCTION.md](INSTRUCTION.md) - complete beginner setup walkthrough
- [docs/GOOGLE_CLOUD_SETUP.md](docs/GOOGLE_CLOUD_SETUP.md) - Google Cloud project & API setup
- [docs/OAUTH_GUIDE.md](docs/OAUTH_GUIDE.md) - how OAuth 2.0 works in this project
- [docs/GOOGLE_SHEETS_API.md](docs/GOOGLE_SHEETS_API.md) - Sheets API concepts & examples
- [docs/AUTOMATION_DESIGN.md](docs/AUTOMATION_DESIGN.md) - architecture & automation patterns

## License

Released under the [MIT License](LICENSE).
