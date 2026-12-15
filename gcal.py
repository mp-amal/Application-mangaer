"""Sync application deadlines into a Google Calendar via a service account.

The service account is shared on one calendar (with "Make changes to events"),
so the app can only ever touch that calendar. Events created here carry a
private marker, and sync only ever updates or deletes events with that marker,
never anything else on the calendar.
"""
from datetime import datetime, timedelta

SCOPES = ["https://www.googleapis.com/auth/calendar"]
MARKER = "phdManager"

REMINDER_MINUTES = {
    "14 days before": 14 * 24 * 60,
    "7 days before": 7 * 24 * 60,
    "3 days before": 3 * 24 * 60,
    "1 day before": 24 * 60,
    "2 hours before": 120,
}


# ------------------------------------------------------------------ helpers
def event_id(app_id) -> str:
    """Google event IDs allow only a-v and 0-9. 'phdapp' + number fits."""
    return f"phdapp{int(app_id):06d}"


def http_status(err):
    return getattr(getattr(err, "resp", None), "status", None)


def build_event(app, reminder_labels):
    """Return a Google Calendar event dict, or None if the deadline is unusable."""
    try:
        dt = datetime.fromisoformat(app.get("deadline"))
    except (TypeError, ValueError):
        return None

    if dt.tzinfo is None:  # old records saved as a plain date -> all-day event
        start = {"date": dt.date().isoformat()}
        end = {"date": (dt.date() + timedelta(days=1)).isoformat()}
    else:
        start = {"dateTime": dt.isoformat()}
        end = {"dateTime": (dt + timedelta(minutes=30)).isoformat()}

    details = [f"Status: {app.get('status') or '-'}"]
    if app.get("supervisor_name"):
        details.append(f"Supervisor: {app['supervisor_name']}")
    if app.get("portal_link"):
        details.append(f"Portal: {app['portal_link']}")

    overrides = [
        {"method": "popup", "minutes": REMINDER_MINUTES[label]}
        for label in reminder_labels
        if label in REMINDER_MINUTES
    ][:5]  # Google allows at most 5

    event = {
        "id": event_id(app["id"]),
        "summary": f"Deadline: {app['university']} - {app['program']}",
        "description": "\n".join(details),
        "start": start,
        "end": end,
        "transparency": "transparent",  # doesn't mark you as busy
        "reminders": {"useDefault": False, "overrides": overrides},
        "extendedProperties": {"private": {MARKER: "1", "applicationId": str(app["id"])}},
    }
    link = str(app.get("portal_link") or "")
    if link.startswith("http"):
        event["source"] = {"title": "Application portal", "url": link}
    return event


def list_managed_ids(service, calendar_id):
    ids, token = set(), None
    while True:
        resp = service.events().list(
            calendarId=calendar_id,
            privateExtendedProperty=f"{MARKER}=1",
            pageToken=token,
            maxResults=250,
            showDeleted=False,
        ).execute()
        ids.update(item["id"] for item in resp.get("items", []))
        token = resp.get("nextPageToken")
        if not token:
            return ids


def sync(service, calendar_id, applications, reminder_labels):
    """Make the calendar match `applications`. Returns a dict of counts."""
    result = {"created": 0, "updated": 0, "deleted": 0, "skipped": 0}
    existing = list_managed_ids(service, calendar_id)
    wanted = set()

    for app in applications:
        body = build_event(app, reminder_labels)
        if body is None:
            result["skipped"] += 1
            continue
        wanted.add(body["id"])

        if body["id"] in existing:
            service.events().update(calendarId=calendar_id, eventId=body["id"], body=body).execute()
            result["updated"] += 1
            continue
        try:
            service.events().insert(calendarId=calendar_id, body=body).execute()
            result["created"] += 1
        except Exception as err:
            if http_status(err) != 409:
                raise
            # An earlier deleted event with this ID still lingers; revive it.
            body["status"] = "confirmed"
            service.events().update(calendarId=calendar_id, eventId=body["id"], body=body).execute()
            result["created"] += 1

    for stale in existing - wanted:
        try:
            service.events().delete(calendarId=calendar_id, eventId=stale).execute()
            result["deleted"] += 1
        except Exception as err:
            if http_status(err) not in (404, 410):
                raise
    return result


# ------------------------------------------------------- streamlit-facing bits
def load_config(secrets):
    """Return (calendar_id, service_account_info) or None when not configured."""
    try:
        cfg = secrets["gcal"]
        info = dict(cfg["service_account"])
        calendar_id = cfg["calendar_id"]
    except Exception:
        return None
    if "private_key" in info:
        info["private_key"] = info["private_key"].replace("\\n", "\n")
    return calendar_id, info


def get_service(info):
    from google.oauth2 import service_account
    from googleapiclient.discovery import build

    creds = service_account.Credentials.from_service_account_info(info, scopes=SCOPES)
    return build("calendar", "v3", credentials=creds, cache_discovery=False)


def explain_error(err, service_email="") -> str:
    status = http_status(err)
    if status in (403, 404):
        return (
            "Google says this calendar isn't reachable. Check that you (1) copied the right Calendar ID and "
            f"(2) shared that calendar with {service_email or 'the service account email'} "
            "using the permission “Make changes to events”. Also make sure the Google Calendar API is enabled."
        )
    if status == 401:
        return "Google rejected the service-account key. Re-download the JSON key and update your secrets."
    return f"Google returned an error: {err}"
