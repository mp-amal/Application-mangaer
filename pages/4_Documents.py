import streamlit as st
from auth import require_login

current_user = require_login()

# st.title("Analysis")


# Authentication ==============



import streamlit as st

from database import get_all_applications, get_documents_for_application, init_db, upsert_document
from models import DEFAULT_DOCUMENTS
from utils import rows_to_dataframe

init_db()
st.title("📄 Document Tracker")

apps = rows_to_dataframe(get_all_applications())
apps = apps[~apps["status"].isin(["Submited", "Rejected"])]
apps
if apps.empty:
    st.warning("Add an application first.")
    st.stop()

label_map = {row["id"]: f'{row["id"]} - {row["university"]} ({row["program"]})' for _, row in apps.iterrows()}
selected_id = st.selectbox("Choose application", list(label_map.keys()), format_func=lambda x: label_map[x])

docs = rows_to_dataframe(get_documents_for_application(int(selected_id)))
# docs
st.subheader("Existing documents")
if docs.empty:
    st.info("No document rows exist yet for this application.")
else:
    st.dataframe(docs[["document_name", "required", "ready", "file_path", "notes"]], use_container_width=True)

st.subheader("Add / update a document")
with st.form("doc_form"):
    document_name = st.selectbox("Document name", DEFAULT_DOCUMENTS + ["Other"])
    custom_name = st.text_input("Custom document name (used only if 'Other' selected)")
    required = st.checkbox("Required", value=True)
    ready = st.checkbox("Ready")
    file_path = st.text_input("File path")
    notes = st.text_area("Notes")
    save_doc = st.form_submit_button("Save document")

if save_doc:
    final_name = custom_name.strip() if document_name == "Other" else document_name
    if not final_name:
        st.error("Document name is required.")
    else:
        upsert_document(int(selected_id), final_name, required, ready, file_path.strip(), notes.strip())
        st.success("Document saved/updated.")
