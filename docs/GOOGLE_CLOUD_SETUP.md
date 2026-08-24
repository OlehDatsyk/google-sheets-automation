# Google Cloud Setup

This project reads and writes Google Sheets on your behalf using the
**Google Sheets API**, which requires a Google Cloud project with the API
enabled and OAuth 2.0 credentials.

## 1. Create a Google Cloud Project

1. Go to [console.cloud.google.com](https://console.cloud.google.com/).
2. Click the project dropdown (top-left) -> **New Project**.
3. Name it, e.g. `google-sheets-automation`, and click **Create**.
4. Wait for the notification that the project was created, then select it.

## 2. Enable the Google Sheets API

1. In the left sidebar, go to **APIs & Services -> Library**.
2. Search for **Google Sheets API**.
3. Click it, then click **Enable**.

| Step | Menu Path |
|------|-----------|
| Enable API | APIs & Services -> Library -> "Google Sheets API" -> Enable |
| Optional: Enable Drive API | APIs & Services -> Library -> "Google Drive API" -> Enable (only needed if you plan to browse files by name instead of ID) |

## 3. Configure the OAuth Consent Screen

1. Go to **APIs & Services -> OAuth consent screen**.
2. Choose **External** (unless you have a Google Workspace org) -> **Create**.
3. Fill in required fields: App name, User support email, Developer contact.
4. On the **Scopes** step, you can skip adding scopes manually (the app requests them at runtime).
5. On the **Test users** step, add your own Google account email address.
6. Save and continue through to the summary page.

> While your app is in "Testing" mode, only the test users you added can
> authenticate. This is fine for personal/internal automation use.

## 4. Create OAuth 2.0 Credentials

1. Go to **APIs & Services -> Credentials**.
2. Click **+ Create Credentials -> OAuth client ID**.
3. Application type: **Desktop app**.
4. Name it, e.g. `google-sheets-automation-desktop`.
5. Click **Create**.
6. Click **Download JSON** on the credential you just created.
7. Rename the downloaded file to `client_secret.json`.
8. Move it into the `credentials/` folder of this project.

Your folder should now look like:

```
google-sheets-automation/
└── credentials/
    ├── README.md
    └── client_secret.json   <-- you just added this
```

## 5. First-time Authentication

The first time the application calls a Sheets endpoint, it will:

1. Open a browser window asking you to sign in with the Google account you
   added as a test user.
2. Ask you to grant permission to read/write Google Sheets.
3. Save a `token.json` file in `credentials/` so you won't be asked again
   (until the token expires or is revoked).

See **[OAUTH_GUIDE.md](OAUTH_GUIDE.md)** for a deeper explanation of what is
happening during this flow.

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| `ConfigurationError: Google client secret file not found` | `client_secret.json` missing/misplaced | Confirm it's at `credentials/client_secret.json` |
| Browser shows "Access blocked: this app's request is invalid" | OAuth consent screen not configured | Complete Step 3 above |
| Browser shows "This app isn't verified" | Normal for Testing-mode apps | Click **Advanced -> Go to (app name) (unsafe)** - safe for your own app |
| `403 PERMISSION_DENIED` when reading/writing | Signed-in account isn't a test user, or lacks access to the sheet | Add the account as a test user; make sure it has edit access to the spreadsheet |
