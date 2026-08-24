# OAuth 2.0 Guide

This document explains, in plain language, how this project authenticates
with Google - no prior security background required.

## Why OAuth?

Your Google account is protected. Instead of giving this application your
Google password (which would be insecure and is not supported by Google),
Google uses **OAuth 2.0**: a protocol where you explicitly grant this
specific application permission to access specific data (in this case, your
Sheets) - without ever sharing your password.

## The Flow, Step by Step

```
┌──────────┐        1. Request access        ┌──────────────┐
│   This    │ ───────────────────────────────▶│  Google       │
│  App      │                                  │  OAuth Server │
└──────────┘                                  └──────────────┘
      ▲                                               │
      │        2. Browser opens, you log in           │
      │           and click "Allow"                   ▼
      │                                        ┌──────────────┐
      │       3. Google redirects back          │  Your Browser │
      └────────── with an authorization code ───│              │
                                                 └──────────────┘
      │
      ▼
┌──────────┐   4. App exchanges the code    ┌──────────────┐
│   This    │      for an access token +     │  Google       │
│  App      │─────────────────────────────▶  │  OAuth Server │
└──────────┘   ◀───────────────────────────  └──────────────┘
                  access_token + refresh_token
```

1. **The app requests access.** It knows *which* Google APIs it wants (in
   `google_sheets_service.py`, this is the `SCOPES` list -
   `https://www.googleapis.com/auth/spreadsheets`).
2. **You approve in your browser.** Google shows a consent screen listing
   exactly what's being requested (read/write access to your Sheets).
3. **Google issues tokens.** An **access token** (short-lived, used for API
   calls) and a **refresh token** (long-lived, used to silently get new
   access tokens without you logging in again).
4. **Tokens are cached locally.** This project saves them to
   `credentials/token.json` so you only go through the browser step once.

## Files Involved

| File | Contains | Purpose |
|------|----------|---------|
| `credentials/client_secret.json` | Your app's public *client ID* and *client secret* | Identifies this application to Google |
| `credentials/token.json` | Your personal access + refresh tokens | Lets the app act on your behalf without re-prompting |

Both files are **secrets** and are excluded from Git via `.gitignore`.
Never share them or commit them to a public repository.

## Scopes Used

| Scope | Why |
|-------|-----|
| `https://www.googleapis.com/auth/spreadsheets` | Full read/write access to Google Sheets files the account can access |

If you only need read access, you can narrow this to
`https://www.googleapis.com/auth/spreadsheets.readonly` in
`app/services/google_sheets_service.py` - but write endpoints will then fail.

## Revoking Access

You can revoke this app's access at any time:

1. Go to [myaccount.google.com/permissions](https://myaccount.google.com/permissions).
2. Find the app by the name you gave it in the OAuth consent screen.
3. Click **Remove Access**.
4. Delete the local `credentials/token.json` file so the app re-authenticates
   next time.

## Common Errors

| Error | Meaning | Fix |
|-------|---------|-----|
| `invalid_grant` | Cached token expired or was revoked | Delete `credentials/token.json` and re-run the app |
| `redirect_uri_mismatch` | Wrong OAuth client type selected | Ensure you created a **Desktop app** credential, not a Web app |
| `access_denied` | You clicked "Cancel" on the consent screen | Re-run the app and click "Allow" |
