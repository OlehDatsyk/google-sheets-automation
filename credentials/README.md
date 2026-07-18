# credentials/

This folder holds your **local, secret** Google OAuth files. Nothing in this
folder is committed to Git (see `.gitignore`).

| File | How to get it | Committed? |
|------|----------------|------------|
| `client_secret.json` | Downloaded from Google Cloud Console when you create an OAuth 2.0 Client ID | ❌ Never |
| `token.json` | Auto-generated the first time you authenticate (via the interactive OAuth flow) | ❌ Never |

Follow **docs/GOOGLE_CLOUD_SETUP.md** and **docs/OAUTH_GUIDE.md** for full,
step-by-step setup instructions.
