import streamlit as st

from database import create_application, init_db, upsert_document
from models import DEFAULT_DOCUMENTS, PRIORITIES, STATUSES

init_db()
st.title("➕ Add New Application")

with st.form("add_application_form", clear_on_submit=True):
    university = st.text_input("University *")
    department = st.text_input("Department")
    program = st.text_input("Program *")
    country = st.text_input("Country")
    supervisor_name = st.text_input("Supervisor name")
    supervisor_email = st.text_input("Supervisor email")
    portal_link = st.text_input("Portal link")
    deadline = st.date_input("Deadline", value=None)
    fee = st.number_input("Application fee", min_value=0.0, step=1.0)
    fee_paid = st.checkbox("Fee paid")
    status = st.selectbox("Status", STATUSES, index=1)
    priority = st.selectbox("Priority", PRIORITIES, index=1)
    contacted_supervisor = st.checkbox("Supervisor contacted")
    notes = st.text_area("Notes")

    st.markdown("### Default document checklist")
    selected_docs = st.multiselect(
        "Documents to create for this application",
        DEFAULT_DOCUMENTS,
        default=DEFAULT_DOCUMENTS,
    )

    submitted = st.form_submit_button("Save application")

if submitted:
    if not university.strip() or not program.strip():
        st.error("University and Program are required.")
    else:
        app_id = create_application(
            {
                "university": university.strip(),
                "department": department.strip(),
                "program": program.strip(),
                "country": country.strip(),
                "supervisor_name": supervisor_name.strip(),
                "supervisor_email": supervisor_email.strip(),
                "portal_link": portal_link.strip(),
                "deadline": deadline.isoformat() if deadline else None,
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

        st.success(f"Application saved with ID {app_id}.")
