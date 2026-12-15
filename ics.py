"""Build an iCalendar (.ics) file from application deadlines.

Plain standard library, so it works anywhere. Every event gets a stable UID
(the application id), so importing the file again updates events instead of
piling up duplicates in most calendar apps.
"""
from datetime import datetime, timedelta, timezone

# (iCalendar trigger, label shown in the UI) – all are "before the deadline"
ALARM_CHOICES = {
    "14 days before": "-P14D",
    "7 days before": "-P7D",
    "3 days before": "-P3D",
    "1 day before": "-P1D",
    "2 hours before": "-PT2H",
}
DEFAULT_ALARMS = ["7 days before", "3 days before", "1 day before", "2 hours before"]


def _escape(text) -> str:
    return (
        str(text)
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
    )


def _fold(line: str) -> str:
    """Lines must be at most 75 bytes; continuation lines start with a space."""
    if len(line.encode("utf-8")) <= 75:
        return line
    parts, current, limit = [], b"", 75
    for ch in line:
        encoded = ch.encode("utf-8")
        if len(current) + len(encoded) > limit:
            parts.append(current.decode("utf-8"))
            current, limit = encoded, 74
        else:
            current += encoded
    parts.append(current.decode("utf-8"))
    return "\r\n ".join(parts)


def _utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _event_times(deadline: str):
    """Return ('timed', start, end) / ('allday', start_date, end_date) / None."""
    try:
        dt = datetime.fromisoformat(deadline)
    except (TypeError, ValueError):
        return None
    if dt.tzinfo is None:  # old records saved as a plain date
        d = dt.date()
        return "allday", d, d + timedelta(days=1)
    return "timed", dt, dt + timedelta(minutes=30)


def build_calendar(applications, alarms=DEFAULT_ALARMS, now=None):
    """applications: iterable of dict-like rows. Returns (ics_text, skipped_count)."""
    now = now or datetime.now(timezone.utc)
    stamp = _utc(now)
    triggers = [(label, ALARM_CHOICES[label]) for label in alarms if label in ALARM_CHOICES]

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//PhD Application Manager//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:PhD application deadlines",
    ]
    skipped = 0
    for app in applications:
        times = _event_times(app.get("deadline"))
        if times is None:
            skipped += 1
            continue

        kind, start, end = times
        details = [f"Status: {app.get('status') or '-'}"]
        if app.get("supervisor_name"):
            details.append(f"Supervisor: {app['supervisor_name']}")
        if app.get("portal_link"):
            details.append(f"Portal: {app['portal_link']}")

        lines += [
            "BEGIN:VEVENT",
            f"UID:application-{app['id']}@phd-application-manager",
            f"DTSTAMP:{stamp}",
        ]
        if kind == "timed":
            lines += [f"DTSTART:{_utc(start)}", f"DTEND:{_utc(end)}"]
        else:
            lines += [f"DTSTART;VALUE=DATE:{start:%Y%m%d}", f"DTEND;VALUE=DATE:{end:%Y%m%d}"]
        lines += [
            f"SUMMARY:{_escape('Deadline: ' + str(app['university']) + ' - ' + str(app['program']))}",
            f"DESCRIPTION:{_escape(chr(10).join(details))}",
        ]
        link = str(app.get("portal_link") or "")
        if link.startswith("http"):
            lines.append(f"URL:{link}")
        lines.append("TRANSP:TRANSPARENT")  # don't mark you as "busy"
        for label, trigger in triggers:
            lines += [
                "BEGIN:VALARM",
                "ACTION:DISPLAY",
                f"DESCRIPTION:{_escape('Deadline ' + label.replace(' before', '') + ': ' + str(app['university']))}",
                f"TRIGGER:{trigger}",
                "END:VALARM",
            ]
        lines.append("END:VEVENT")

    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold(line) for line in lines) + "\r\n", skipped
