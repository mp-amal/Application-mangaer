import pandas as pd
import streamlit as st

from database import get_all_applications, get_documents_for_application, upsert_document
from models import DEFAULT_DOCUMENTS, DONE_STATUSES
from ui import header, page
from utils import rows_to_dataframe

page("Documents", "📄")
header("📄", "Documents", "Tick things off as they're ready.")

apps = rows_to_dataframe(get_all_applications())
if not apps.empty:
    apps = apps[~apps["status"].isin(DONE_STATUSES)]
if apps.empty:
    st.info("Add an application first, or all of yours are already submitted.")
    st.stop()

labels = {int(r["id"]): f'{r["university"]} — {r["program"]}' for _, r in apps.iterrows()}
selected_id = st.selectbox("Application", list(labels), format_func=labels.get)

docs = rows_to_dataframe(get_documents_for_application(int(selected_id)))

if docs.empty:
    st.info("No documents on the checklist yet. Add some below.")
else:
    required = docs[docs["required"] == 1]
    ready_n = int((required["ready"] == 1).sum())
    st.progress(ready_n / len(required) if len(required) else 1.0, text=f"{ready_n} of {len(required)} required documents ready")

    table = pd.DataFrame(
        {
            "Document": docs["document_name"],
            "Ready": docs["ready"].astype(bool),
            "Required": docs["required"].astype(bool),
            "Link": docs["file_path"].fillna(""),
            "Notes": docs["notes"].fillna(""),
        }
    )
    edited = st.data_editor(
        table,
        hide_index=True,
        width="stretch",
        disabled=["Document"],
        key=f"docs_{selected_id}",
        column_config={
            "Link": st.column_config.TextColumn("Link or location", help="Drive/Overleaf link, or where the file lives"),
        },
    )
    if st.button("Save checklist", type="primary"):
        for _, r in edited.iterrows():
            upsert_document(int(selected_id), r["Document"], r["Required"], r["Ready"], str(r["Link"]).strip(), str(r["Notes"]).strip())
        st.success("Checklist saved.")
        st.rerun()

with st.expander("➕ Add a document"):
    existing = set(docs["document_name"]) if not docs.empty else set()
    options = [d for d in DEFAULT_DOCUMENTS if d not in existing] + ["Other"]
    with st.form("add_doc", clear_on_submit=True):
        choice = st.selectbox("Document", options)
        custom = st.text_input("Name (if you chose Other)")
        if st.form_submit_button("Add"):
            name = custom.strip() if choice == "Other" else choice
            if name:
                upsert_document(int(selected_id), name, True, False, "", "")
                st.rerun()
            else:
                st.error("Please give the document a name.")
