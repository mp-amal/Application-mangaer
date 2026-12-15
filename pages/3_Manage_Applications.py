from datetime import datetime, time

import streamlit as st

from database import delete_application, get_all_applications, get_application, update_application
from models import PRIORITIES, STATUSES
from ui import header, page
from utils import ist_iso, parse_deadline, rows_to_dataframe

page("Manage", "🗂️")
header("🗂️", "Edit applications", "Pick one, change what you need, save.")

df = rows_to_dataframe(get_all_applications())
if df.empty:
    st.info("No applications yet.")
    st.page_link("pages/2_Add_Application.py", label="Add your first application", icon="➕")
    st.stop()

query = st.text_input("Search", placeholder="🔎  Filter the list below", label_visibility="collapsed")
if query.strip():
    mask = df["university"].str.contains(query, case=False, na=False) | df["program"].str.contains(query, case=False, na=False)
    df = df[mask]
if df.empty:
    st.info("No match.")
    st.stop()

labels = {int(r["id"]): f'{r["university"]} — {r["program"]}  ({r["status"]})' for _, r in df.iterrows()}
selected_id = st.selectbox("Application", list(labels), format_func=labels.get)
record = get_application(int(selected_id))

current_dt = parse_deadline(record["deadline"])
default_date = current_dt.date() if current_dt else datetime.today().date()
default_time = current_dt.time().replace(tzinfo=None) if current_dt else time(23, 59)

with st.form(f"edit_form_{selected_id}"):
    c1, c2 = st.columns(2)
    university = c1.text_input("University *", value=record["university"] or "")
    program = c2.text_input("Program *", value=record["program"] or "")
    department = c1.text_input("Department", value=record["department"] or "")
    country = c2.text_input("Country", value=record["country"] or "")

    s1, s2 = st.columns(2)
    status_options = STATUSES if record["status"] in STATUSES else [record["status"]] + STATUSES
    status = s1.selectbox("Status", status_options, index=status_options.index(record["status"]) if record["status"] in status_options else 0)
    priority = s2.selectbox("Priority", PRIORITIES, index=PRIORITIES.index(record["priority"]) if record["priority"] in PRIORITIES else 1)

    d1, d2 = st.columns(2)
    deadline_date = d1.date_input("Deadline date (India time)", value=default_date)
    deadline_time = d2.time_input("Deadline time (India time)", value=default_time)
    portal_link = st.text_input("Portal link", value=record["portal_link"] or "")

    p1, p2 = st.columns(2)
    supervisor_name = p1.text_input("Supervisor", value=record["supervisor_name"] or "")
    supervisor_email = p2.text_input("Supervisor email", value=record["supervisor_email"] or "")

    f1, f2, f3 = st.columns([2, 1, 2])
    fee = f1.number_input("Application fee", min_value=0.0, step=1.0, value=float(record["fee"] or 0))
    fee_paid = f2.checkbox("Fee paid", value=bool(record["fee_paid"]))
    contacted = f3.checkbox("Supervisor contacted", value=bool(record["contacted_supervisor"]))
    notes = st.text_area("Notes", value=record["notes"] or "")
    save = st.form_submit_button("Save changes", type="primary")

if save:
    if not university.strip() or not program.strip():
        st.error("University and program can't be empty.")
    else:
        update_application(
            int(selected_id),
            {
                "university": university.strip(),
                "department": department.strip(),
                "program": program.strip(),
                "country": country.strip(),
                "supervisor_name": supervisor_name.strip(),
                "supervisor_email": supervisor_email.strip(),
                "portal_link": portal_link.strip(),
                "deadline": ist_iso(deadline_date, deadline_time),
                "fee": fee,
                "fee_paid": fee_paid,
                "status": status,
                "priority": priority,
                "contacted_supervisor": contacted,
                "notes": notes.strip(),
            },
        )
        st.success("Saved.")

with st.expander("🗑️ Delete this application"):
    st.write("This also removes its document checklist and can't be undone.")
    sure = st.checkbox("Yes, delete it", key=f"sure_{selected_id}")
    if st.button("Delete permanently", disabled=not sure, type="primary"):
        delete_application(int(selected_id))
        st.success("Deleted.")
        st.rerun()
