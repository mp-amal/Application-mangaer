from datetime import date
from pathlib import Path
import pandas as pd
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder
# At the top of utils.py:
from datetime import datetime

from zoneinfo import ZoneInfo
from datetime import datetime, timedelta
# from zoneinfo import ZoneInfo

import requests
# from geopy.geocoders import Nominatim
# from timezonefinder import TimezoneFinder

geolocator = Nominatim(user_agent="phd_deadline_tracker_app")
tf = TimezoneFinder()

WIKIPEDIA_API_URL = "https://en.wikipedia.org/w/api.php"
_HTTP_HEADERS = {"User-Agent": "phd_deadline_tracker_app"}





def rows_to_dataframe(rows):
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame([dict(r) for r in rows])


# def classify_deadline(deadline_str):
#     if not deadline_str:
#         return "No deadline"
#     try:
#         # deadline = date.fromisoformat(deadline_str)
#         deadline = datetime.fromisoformat(deadline_str).date()
#     except ValueError:
#         return "Invalid date"

#     today = date.today()
#     delta = (deadline - today).days
#     if delta < 0:
#         return "Overdue"
#     if delta <= 7:
#         return f"Within 7 days"
#     if delta <= 15:
#         return f"Within 15 days"
#     if delta <= 30:
#         return f"Within 30 days"
#     return "Later"

# def color_deadline_status(val):
#     if val == "Within 7 days":
#         return "background-color: #ffdddd; color: #b00020;"
#     elif val == "Within 15 days":
#         return "background-color: #fff4cc; color: #8a6d00;"
#     elif val == "Within 30 days":
#         return "background-color: #ddffdd; color: #0a6c2f;"
#     return ""

# def color_priority(val):
#     if val == "High":
#         # return "background-color: #ffd6d6; color: #a40000; font-weight: bold;"
#         return "color: #a40000; font-weight: bold;"
#     elif val == "Medium":
#         return "color: #8a5a00;"
#     elif val == "Low":
#         return "color: #1e7e34;"
#     return ""

import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import requests
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder

geolocator = Nominatim(user_agent="phd_deadline_tracker_app")
tf = TimezoneFinder()

WIKIPEDIA_API_URL = "https://en.wikipedia.org/w/api.php"
_HTTP_HEADERS = {"User-Agent": "phd_deadline_tracker_app"}


# Common acronyms/short names that Nominatim usually fails to match directly,
# mapped to a fuller name it can resolve. Extend this as you hit more misses.
UNIVERSITY_ACRONYMS = {
    "EPFL": "Ecole Polytechnique Federale de Lausanne",
    "ETH": "ETH Zurich",
    "ETHZ": "ETH Zurich",
    "MIT": "Massachusetts Institute of Technology",
    "UCL": "University College London",
    "NUS": "National University of Singapore",
    "NTU": "Nanyang Technological University",
    "TUM": "Technical University of Munich",
    "KAIST": "Korea Advanced Institute of Science and Technology",
    "UBC": "University of British Columbia",
    "ANU": "Australian National University",
    "HKUST": "Hong Kong University of Science and Technology",
    "CMU": "Carnegie Mellon University",
    "UCB": "University of California, Berkeley",
    "UPENN": "University of Pennsylvania",
    "CALTECH": "California Institute of Technology",
}


def _geocode(query: str, timeout: int = 10):
    """Single geocode attempt. Returns (tz_name, address) or (None, None)."""
    try:
        location = geolocator.geocode(query, timeout=timeout)
        if location:
            tz_name = tf.timezone_at(lng=location.longitude, lat=location.latitude)
            if tz_name:
                return tz_name, location.address
        return None, None
    except Exception:
        return None, None


def _wikipedia_coordinates(uni_name: str):
    """
    Looks up a university by name on Wikipedia and returns (lat, lon, title)
    if a matching page exists and carries geocoordinates. Wikipedia's search
    is far more tolerant of acronyms, abbreviations, and alternate names than
    Nominatim's exact-match geocoder, so this catches many cases the acronym
    table doesn't cover. Returns (None, None, None) on any failure.
    """
    try:
        # Step 1: find the best-matching Wikipedia page title.
        search_resp = requests.get(
            WIKIPEDIA_API_URL,
            params={
                "action": "query",
                "list": "search",
                "srsearch": uni_name,
                "format": "json",
                "srlimit": 1,
            },
            timeout=10,
            headers=_HTTP_HEADERS,
        )
        search_resp.raise_for_status()
        search_results = search_resp.json().get("query", {}).get("search", [])
        if not search_results:
            return None, None, None
        page_title = search_results[0]["title"]

        # Step 2: fetch coordinates for that page, if it has any.
        coord_resp = requests.get(
            WIKIPEDIA_API_URL,
            params={
                "action": "query",
                "prop": "coordinates",
                "titles": page_title,
                "format": "json",
            },
            timeout=10,
            headers=_HTTP_HEADERS,
        )
        coord_resp.raise_for_status()
        pages = coord_resp.json().get("query", {}).get("pages", {})
        for page in pages.values():
            coords = page.get("coordinates")
            if coords:
                return coords[0]["lat"], coords[0]["lon"], page_title

        # Page exists but has no coordinates on it.
        return None, None, page_title
    except Exception:
        return None, None, None


def get_timezone_from_university(uni_name: str):
    """
    Finds the IANA timezone for a university using text geolocation lookup.

    Nominatim (the free OSM geocoder) is picky and usually only matches an
    institution's full official name as tagged in OSM data, so a single raw
    query often fails for acronyms like "EPFL" or "MIT". This tries several
    fallback strategies, in order, before giving up:
      1. The name exactly as typed, geocoded directly.
      2. A known acronym expanded to its full official name (hand-maintained
         table — fast, no network call beyond the geocode itself).
      3. A Wikipedia search, reading coordinates straight off the matched
         page. General-purpose fallback for anything not in the table.
      4. If Wikipedia found a page but no coordinates, geocode its canonical
         title instead of the raw query.
      5. The name with "University" appended, as a last-ditch hint.
    """
    query = uni_name.strip()
    if not query:
        return None, None

    # Strategy 1: raw input as typed.
    tz_name, address = _geocode(query)
    if tz_name:
        return tz_name, address

    # Strategy 2: known acronym -> full name.
    expanded = UNIVERSITY_ACRONYMS.get(query.upper())
    if expanded:
        tz_name, address = _geocode(expanded)
        if tz_name:
            return tz_name, address

    # Strategy 3: Wikipedia lookup. This is the general-purpose fallback for
    # anything not in the hand-maintained acronym table above — it resolves
    # acronyms, abbreviations, and non-English names by finding the closest
    # matching Wikipedia page and reading its geocoordinates directly, so it
    # doesn't even need Nominatim to succeed.
    lat, lon, wiki_title = _wikipedia_coordinates(query)
    if lat is not None and lon is not None:
        tz_name = tf.timezone_at(lng=lon, lat=lat)
        if tz_name:
            return tz_name, wiki_title

    # Strategy 4: Wikipedia found a page but it had no coordinates — try
    # geocoding its canonical title, which is often more Nominatim-friendly
    # than the raw query (e.g. expands "EPFL" to its full official name).
    if wiki_title and wiki_title.strip().lower() != query.lower():
        tz_name, address = _geocode(wiki_title)
        if tz_name:
            return tz_name, address

    # Strategy 5: append "University" as a last-ditch disambiguating hint.
    if "university" not in query.lower():
        tz_name, address = _geocode(f"{query} University")
        if tz_name:
            return tz_name, address

    return None, None


def convert_to_ist(deadline_date, deadline_time, timezone_str: str) -> tuple:
    """Converts a localized target datetime into Indian Standard Time (IST)."""
    local_tz = ZoneInfo(timezone_str)
    ist_tz = ZoneInfo("Asia/Kolkata")

    naive_dt = datetime.combine(deadline_date, deadline_time)
    localized_dt = naive_dt.replace(tzinfo=local_tz)
    ist_dt = localized_dt.astimezone(ist_tz)

    # dst() returns a timedelta (or None) representing the DST offset.
    # Comparing it to timedelta(0) tells us whether DST is actually in effect,
    # unlike comparing it to a `time` object, which is a type mismatch that
    # evaluates to True almost regardless of the real DST state.
    dst_offset = localized_dt.dst()
    is_dst = dst_offset is not None and dst_offset != timedelta(0)

    formatted_ist = ist_dt.strftime("%A, %B %d, %Y at %I:%M %p")
    return formatted_ist, ist_dt, is_dst


def days_until_deadline(deadline_str):
    """
    Returns the integer number of days between today and `deadline_str`
    (negative if overdue), or None if the deadline is missing/unparseable.
    Use this for filtering/sorting/metrics — it's stable regardless of how
    `classify_deadline` chooses to word its label.
    """
    if not deadline_str or not isinstance(deadline_str, str):
        return None
    try:
        deadline = datetime.fromisoformat(deadline_str).date()
    except ValueError:
        return None
    return (deadline - datetime.now(ZoneInfo("Asia/Kolkata")).date()).days


def parse_deadline(deadline_str):
    """ISO string -> datetime (or None)."""
    if not deadline_str or not isinstance(deadline_str, str):
        return None
    try:
        return datetime.fromisoformat(deadline_str)
    except ValueError:
        return None


def ist_iso(d, t):
    """Combine a date and time entered in IST into the ISO string we store."""
    return datetime.combine(d, t).replace(tzinfo=ZoneInfo("Asia/Kolkata")).isoformat()


def classify_deadline(deadline_str):
    """
    Returns a dynamic, human-readable deadline label, e.g. "Within 5 days",
    "Due today", or "Overdue by 3 days" — the exact day count is always
    shown rather than snapping to fixed buckets like "Within 7/15/30 days".
    """
    if not deadline_str:
        return "No deadline"

    try:
        deadline = datetime.fromisoformat(deadline_str).date()
    except ValueError:
        return "Invalid date"

    delta = (deadline - date.today()).days

    if delta < 0:
        overdue_by = abs(delta)
        return f"Overdue by {overdue_by} day{'s' if overdue_by != 1 else ''}"
    if delta == 0:
        return "Due today"
    return f"Within {delta} day{'s' if delta != 1 else ''}"


def _extract_day_count(val):
    """Pulls the integer day count out of a dynamic deadline label, if any."""
    if not isinstance(val, str):
        return None
    match = re.search(r"(\d+)", val)
    return int(match.group(1)) if match else None


def color_deadline_status(val):
    """
    Colors a deadline label by urgency tier, based on the day count embedded
    in the label rather than an exact string match — so it works regardless
    of the specific number of days shown (5, 12, 47, whatever).
    """
    if not isinstance(val, str):
        return ""

    if val.startswith("Overdue"):
        return "background-color: #ffcccc; color: #7a0000; font-weight: bold;"
    if val == "Due today":
        return "background-color: #ffdddd; color: #b00020; font-weight: bold;"

    days = _extract_day_count(val)
    if days is None:
        return ""  # "No deadline" / "Invalid date" — no highlight

    if days <= 7:
        return "background-color: #ffdddd; color: #b00020;"
    if days <= 15:
        return "background-color: #fff4cc; color: #8a6d00;"
    if days <= 30:
        return "background-color: #ddffdd; color: #0a6c2f;"
    return ""  # further out than 30 days — no special highlight


def color_priority(val):
    if val == "High":
        return "color: #a40000; font-weight: bold;"
    elif val == "Medium":
        return "color: #8a5a00;"
    elif val == "Low":
        return "color: #1e7e34;"
    return ""



















def export_dataframe(df, export_dir, stem):
    export_dir = Path(export_dir)
    export_dir.mkdir(parents=True, exist_ok=True)

    csv_path = export_dir / f"{stem}.csv"
    xlsx_path = export_dir / f"{stem}.xlsx"

    df.to_csv(csv_path, index=False)
    df.to_excel(xlsx_path, index=False)

    return csv_path, xlsx_path


# def get_timezone_from_university(uni_name: str):
#     """
#     Finds the exact IANA timezone string for a university using text geolocation lookup.
#     """
#     try:
#         # Search global map data for the university text string
#         location = geolocator.geocode(uni_name, timeout=10)
        
#         if location:
#             # Query the offline timezone polygon boundary database
#             tz_name = tf.timezone_at(lng=location.longitude, lat=location.latitude)
#             return tz_name, location.address
#         return None, None
#     except Exception:
#         return None, None


# Common acronyms/short names that Nominatim usually fails to match directly,
# mapped to a fuller name it can resolve. Extend this as you hit more misses.
UNIVERSITY_ACRONYMS = {
    "EPFL": "Ecole Polytechnique Federale de Lausanne",
    "ETH": "ETH Zurich",
    "ETHZ": "ETH Zurich",
    "MIT": "Massachusetts Institute of Technology",
    "UCL": "University College London",
    "NUS": "National University of Singapore",
    "NTU": "Nanyang Technological University",
    "TUM": "Technical University of Munich",
    "KAIST": "Korea Advanced Institute of Science and Technology",
    "UBC": "University of British Columbia",
    "ANU": "Australian National University",
    "HKUST": "Hong Kong University of Science and Technology",
    "CMU": "Carnegie Mellon University",
    "UCB": "University of California, Berkeley",
    "UPENN": "University of Pennsylvania",
    "CALTECH": "California Institute of Technology",
}


def _geocode(query: str, timeout: int = 10):
    """Single geocode attempt. Returns (tz_name, address) or (None, None)."""
    try:
        location = geolocator.geocode(query, timeout=timeout)
        if location:
            tz_name = tf.timezone_at(lng=location.longitude, lat=location.latitude)
            if tz_name:
                return tz_name, location.address
        return None, None
    except Exception:
        return None, None


def _wikipedia_coordinates(uni_name: str):
    """
    Looks up a university by name on Wikipedia and returns (lat, lon, title)
    if a matching page exists and carries geocoordinates. Wikipedia's search
    is far more tolerant of acronyms, abbreviations, and alternate names than
    Nominatim's exact-match geocoder, so this catches many cases the acronym
    table doesn't cover. Returns (None, None, None) on any failure.
    """
    try:
        # Step 1: find the best-matching Wikipedia page title.
        search_resp = requests.get(
            WIKIPEDIA_API_URL,
            params={
                "action": "query",
                "list": "search",
                "srsearch": uni_name,
                "format": "json",
                "srlimit": 1,
            },
            timeout=10,
            headers=_HTTP_HEADERS,
        )
        search_resp.raise_for_status()
        search_results = search_resp.json().get("query", {}).get("search", [])
        if not search_results:
            return None, None, None
        page_title = search_results[0]["title"]

        # Step 2: fetch coordinates for that page, if it has any.
        coord_resp = requests.get(
            WIKIPEDIA_API_URL,
            params={
                "action": "query",
                "prop": "coordinates",
                "titles": page_title,
                "format": "json",
            },
            timeout=10,
            headers=_HTTP_HEADERS,
        )
        coord_resp.raise_for_status()
        pages = coord_resp.json().get("query", {}).get("pages", {})
        for page in pages.values():
            coords = page.get("coordinates")
            if coords:
                return coords[0]["lat"], coords[0]["lon"], page_title

        # Page exists but has no coordinates on it.
        return None, None, page_title
    except Exception:
        return None, None, None


def get_timezone_from_university(uni_name: str):
    """
    Finds the IANA timezone for a university using text geolocation lookup.

    Nominatim (the free OSM geocoder) is picky and usually only matches an
    institution's full official name as tagged in OSM data, so a single raw
    query often fails for acronyms like "EPFL" or "MIT". This tries several
    fallback strategies, in order, before giving up:
      1. The name exactly as typed, geocoded directly.
      2. A known acronym expanded to its full official name (hand-maintained
         table — fast, no network call beyond the geocode itself).
      3. A Wikipedia search, reading coordinates straight off the matched
         page. General-purpose fallback for anything not in the table.
      4. If Wikipedia found a page but no coordinates, geocode its canonical
         title instead of the raw query.
      5. The name with "University" appended, as a last-ditch hint.
    """
    query = uni_name.strip()
    if not query:
        return None, None

    # Strategy 1: raw input as typed.
    tz_name, address = _geocode(query)
    if tz_name:
        return tz_name, address

    # Strategy 2: known acronym -> full name.
    expanded = UNIVERSITY_ACRONYMS.get(query.upper())
    if expanded:
        tz_name, address = _geocode(expanded)
        if tz_name:
            return tz_name, address

    # Strategy 3: Wikipedia lookup. This is the general-purpose fallback for
    # anything not in the hand-maintained acronym table above — it resolves
    # acronyms, abbreviations, and non-English names by finding the closest
    # matching Wikipedia page and reading its geocoordinates directly, so it
    # doesn't even need Nominatim to succeed.
    lat, lon, wiki_title = _wikipedia_coordinates(query)
    if lat is not None and lon is not None:
        tz_name = tf.timezone_at(lng=lon, lat=lat)
        if tz_name:
            return tz_name, wiki_title

    # Strategy 4: Wikipedia found a page but it had no coordinates — try
    # geocoding its canonical title, which is often more Nominatim-friendly
    # than the raw query (e.g. expands "EPFL" to its full official name).
    if wiki_title and wiki_title.strip().lower() != query.lower():
        tz_name, address = _geocode(wiki_title)
        if tz_name:
            return tz_name, address

    # Strategy 5: append "University" as a last-ditch disambiguating hint.
    if "university" not in query.lower():
        tz_name, address = _geocode(f"{query} University")
        if tz_name:
            return tz_name, address

    return None, None


def convert_to_ist(deadline_date, deadline_time, timezone_str: str) -> tuple:
    """Converts a localized target datetime into Indian Standard Time (IST)."""
    local_tz = ZoneInfo(timezone_str)
    ist_tz = ZoneInfo("Asia/Kolkata")

    naive_dt = datetime.combine(deadline_date, deadline_time)
    localized_dt = naive_dt.replace(tzinfo=local_tz)
    ist_dt = localized_dt.astimezone(ist_tz)

    # dst() returns a timedelta (or None) representing the DST offset.
    # Comparing it to timedelta(0) tells us whether DST is actually in effect,
    # unlike comparing it to a `time` object, which is a type mismatch that
    # evaluates to True almost regardless of the real DST state.
    dst_offset = localized_dt.dst()
    is_dst = dst_offset is not None and dst_offset != timedelta(0)

    formatted_ist = ist_dt.strftime("%A, %B %d, %Y at %I:%M %p")
    return formatted_ist, ist_dt, is_dst