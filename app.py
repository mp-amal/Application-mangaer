from pathlib import Path
import streamlit as st

from database import init_db

init_db()

st.set_page_config(page_title="Application Manager", page_icon="🎓", layout="wide")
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

st.markdown(
    '<a href="https://aas.org/jobregister" target="_blank"></a>',
    unsafe_allow_html=True
)
st.markdown("[aas job register](https://aas.org/jobregister)")
st.markdown("[EAS Job Directory](https://eas.unige.ch/jobs.jsp)")
st.markdown("[INSPIRE](https://inspirehep.net/jobs?sort=mostrecent&size=25&page=1&status=open&field_of_interest=astro-ph&rank=PHD)")
st.markdown("[Hyperspace](https://hyperspace.uni-frankfurt.de/category/jobs/)")
st.markdown("[EURAXESS](https://euraxess.ec.europa.eu/jobs/search?f%5B0%5D=job_research_field%3A34&f%5B1%5D=job_research_field%3A35&f%5B2%5D=job_research_field%3A37&f%5B3%5D=job_research_field%3A351&page=0)")
# b1, b2 = st.columns(2)


# with b1:
#     url = "https://www.google.com"

#     st.markdown(f"""
#     <a href="{url}" target="_blank" style="
#         display: inline-block;
#         padding: 14px 24px;
#         background: linear-gradient(90deg, #667eea, #764ba2);
#         color: white;
#         text-decoration: none;
#         border-radius: 12px;
#         font-weight: bold;
#         font-size: 16px;
#         box-shadow: 0 4px 14px rgba(0,0,0,0.2);
#     ">
#         🚀 Open Website
#     </a>
#     """, unsafe_allow_html=True)

# with b1:
#     url = "https://www.google.com"

#     st.markdown(f"""
#     <a href="{url}" target="_blank" style="
#         display: inline-block;
#         padding: 14px 24px;
#         background: linear-gradient(90deg, #667eea, #764ba2);
#         color: white;
#         text-decoration: none;
#         border-radius: 12px;
#         font-weight: bold;
#         font-size: 16px;
#         box-shadow: 0 4px 14px rgba(0,0,0,0.2);
#     ">
#         🚀 Open Website
#     </a>
#     """, unsafe_allow_html=True)


#     b1, b2 = st.columns(2)

# with b1:
#     url1 = "https://www.google.com"
#     st.markdown(f"""
#     <a href="{url1}" target="_blank" style="
#         display: inline-block;
#         width: 100%;
#         text-align: center;
#         padding: 14px 24px;
#         background: linear-gradient(90deg, #667eea, #764ba2);
#         color: white;
#         text-decoration: none;
#         border-radius: 12px;
#         font-weight: bold;
#         font-size: 16px;
#         box-shadow: 0 4px 14px rgba(0,0,0,0.2);
#     ">
#         🚀 Open Website 1
#     </a>
#     """, unsafe_allow_html=True)

# with b2:
#     url2 = "https://www.google.com"
#     st.markdown(f"""
#     <a href="{url2}" target="_blank" style="
#         display: inline-block;
#         width: 100%;
#         text-align: center;
#         padding: 14px 24px;
#         background: linear-gradient(90deg, #667eea, #764ba2);
#         color: white;
#         text-decoration: none;
#         border-radius: 12px;
#         font-weight: bold;
#         font-size: 16px;
#         box-shadow: 0 4px 14px rgba(0,0,0,0.2);
#     ">
#         🚀 Open Website 2
#     </a>
#     """, unsafe_allow_html=True)



# b1, b2 = st.columns(2)

# with b1:
#     st.link_button("🚀 Open Website 1", "https://www.google.com", use_container_width=True)

# with b2:
#     st.link_button("🚀 Open Website 2", "https://www.google.com", use_container_width=True)