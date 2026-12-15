import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import gcal


class FakeHttpError(Exception):
    def __init__(self, status):
        self.resp = type("R", (), {"status": status})()


class Req:
    def __init__(self, fn): self.fn = fn
    def execute(self): return self.fn()


class FakeEvents:
    def __init__(self):
        self.store, self.cancelled = {}, set()
    def list(self, calendarId, privateExtendedProperty=None, pageToken=None, maxResults=None, showDeleted=False):
        assert privateExtendedProperty == "phdManager=1"
        return Req(lambda: {"items": [{"id": i} for i in self.store]})
    def insert(self, calendarId, body):
        def go():
            if body["id"] in self.store or body["id"] in self.cancelled:
                raise FakeHttpError(409)
            self.store[body["id"]] = body
        return Req(go)
    def update(self, calendarId, eventId, body):
        def go():
            self.store[eventId] = body; self.cancelled.discard(eventId)
        return Req(go)
    def delete(self, calendarId, eventId):
        def go():
            if eventId not in self.store: raise FakeHttpError(404)
            del self.store[eventId]; self.cancelled.add(eventId)
        return Req(go)


class FakeService:
    def __init__(self): self.e = FakeEvents()
    def events(self): return self.e


def app(i, **kw):
    base = {"id": i, "university": f"Uni {i}", "program": "PhD", "status": "Preparing",
            "deadline": "2026-12-15T04:29:00+05:30", "portal_link": "https://x.org", "supervisor_name": "Dr A"}
    base.update(kw); return base


def test_event_ids_are_valid_google_ids():
    assert gcal.event_id(7) == "phdapp000007"
    assert set(gcal.event_id(123)) <= set("abcdefghijklmnopqrstuv0123456789")


def test_create_then_resync_updates_not_duplicates():
    svc = FakeService()
    r1 = gcal.sync(svc, "cal", [app(1), app(2)], ["7 days before"])
    r2 = gcal.sync(svc, "cal", [app(1), app(2)], ["7 days before"])
    assert r1["created"] == 2 and r2["updated"] == 2 and r2["created"] == 0
    assert len(svc.e.store) == 2


def test_removed_applications_are_deleted_from_calendar():
    svc = FakeService()
    gcal.sync(svc, "cal", [app(1), app(2)], [])
    r = gcal.sync(svc, "cal", [app(1)], [])
    assert r["deleted"] == 1 and list(svc.e.store) == ["phdapp000001"]


def test_deleted_then_readded_event_is_revived_on_conflict():
    svc = FakeService()
    gcal.sync(svc, "cal", [app(1)], [])
    gcal.sync(svc, "cal", [], [])
    r = gcal.sync(svc, "cal", [app(1)], [])
    assert r["created"] == 1 and "phdapp000001" in svc.e.store


def test_bad_deadlines_skipped_and_all_day_for_dates():
    svc = FakeService()
    r = gcal.sync(svc, "cal", [app(1, deadline=None), app(2, deadline="2026-12-15")], [])
    assert r["skipped"] == 1 and r["created"] == 1
    assert svc.e.store["phdapp000002"]["start"] == {"date": "2026-12-15"}


def test_reminders_and_marker_in_event():
    ev = gcal.build_event(app(1), ["7 days before", "2 hours before"])
    assert [o["minutes"] for o in ev["reminders"]["overrides"]] == [10080, 120]
    assert ev["extendedProperties"]["private"]["phdManager"] == "1"
    assert ev["start"]["dateTime"].endswith("+05:30")


def test_non_conflict_errors_are_raised():
    svc = FakeService()
    svc.e.insert = lambda calendarId, body: Req(lambda: (_ for _ in ()).throw(FakeHttpError(403)))
    try:
        gcal.sync(svc, "cal", [app(1)], [])
        assert False
    except FakeHttpError as e:
        assert "calendar" in gcal.explain_error(e, "bot@x").lower()


def test_load_config_handles_missing_and_escaped_keys():
    assert gcal.load_config({}) is None
    cal, info = gcal.load_config({"gcal": {"calendar_id": "c", "service_account": {"private_key": "a\\nb"}}})
    assert cal == "c" and info["private_key"] == "a\nb"
