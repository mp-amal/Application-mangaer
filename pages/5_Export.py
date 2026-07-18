import streamlit as st
from auth import require_login

current_user = require_login()

# st.title("Analysis")


# Authentication ==============



from pathlib import Path
import streamlit as st

from database import get_all_applications, init_db
from utils import export_dataframe, rows_to_dataframe

init_db()
st.title("📦 Export / Backup")

df = rows_to_dataframe(get_all_applications())
if df.empty:
    st.warning("No applications to export yet.")
    st.stop()

export_dir = Path(__file__).resolve().parent.parent / "exports"
csv_path, xlsx_path = export_dataframe(df, export_dir, "phd_applications_export")

st.success("Export files generated.")

with open(csv_path, "rb") as f:
    st.download_button("Download CSV", data=f, file_name=csv_path.name, mime="text/csv")

with open(xlsx_path, "rb") as f:
    st.download_button(
        "Download Excel",
        data=f,
        file_name=xlsx_path.name,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
