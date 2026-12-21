"""Shared look-and-feel helpers so every page feels the same."""
import html

import streamlit as st

from auth import require_login
from database import init_db, set_status
from models import DONE_STATUSES, STATUSES, STATUS_COLORS
from utils import days_until_deadline, parse_deadline

from urllib.parse import urlencode

GOOGLE_EMAIL = "amalmp.research@gmail.com"

_CSS = """
<style>
.block-container {padding-top: 2.2rem; max-width: 1050px;}
h1 {font-weight: 700; letter-spacing: -0.01em;}
[data-testid="stMetric"] {
    background: rgba(100, 120, 160, 0.09);
    border-radius: 14px;
    padding: 14px 18px;
}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius: 14px;}
.pill {
    display: inline-block; padding: 2px 11px; border-radius: 999px;
    font-size: 0.8rem; font-weight: 600; margin-right: 6px; white-space: nowrap;
}
.muted {color: #6B7280; font-size: 0.88rem;}
.card-title {font-weight: 650; font-size: 1.05rem; line-height: 1.3;}
</style>
"""


def page(title: str, icon: str = "🎓", layout: str = "wide"):
    """Call first on every page: sets up the page, styling, login and DB."""
    st.set_page_config(page_title=f"{title} · Application Manager", page_icon=icon, layout=layout)
    st.markdown(_CSS, unsafe_allow_html=True)
    user = require_login()
    with st.sidebar:
        st.caption(f"Signed in as **{user['name']}**")
        if not user.get("dev"):
            st.button("Sign out", on_click=st.logout, width="stretch")
    init_db()
    return user


def header(icon: str, title: str, subtitle: str = ""):
    st.title(f"{icon} {title}")
    if subtitle:
        st.markdown(f'<p class="muted">{html.escape(subtitle)}</p>', unsafe_allow_html=True)


def pill(text: str, bg: str, fg: str) -> str:
    return f'<span class="pill" style="background:{bg};color:{fg}">{html.escape(text)}</span>'


def status_pill(status: str) -> str:
    bg, fg = STATUS_COLORS.get(status, ("#ECEEF1", "#565D69"))
    return pill(status or "—", bg, fg)


def due_pill(days) -> str:
    """Friendly 'how long left' pill."""
    if days is None or days != days:  # None or NaN
        return pill("No deadline", "#ECEEF1", "#565D69")
    days = int(days)
    if days < 0:
        n = abs(days)
        return pill(f"Overdue by {n} day{'s' if n != 1 else ''}", "#F6D5D2", "#8C1D12")
    if days == 0:
        return pill("Due today", "#FBE3E1", "#A5281B")
    text = f"{days} day{'s' if days != 1 else ''} left"
    if days <= 7:
        return pill(text, "#FBE3E1", "#A5281B")
    if days <= 15:
        return pill(text, "#FFF1D0", "#8A5A00")
    return pill(text, "#DDF3E4", "#17693A")


def pretty_deadline(deadline_str) -> str:
    dt = parse_deadline(deadline_str)
    if not dt:
        return "No deadline set"
    return dt.strftime("%a %d %b %Y, %I:%M %p") + " IST"


def _on_status_change(app_id: int, key: str):
    set_status(app_id, st.session_state[key])


def application_card(row, prefix: str = "card"):
    """One application as a compact card with a quick status switcher."""
    app_id = int(row["id"])
    days = days_until_deadline(row.get("deadline"))
    with st.container(border=True):
        left, right = st.columns([3, 2])
        with left:
            st.markdown(f'<div class="card-title">{html.escape(str(row["university"]))}</div>', unsafe_allow_html=True)
            st.markdown(f'<span class="muted">{html.escape(str(row["program"]))}</span>', unsafe_allow_html=True)
            st.markdown(
                f'{due_pill(days)}{status_pill(row["status"])}', unsafe_allow_html=True
            )
            st.caption(pretty_deadline(row.get("deadline")))
        with right:
            key = f"{prefix}_status_{app_id}"
            current = row["status"] if row["status"] in STATUSES else STATUSES[0]
            st.selectbox(
                "Status", STATUSES, index=STATUSES.index(current), key=key,
                on_change=_on_status_change, args=(app_id, key),
            )
            link = row.get("portal_link")
            if link and str(link).startswith("http"):
                #st.link_button("Open portal", link, width="stretch")
                c1, c2 = st.columns(2)
                with c1:
                    st.link_button("Open portal", row["portal_link"])  # your existing code
                with c2:
                    create_documents_button(row)

def is_active(status: str) -> bool:
    return status not in DONE_STATUSES
    
    
    


def create_documents_button(row):
    with st.popover("📄 Create documents"):
        for doc in ["SOP", "CV", "Research Proposal", "Cover Letter"]:
            title = f"{row['university']} - {row['program']} - {doc}"
            url = "https://docs.google.com/document/create?" + urlencode(
                {"title": title, "authuser": GOOGLE_EMAIL}
            )
            st.link_button(f"New {doc}", url, width="stretch")
