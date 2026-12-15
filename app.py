from pathlib import Path

import pandas as pd
import streamlit as st

from database import get_all_applications
from models import DONE_STATUSES
from ui import application_card, header, page
from utils import days_until_deadline, rows_to_dataframe



# copied from old app format
# ''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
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


# """"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""










user = page("Home", "🎓")

first_name = str(user["name"]).split()[0] if user.get("name") else "there"
header("🎓", f"Hi {first_name}, here's your week", "Your applications, deadlines and documents in one place.")

df = rows_to_dataframe(get_all_applications())

if df.empty:
    st.info("You haven't added any applications yet. Let's start with the first one.")
    st.page_link("pages/2_Add_Application.py", label="Add your first application", icon="➕")
else:
    df["days_left"] = df["deadline"].apply(days_until_deadline)
    active = df[~df["status"].isin(DONE_STATUSES)]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("In progress", len(active))
    c2.metric("Due in 7 days", int(active["days_left"].between(0, 7).sum()))
    c3.metric("Submitted", int((df["status"] == "Submitted").sum()))
    c4.metric("Total", len(df))

    st.subheader("Coming up next")
    upcoming = active[active["days_left"].notna() & (active["days_left"] >= 0)].sort_values("days_left").head(3)
    overdue = active[active["days_left"].notna() & (active["days_left"] < 0)]
    if len(overdue):
        st.warning(f"{len(overdue)} active application(s) are past their deadline. Open the Dashboard to update them.")
    if upcoming.empty:
        st.success("Nothing urgent. Enjoy the breathing room!")
    for _, row in upcoming.iterrows():
        application_card(row, prefix="home")

st.divider()
a, b, c = st.columns(3)
a.page_link("pages/1_Dashboard.py", label="Dashboard", icon="📊")
b.page_link("pages/2_Add_Application.py", label="Add application", icon="➕")
c.page_link("pages/4_Documents.py", label="Documents", icon="📄")

with st.expander("🔗 Where to find positions"):
    links = {
        "AAS Job Register": "https://aas.org/jobregister?f%5B0%5D=category%3A512",
        "EAS Job Directory": "https://eas.unige.ch/jobs.jsp",
        "INSPIRE Astro Jobs": "https://inspirehep.net/jobs?sort=mostrecent&size=25&page=1&status=open&field_of_interest=astro-ph&rank=PHD",
        "EURAXESS Research Jobs": "https://euraxess.ec.europa.eu/jobs/search?f%5B0%5D=job_research_field%3A34&f%5B1%5D=job_research_field%3A35&f%5B2%5D=job_research_field%3A37&f%5B3%5D=job_research_field%3A351&page=0",
        "ESO Recruitment": "https://recruitment.eso.org/",
        "Hyperspace Jobs": "https://hyperspace.uni-frankfurt.de/category/jobs/",
        "RASJOBS Mailing List": "https://www.jiscmail.ac.uk/cgi-bin/webadmin?A0=RASJOBS",
        "NRF South Africa": "https://ess.nrf.ac.za/Account/Recruitment",
        "IAC Employment": "https://www.iac.es/en/about-us/employment",
        "NAOJ Careers": "https://www.nao.ac.jp/en/careers/jobs.html",
        "ANU Scholarships": "https://study.anu.edu.au/scholarships",
        "INAF Arcetri Jobs": "https://www.arcetri.inaf.it/lavora-con-noi",
        "AURA Job Board": "https://recruiting2.ultipro.com/SPA1004AURA/JobBoard/57b96f30-6a4b-42cc-8f73-d417a17b54e9/?q=&o=postedDateDesc",
        "SEA Jobs and Fellowships": "https://www.sea-astronomia.es/empleos-becas",
        "Las Campanas Jobs": "https://www.lco.cl/category/jobs/",
        "Rubin Observatory Jobs": "https://rubinobservatory.org/about/work-with-us/jobs",
    }
    cols = st.columns(2)
    for i, (label, url) in enumerate(links.items()):
        cols[i % 2].markdown(f"[{label}]({url})")

db_path = Path(__file__).resolve().parent / "phd_applications.db"
if db_path.exists():
    with st.expander("💾 Backup"):
        st.caption("Download a copy of your data now and then, especially before big changes.")
        st.download_button("Download database backup", data=db_path.read_bytes(),
                           file_name="phd_applications_backup.db", mime="application/octet-stream")
