# Automation Design

This document explains the architecture of the platform and how it's meant
to be composed into larger automations (n8n, Zapier, Make, cron jobs, etc.).

## Architecture Overview (Clean Architecture)

```
┌─────────────────────────────────────────────────────────────┐
│  API Layer (app/api)                                         │
│  FastAPI routers - HTTP request/response, validation          │
└───────────────────────────┬────────────────────────────────┘
                             │ depends on
┌───────────────────────────▼────────────────────────────────┐
│  Service Layer (app/services)                                 │
│  Business logic: GoogleSheetsService, OpenAIService,           │
│  ReportService, ChartService                                  │
└───────────┬───────────────────────────────┬─────────────────┘
            │ depends on                     │ depends on
┌───────────▼─────────────┐     ┌────────────▼─────────────────┐
│  Domain Layer            │     │  Repository Layer              │
│  (app/domain)             │     │  (app/repositories)            │
│  Pure entities & schemas  │     │  SQLite persistence            │
│  No framework dependency  │     │                                 │
└───────────────────────────┘     └─────────────────────────────────┘
            ▲
            │ used by all layers
┌───────────┴───────────────────────────────────────────────────┐
│  Core (app/core)                                                │
│  Settings, logging, exceptions - cross-cutting concerns          │
└───────────────────────────────────────────────────────────────┘
```

**Dependency rule:** outer layers (API) depend on inner layers (Services ->
Domain). The Domain layer never imports FastAPI, Google, or OpenAI code,
which keeps business rules testable and portable.

## Why a REST API (and not a script)?

Exposing the automation as HTTP endpoints means **any** automation tool that
can make an HTTP request can drive it - including n8n, Zapier, Make, cron
jobs, other backend services, or a simple `curl` command. This project does
not lock you into any single automation platform.

## Typical Automation Patterns

### 1. Scheduled Reporting
```
[Schedule Trigger] -> [POST /reports/generate] -> [Send result via email/Slack]
```
Run every morning at 8am: read yesterday's data, generate an AI summary,
email it to stakeholders.

### 2. Event-Driven Row Processing
```
[Webhook/Form Submission] -> [POST /sheets/write] -> [POST /ai/analyze] -> [POST /sheets/update-rows]
```
New form submission lands a row in Sheets; AI analyzes it (e.g. sentiment,
categorization); result is written back to the same row.

### 3. Alerting on Anomalies
```
[Schedule Trigger] -> [POST /sheets/read] -> [Condition check] -> [POST /ai/analyze] -> [Notify]
```
Periodically read KPI data; if a threshold is crossed, ask AI to explain the
anomaly and notify a Slack channel.

## Idempotency & Safety

- **Reads** (`/sheets/read`) are always safe to retry.
- **Writes** (`/sheets/write`, `/sheets/update-rows`) use `USER_ENTERED` input
  so values are interpreted the same way as manual typing (e.g. formulas
  work). Design your automation to write to well-defined ranges/rows to
  avoid accidental overwrites.
- **AI calls** are non-deterministic by nature. If your automation depends
  on consistent output formatting, consider requesting structured output
  (e.g. instruct the model to respond in a specific format) and validating
  it downstream.

## Extending the Platform

To add a new automated capability:

1. Add any new request/response shapes to `app/domain/schemas.py`.
2. Implement the logic in a new or existing file under `app/services/`.
3. Expose it via a route in `app/api/routes/`.
4. Register the router in `app/main.py` if it's a new file.
5. Add a corresponding example workflow under `workflows/` if relevant.

## Error Handling Contract

Every endpoint returns errors in a consistent shape via the global exception
handler in `app/main.py`:

```json
{
  "error": "SpreadsheetNotFoundError",
  "detail": "Spreadsheet or range not found: Sheet1!A1:D10 (spreadsheet_id=...)"
}
```

Automation tools (n8n/Zapier/Make) can branch on the `error` field to
implement retry or fallback logic.
