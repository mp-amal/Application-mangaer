# 🎓 PhD Application Manager

Track deadlines, documents and progress for your applications.

## Run locally
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
APP_DEV_MODE=1 streamlit run app.py   # APP_DEV_MODE=1 skips Google login (local only!)
```

## Deploy
Add `.streamlit/secrets.toml` (never commit it) with your `[auth]` Google settings and:
```toml
[app]
allowed_emails = ["you@example.com"]
```

## Notes
- Your data lives in `phd_applications.db` (not committed). Use **Home → Backup** regularly.
- Deadlines are stored with an explicit India (IST) offset; day counts use IST, so they don't depend on the server's clock zone.
- Old status "Submited" is auto-corrected to "Submitted" at startup.

## Google Calendar sync (optional)
1. Google Cloud Console → new project → enable **Google Calendar API**.
2. IAM & Admin → Service accounts → create one → Keys → Add key → JSON.
3. In Google Calendar create a calendar "PhD deadlines" → *Settings and sharing* → share it with the
   service account's email with **Make changes to events**. Copy its **Calendar ID**.
4. Add to `.streamlit/secrets.toml` (and Streamlit Cloud secrets):
```toml
[gcal]
calendar_id = "…@group.calendar.google.com"

[gcal.service_account]
type = "service_account"
project_id = "…"
private_key = "-----BEGIN PRIVATE KEY-----\n…\n-----END PRIVATE KEY-----\n"
client_email = "…@….iam.gserviceaccount.com"
token_uri = "https://oauth2.googleapis.com/token"
```
5. Open **Export → Calendar → Sync now**.

Never commit the key. Sync only changes events this app created.
