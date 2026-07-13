import streamlit as st


def require_login():
    if not st.user.is_logged_in:
        st.warning("Please log in to access this page.")

        st.button(
            "Log in with Google",
            on_click=st.login,
            type="primary"
        )

        st.stop()

    user_email = st.user.get("email", "").strip().lower()

    allowed_emails = {
        email.strip().lower()
        for email in st.secrets["app"]["allowed_emails"]
    }

    if user_email not in allowed_emails:
        st.error("You are not authorized to access this application.")
        st.button("Log out", on_click=st.logout)
        st.stop()

    return st.user