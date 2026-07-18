import streamlit as st
from auth import require_login

current_user = require_login()

# st.title("Analysis")


# Authentication ==============




import streamlit as st

from database import (
    delete_application,
    get_all_applications,
    get_application,
    init_db,
    update_application,
)
from models import PRIORITIES, STATUSES
from utils import rows_to_dataframe

init_db()
st.title("🗂️ Manage Applications")

rows = get_all_applications()
df = rows_to_dataframe(rows)

if df.empty:
    st.warning("No applications available.")
    st.stop()

# print(df)
st.subheader("Current applications")
st.dataframe(df, use_container_width=True)

ids = df["id"].tolist()

selected_id = st.selectbox("Choose application ID", ids)
record = get_application(int(selected_id))

st.subheader("Edit selected application")
with st.form("edit_form"):
    university = st.text_input("University *", value=record["university"] or "")
    department = st.text_input("Department", value=record["department"] or "")
    program = st.text_input("Program *", value=record["program"] or "")
    country = st.text_input("Country", value=record["country"] or "")
    supervisor_name = st.text_input("Supervisor name", value=record["supervisor_name"] or "")
    supervisor_email = st.text_input("Supervisor email", value=record["supervisor_email"] or "")
    portal_link = st.text_input("Portal link", value=record["portal_link"] or "")
    deadline = st.text_input("Deadline (YYYY-MM-DD)", value=record["deadline"] or "")
    fee = st.number_input("Application fee", min_value=0.0, step=1.0, value=float(record["fee"] or 0))
    fee_paid = st.checkbox("Fee paid", value=bool(record["fee_paid"]))
    status = st.selectbox("Status", STATUSES, index=STATUSES.index(record["status"]) if record["status"] in STATUSES else 0)
    priority = st.selectbox("Priority", PRIORITIES, index=PRIORITIES.index(record["priority"]) if record["priority"] in PRIORITIES else 1)
    contacted_supervisor = st.checkbox("Supervisor contacted", value=bool(record["contacted_supervisor"]))
    notes = st.text_area("Notes", value=record["notes"] or "")
    save_btn = st.form_submit_button("Update application")

if save_btn:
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
            "deadline": deadline.strip() or None,
            "fee": fee,
            "fee_paid": fee_paid,
            "status": status,
            "priority": priority,
            "contacted_supervisor": contacted_supervisor,
            "notes": notes.strip(),
        },
    )
    st.success("Application updated. Refresh page if needed.")

st.subheader("Delete application")
if st.button("Delete selected application", type="primary"):
    delete_application(int(selected_id))
    st.success("Application deleted. Refresh page if needed.")
