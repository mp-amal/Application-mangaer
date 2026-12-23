# import streamlit as st
# from sqlalchemy import text

# conn = st.connection("neon", type="sql", pool_pre_ping=True)

# # Create the table if it doesn't exist
# with conn.session as s:
#     s.execute(text("""
#         CREATE TABLE IF NOT EXISTS applications (
#             id SERIAL PRIMARY KEY,
#             university TEXT NOT NULL,
#             supervisor TEXT,
#             deadline DATE,
#             status TEXT DEFAULT 'Planned'
#         )
#     """))
#     s.commit()

# # Add a row
# with st.form("add", clear_on_submit=True):
#     uni = st.text_input("University")
#     sup = st.text_input("Supervisor")
#     deadline = st.date_input("Deadline")
#     if st.form_submit_button("Save") and uni:
#         with conn.session as s:
#             s.execute(
#                 text("INSERT INTO applications (university, supervisor, deadline) "
#                      "VALUES (:u, :s, :d)"),
#                 {"u": uni, "s": sup, "d": deadline},
#             )
#             s.commit()

# # Show the rows (ttl=0 means always fetch fresh data)
# st.dataframe(conn.query("SELECT * FROM applications ORDER BY deadline", ttl=0))


import json
import os
import zoneinfo
from datetime import datetime, time
from zoneinfo import ZoneInfo

import requests
import streamlit as st
from bs4 import BeautifulSoup
from google import genai

from database import create_application, upsert_document
from models import COUNTRY_TIMEZONES, DEFAULT_DOCUMENTS, PRIORITIES, STATUSES
from ui import header, page
from utils import convert_to_ist, get_timezone_from_university


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def lookup_timezone(name: str):
    """Cached so typing doesn't hammer the geocoding services."""
    return get_timezone_from_university(name)


def extract_phd_details(target_url: str, api_key: str) -> dict:
    """Scrapes webpage text and uses Gemini to return structured PhD details."""
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(target_url, headers=headers, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    page_text = " ".join(soup.get_text(separator=" ").split())[:30000]

    client = genai.Client(api_key=api_key)
    prompt = f"""
    Extract PhD application details from the webpage text below.
    Return ONLY a valid JSON object (no markdown fences, no extra text) with these exact keys.
    If a field is not mentioned, use "" (or 0.0 for fee, or null for deadline_date/deadline_time).

    {{
      "university": "",
      "program": "",
      "project_details": "Concise summary of the research project / topic / thesis description",
      "department": "",
      "country": "",
      "supervisor_name": "",
      "supervisor_email": "",
      "fee": 0.0,
      "deadline_date": "YYYY-MM-DD or null",
      "deadline_time": "HH:MM (24-hour) or null",
      "notes": "Any key funding, stipend, or eligibility highlights"
    }}

    Webpage Text:
    {page_text}
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    raw = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(raw)


page("Add application", "➕")
header("➕", "Add an application", "Two quick steps: when is it due, then the details.")

# ---------------------------------------------------------------- Optional URL Autofill
with st.expander("✨ Autofill from application URL (optional)"):
    u1, u2 = st.columns([2, 1])
    extract_url = u1.text_input("PhD application / posting URL", placeholder="https://...")
    api_key = u2.text_input(
        "AQ.Ab8RN6Js8kj9wYw46Z_0voHDM6rRAV0IOEkLF_ZlSu-WMenb5g",
        type="password",
        value=os.getenv("AQ.Ab8RN6Js8kj9wYw46Z_0voHDM6rRAV0IOEkLF_ZlSu-WMenb5g", ""),
        help="Or set GEMINI_API_KEY in your environment.",
    )
    if st.button("Autofill details", type="secondary"):
        if not extract_url.strip():
            st.warning("Paste a URL first.")
        elif not api_key.strip():
            st.warning("Provide a Gemini API key.")
        else:
            try:
                with st.spinner("Fetching page and extracting details..."):
                    data = extract_phd_details(extract_url.strip(), api_key.strip())

                st.session_state["portal_link"] = extract_url.strip()
                for field in [
                    "university",
                    "program",
                    "project_details",
                    "department",
                    "country",
                    "supervisor_name",
                    "supervisor_email",
                    "notes",
                ]:
                    if data.get(field):
                        st.session_state[field] = str(data[field])

                if data.get("fee"):
                    st.session_state["fee"] = float(data["fee"])

                if data.get("deadline_date") and data["deadline_date"] != "null":
                    try:
                        st.session_state["deadline_date"] = datetime.strptime(
                            data["deadline_date"], "%Y-%m-%d"
                        ).date()
                    except ValueError:
                        pass

                if data.get("deadline_time") and data["deadline_time"] != "null":
                    try:
                        st.session_state["deadline_time"] = datetime.strptime(
                            data["deadline_time"], "%H:%M"
                        ).time()
                    except ValueError:
                        pass

                st.toast("Details autofilled! Review below and save.", icon="✅")
                st.rerun()
            except Exception as e:
                st.error(f"Could not extract details: {e}")

# ---------------------------------------------------------------- Step 1
with st.container(border=True):
    st.subheader("1. Where and when")
    col_uni, col_mode = st.columns([2, 1])
    university_name = col_uni.text_input(
        "University",
        placeholder="e.g. EPFL, ETH Zurich, University of Cambridge",
        key="university",
    )
    mode = col_mode.selectbox(
        "Time zone",
        list(COUNTRY_TIMEZONES.keys()),
        help="'Auto-Detect' finds it from the university name.",
    )
    preset = COUNTRY_TIMEZONES[mode]
    if preset == "CUSTOM":
        target_tz = st.text_input(
            "Time zone name",
            value="Europe/Zurich",
            help="e.g. Europe/Amsterdam, Asia/Seoul",
        ).strip()
    else:
        target_tz = preset

    d1, d2 = st.columns(2)
    deadline_date = d1.date_input(
        "Deadline date (local time)",
        value=st.session_state.get("deadline_date", datetime.today()),
        key="deadline_date",
    )
    deadline_time = d2.time_input(
        "Deadline time (local time)",
        value=st.session_state.get("deadline_time", time(23, 59)),
        key="deadline_time",
    )

    ist_dt = None
    if university_name.strip():
        detected, place = None, "Chosen time zone"
        if target_tz == "AUTO":
            with st.spinner("Finding the university's time zone..."):
                detected, place = lookup_timezone(university_name.strip())
        elif target_tz in zoneinfo.available_timezones():
            detected = target_tz

        if not detected:
            st.error(
                f"Couldn't work out the time zone for '{university_name}'. "
                "Pick a preset from the Time zone list, or type the full university name."
            )
        else:
            ist_text, ist_dt, dst_on = convert_to_ist(deadline_date, deadline_time, detected)
            now = datetime.now(ZoneInfo("Asia/Kolkata"))
            st.success(f"In India that's **{ist_text} IST**")
            if now > ist_dt:
                st.warning("This deadline has already passed in India.")
            else:
                left = ist_dt - now
                hours, rem = divmod(left.seconds, 3600)
                st.info(f"⏳ {left.days} days, {hours} hours, {rem // 60} minutes left")
            st.caption(
                f"Time zone: {detected} ({'daylight saving' if dst_on else 'standard time'}) · matched: {place}"
            )
    else:
        st.caption("Type a university name to see the deadline in Indian time.")

# ---------------------------------------------------------------- Step 2
with st.form("add_application_form", clear_on_submit=True):
    st.subheader("2. Details")
    program = st.text_input("Program *", placeholder="e.g. PhD in Physics", key="program")
    project_details = st.text_area(
        "Project details",
        placeholder="Brief summary of the PhD project / research topic",
        key="project_details",
    )
    c1, c2 = st.columns(2)
    status = c1.selectbox("Status", STATUSES, index=1)
    priority = c2.selectbox("Priority", PRIORITIES, index=1)
    portal_link = st.text_input(
        "Application portal link", placeholder="https://...", key="portal_link"
    )
    c3, c4 = st.columns(2)
    supervisor_name = c3.text_input("Supervisor", key="supervisor_name")
    supervisor_email = c4.text_input("Supervisor email", key="supervisor_email")

    with st.expander("More details (optional)"):
        department = st.text_input("Department", key="department")
        country = st.text_input("Country", key="country")
        f1, f2 = st.columns(2)
        fee = f1.number_input("Application fee", min_value=0.0, step=1.0, key="fee")
        fee_paid = f2.checkbox("Fee paid")
        contacted_supervisor = st.checkbox("I've contacted the supervisor")
        notes = st.text_area("Notes", key="notes")
        selected_docs = st.multiselect(
            "Document checklist to create", DEFAULT_DOCUMENTS, default=DEFAULT_DOCUMENTS
        )

    submitted = st.form_submit_button(
        "Save application", type="primary", disabled=ist_dt is None
    )

if ist_dt is None:
    st.caption("The Save button unlocks once step 1 shows a deadline.")

if submitted:
    if not university_name.strip() or not program.strip():
        st.error("Please fill in the university and the program.")
    else:
        app_id = create_application(
            {
                "university": university_name.strip(),
                "department": department.strip(),
                "program": program.strip(),
                "project_details": project_details.strip(),
                "country": country.strip(),
                "supervisor_name": supervisor_name.strip(),
                "supervisor_email": supervisor_email.strip(),
                "portal_link": portal_link.strip(),
                "deadline": ist_dt.isoformat(),
                "fee": fee,
                "fee_paid": fee_paid,
                "status": status,
                "priority": priority,
                "contacted_supervisor": contacted_supervisor,
                "notes": notes.strip(),
            }
        )
        for doc in selected_docs:
            upsert_document(app_id, doc, True, False, "", "")
        st.success(f"Saved! {university_name.strip()} — {program.strip()} is on your list.")
        st.page_link("pages/1_Dashboard.py", label="Go to Dashboard", icon="📊")