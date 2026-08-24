# Zapier Workflow Guide

> **Note:** Unlike n8n or Make, Zapier does not support importing a raw JSON
> workflow file. Zaps are built through Zapier's UI (or shared via a
> "Zap template" link from within your own Zapier account). This guide
> walks you through recreating the automation manually - it takes about
> 5 minutes.

## Automation: Daily AI Sheet Report -> Slack

### Step 1: Create a new Zap

1. Log in to [zapier.com](https://zapier.com).
2. Click **Create Zap**.

### Step 2: Add the Trigger

| Setting | Value |
|---------|-------|
| App | **Schedule by Zapier** |
| Event | Every Day |
| Time of Day | 08:00 |

### Step 3: Add Action 1 - Read the Spreadsheet

| Setting | Value |
|---------|-------|
| App | **Webhooks by Zapier** |
| Event | POST |
| URL | `http://YOUR_SERVER_HOST:8000/sheets/read` |
| Payload Type | json |
| Data | `spreadsheet_id`: `YOUR_SPREADSHEET_ID`, `sheet_name`: `Sheet1`, `cell_range`: `A1:D100`, `has_header`: `true` |
| Headers | `Content-Type: application/json` |

### Step 4: Add Action 2 - Generate AI Report

| Setting | Value |
|---------|-------|
| App | **Webhooks by Zapier** |
| Event | POST |
| URL | `http://YOUR_SERVER_HOST:8000/reports/generate` |
| Payload Type | json |
| Data | `spreadsheet_id`: `YOUR_SPREADSHEET_ID`, `sheet_name`: `Sheet1`, `report_type`: `summary`, `title`: `Daily Report` |
| Headers | `Content-Type: application/json` |

Map the `spreadsheet_id` field from Step 1's trigger data if you want it
dynamic.

### Step 5: Add Action 3 - Post to Slack

| Setting | Value |
|---------|-------|
| App | **Slack** |
| Event | Send Channel Message |
| Channel | `#reports` |
| Message Text | `{{content}}` (map from Action 2's response) |

### Step 6: Test and Publish

1. Click **Test step** on each action to confirm it returns a `200` response.
2. Turn the Zap **On**.

## Alternative Trigger Ideas

| Trigger | Use Case |
|---------|----------|
| Google Forms: New Response | Write the response into Sheets, then run `/ai/analyze` on it |
| Gmail: New Email | Extract data from an email, write to Sheets via `/sheets/write` |
| Typeform: New Entry | Same pattern as Google Forms |

## Notes on Exposing Your Local Server to Zapier

Zapier's webhooks need a **publicly reachable URL**. If you're running this
project locally for testing, use a tunneling tool such as
[ngrok](https://ngrok.com/) (`ngrok http 8000`) and use the generated
`https://xxxx.ngrok.app` URL in place of `http://YOUR_SERVER_HOST:8000`
above. For production use, deploy the FastAPI app to a server with a public
domain (see `README.md` -> Deployment).
