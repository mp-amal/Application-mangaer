# import os

# import streamlit as st

# _SETUP_HELP = """
# **Login isn't set up yet.** Pick one:

# **A. Just run it on your own computer (no login)**
# ```bash
# APP_DEV_MODE=1 streamlit run app.py
# ```

# **B. Use Google login** – copy your existing `.streamlit/secrets.toml` into this
# folder (it must contain an `[auth]` section and `[app] allowed_emails = [...]`).
# """


# def _secrets_ready() -> bool:
#     """True when the Google login settings and the allow-list are present."""
#     try:
#         return "auth" in st.secrets and "app" in st.secrets and "allowed_emails" in st.secrets["app"]
#     except Exception:  # no secrets file at all
#         return False


# def _is_logged_in() -> bool:
#     try:
#         return bool(st.user.get("is_logged_in", False))
#     except Exception:
#         return False


# def require_login():
#     """Google login + allow-list. Returns {"name", "email"}.

#     For local development only, set APP_DEV_MODE=1 to skip login.
#     """
#     if os.environ.get("APP_DEV_MODE") == "1":
#         return {"name": "Dev", "email": "dev@localhost", "dev": True}

#     if not _secrets_ready():
#         _, mid, _ = st.columns([1, 3, 1])
#         with mid:
#             st.title("🎓 Application Manager")
#             st.info(_SETUP_HELP)
#         st.stop()

#     if not _is_logged_in():
#         _, mid, _ = st.columns([1, 2, 1])
#         with mid:
#             st.title("🎓 Application Manager")
#             st.write("Sign in to see your applications and deadlines.")
#             st.button("Sign in with Google", on_click=st.login, type="primary", width="stretch")
#         st.stop()

#     email = st.user.get("email", "").strip().lower()
#     name = st.user.get("name", "there")
#     allowed = {e.strip().lower() for e in st.secrets["app"]["allowed_emails"]}

#     if email not in allowed:
#         _, mid, _ = st.columns([1, 2, 1])
#         with mid:
#             st.error(f"{email} doesn't have access to this app.")
#             st.button("Sign out", on_click=st.logout, width="stretch")
#         st.stop()

#     return {"name": name, "email": email, "dev": False}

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