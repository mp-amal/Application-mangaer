import zoneinfo
from datetime import datetime, time
from zoneinfo import ZoneInfo

import streamlit as st

from database import create_application, upsert_document
from models import COUNTRY_TIMEZONES, DEFAULT_DOCUMENTS, PRIORITIES, STATUSES
from ui import header, page
from utils import convert_to_ist, get_timezone_from_university


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def lookup_timezone(name: str):
    """Cached so typing doesn't hammer the geocoding services."""
    return get_timezone_from_university(name)


page("Add application", "➕")
header("➕", "Add an application", "Two quick steps: when is it due, then the details.")

# ---------------------------------------------------------------- Step 1
with st.container(border=True):
    st.subheader("1. Where and when")
    col_uni, col_mode = st.columns([2, 1])
    university_name = col_uni.text_input(
        "University", placeholder="e.g. EPFL, ETH Zurich, University of Cambridge"
    )
    mode = col_mode.selectbox("Time zone", list(COUNTRY_TIMEZONES.keys()), help="'Auto-Detect' finds it from the university name.")
    preset = COUNTRY_TIMEZONES[mode]
    if preset == "CUSTOM":
        target_tz = st.text_input("Time zone name", value="Europe/Zurich", help="e.g. Europe/Amsterdam, Asia/Seoul").strip()
    else:
        target_tz = preset

    d1, d2 = st.columns(2)
    deadline_date = d1.date_input("Deadline date (local time)", value=datetime.today())
    deadline_time = d2.time_input("Deadline time (local time)", value=time(23, 59))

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
            st.caption(f"Time zone: {detected} ({'daylight saving' if dst_on else 'standard time'}) · matched: {place}")
    else:
        st.caption("Type a university name to see the deadline in Indian time.")

# ---------------------------------------------------------------- Step 2
with st.form("add_application_form", clear_on_submit=True):
    st.subheader("2. Details")
    program = st.text_input("Program *", placeholder="e.g. PhD in Physics")
    c1, c2 = st.columns(2)
    status = c1.selectbox("Status", STATUSES, index=1)
    priority = c2.selectbox("Priority", PRIORITIES, index=1)
    portal_link = st.text_input("Application portal link", placeholder="https://...")
    c3, c4 = st.columns(2)
    supervisor_name = c3.text_input("Supervisor")
    supervisor_email = c4.text_input("Supervisor email")

    with st.expander("More details (optional)"):
        department = st.text_input("Department")
        country = st.text_input("Country")
        f1, f2 = st.columns(2)
        fee = f1.number_input("Application fee", min_value=0.0, step=1.0)
        fee_paid = f2.checkbox("Fee paid")
        contacted_supervisor = st.checkbox("I've contacted the supervisor")
        notes = st.text_area("Notes")
        selected_docs = st.multiselect("Document checklist to create", DEFAULT_DOCUMENTS, default=DEFAULT_DOCUMENTS)

    submitted = st.form_submit_button("Save application", type="primary", disabled=ist_dt is None)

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
