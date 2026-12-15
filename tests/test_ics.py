import os, sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from ics import build_calendar

NOW = datetime(2026, 11, 13, 12, 0, tzinfo=timezone.utc)


def app(**kw):
    base = {"id": 1, "university": "EPFL", "program": "PhD, Physics; Astro", "status": "Preparing",
            "deadline": "2026-12-15T04:29:00+05:30", "portal_link": "https://example.org/apply",
            "supervisor_name": "Dr. A"}
    base.update(kw)
    return base


def test_timed_event_is_converted_to_utc():
    text, skipped = build_calendar([app()], now=NOW)
    assert "DTSTART:20261214T225900Z" in text and skipped == 0


def test_special_characters_are_escaped():
    text, _ = build_calendar([app()], now=NOW)
    assert "PhD\\, Physics\\; Astro" in text


def test_old_date_only_records_become_all_day():
    text, _ = build_calendar([app(deadline="2026-12-15")], now=NOW)
    assert "DTSTART;VALUE=DATE:20261215" in text


def test_missing_or_bad_deadlines_are_skipped():
    text, skipped = build_calendar([app(id=1, deadline=None), app(id=2, deadline="nonsense")], now=NOW)
    assert skipped == 2 and "BEGIN:VEVENT" not in text


def test_lines_are_folded_and_uid_is_stable():
    text, _ = build_calendar([app(university="X" * 200)], now=NOW)
    assert all(len(l.encode()) <= 75 for l in text.split("\r\n"))
    assert "UID:application-1@phd-application-manager" in text


def test_alarm_count():
    text, _ = build_calendar([app()], alarms=["7 days before", "2 hours before"], now=NOW)
    assert text.count("BEGIN:VALARM") == 2 and "TRIGGER:-PT2H" in text
