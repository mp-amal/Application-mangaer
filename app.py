from pathlib import Path
import streamlit as st

from database import init_db

init_db()

st.set_page_config(page_title="PhD Application Manager", page_icon="🎓", layout="wide")
st.title("🎓 PhD Application Manager")
st.markdown(
    "Manage deadlines, documents, supervisors, fees, portals, and progress in one place."
)

st.info("Use the sidebar to open Dashboard, Add Application, Manage Applications, Documents, and Export.")

st.subheader("Quick actions")
c1, c2 = st.columns(2)
with c1:
    st.page_link("pages/1_Dashboard.py", label="Open Dashboard", icon="📊")
with c2:
    st.page_link("pages/2_Add_Application.py", label="Add New Application", icon="➕")

db_path = Path(__file__).resolve().parent / "phd_applications.db"
if db_path.exists():
    with open(db_path, "rb") as f:
        st.download_button(
            "Download DB backup",
            data=f,
            file_name="phd_applications_backup.db",
            mime="application/octet-stream",
        )
