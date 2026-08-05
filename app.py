
import streamlit as st

st.set_page_config(
    page_title="Application Manager",
    page_icon="🔐",
    layout="wide"
)


def require_login():
    """Require Google login before displaying the application."""

    # Show the login page when the user is not authenticated
    if not st.user.is_logged_in:
        st.title("Welcome")
        st.info("Please log in with your Google account to access this app.")

        st.button(
            "Log in with Google",
            on_click=st.login,
            type="primary",
            use_container_width=True
        )

        st.stop()

    # Read the authenticated user's information
    user_email = st.user.get("email", "").strip().lower()
    user_name = st.user.get("name", "User")

    # Read the allowed email addresses from Streamlit Secrets
    allowed_emails = {
        email.strip().lower()
        for email in st.secrets["app"]["allowed_emails"]
    }

    # Reject authenticated Google users who are not authorized
    if user_email not in allowed_emails:
        st.error(
            f"The Google account `{user_email}` is not authorized "
            "to use this application."
        )

        st.button(
            "Log out",
            on_click=st.logout,
            use_container_width=True
        )

        st.stop()

    # Display login information in the sidebar
    with st.sidebar:
        st.success(f"Logged in as {user_name}")
        st.caption(user_email)

        st.button(
            "Log out",
            on_click=st.logout,
            use_container_width=True
        )

    return {
        "name": user_name,
        "email": user_email
    }


current_user = require_login()

# ---------------------------------------------------
# Your existing application starts below this line
# ---------------------------------------------------

# st.title("My Streamlit Application")
st.write(f"Welcome, {current_user['name']}!")

# Continue with your existing code here
# ========================================== Log in setup ====================================================================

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

# st.markdown(
#     '<a href="https://aas.org/jobregister" target="_blank"></a>',
#     unsafe_allow_html=True
# )
# st.markdown("[aas job register](https://aas.org/jobregister)")
# st.markdown("[EAS Job Directory](https://eas.unige.ch/jobs.jsp)")
# st.markdown("[INSPIRE](https://inspirehep.net/jobs?sort=mostrecent&size=25&page=1&status=open&field_of_interest=astro-ph&rank=PHD)")
# st.markdown("[Hyperspace](https://hyperspace.uni-frankfurt.de/category/jobs/)")
# st.markdown("[EURAXESS](https://euraxess.ec.europa.eu/jobs/search?f%5B0%5D=job_research_field%3A34&f%5B1%5D=job_research_field%3A35&f%5B2%5D=job_research_field%3A37&f%5B3%5D=job_research_field%3A351&page=0)")

col1, col2 = st.columns(2)

with col1:
    st.markdown("[AAS Job Register](https://aas.org/jobregister?f%5B0%5D=category%3A512)")
    st.markdown("[EAS Job Directory](https://eas.unige.ch/jobs.jsp)")
    st.markdown("[NRF South Africa Recruitment](https://ess.nrf.ac.za/Account/Recruitment)")
    st.markdown("[IAC Employment](https://www.iac.es/en/about-us/employment)")
    st.markdown("[NAOJ Careers](https://www.nao.ac.jp/en/careers/jobs.html)")
    st.markdown("[ANU Scholarships](https://study.anu.edu.au/scholarships)")
    st.markdown("[INAF Arcetri Jobs](https://www.arcetri.inaf.it/lavora-con-noi)")
    st.markdown("[AURA Job Board](https://recruiting2.ultipro.com/SPA1004AURA/JobBoard/57b96f30-6a4b-42cc-8f73-d417a17b54e9/?q=&o=postedDateDesc)")

with col2:
    st.markdown("[SEA Jobs and Fellowships](https://www.sea-astronomia.es/empleos-becas)")
    st.markdown("[ESO Recruitment](https://recruitment.eso.org/)")
    st.markdown("[Las Campanas Observatory Jobs](https://www.lco.cl/category/jobs/)")
    st.markdown("[Rubin Observatory Jobs](https://rubinobservatory.org/about/work-with-us/jobs)")
    st.markdown("[RASJOBS Mailing List](https://www.jiscmail.ac.uk/cgi-bin/webadmin?A0=RASJOBS)")
    st.markdown("[INSPIRE Astro Jobs](https://inspirehep.net/jobs?sort=mostrecent&size=25&page=1&status=open&field_of_interest=astro-ph&rank=PHD)")
    st.markdown("[Hyperspace Jobs](https://hyperspace.uni-frankfurt.de/category/jobs/)")
    st.markdown("[EURAXESS Research Jobs](https://euraxess.ec.europa.eu/jobs/search?f%5B0%5D=job_research_field%3A34&f%5B1%5D=job_research_field%3A35&f%5B2%5D=job_research_field%3A37&f%5B3%5D=job_research_field%3A351&page=0)")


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