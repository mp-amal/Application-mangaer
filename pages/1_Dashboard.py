import pandas as pd
import streamlit as st

from database import get_all_applications
from models import DONE_STATUSES, PRIORITIES, STATUSES
from ui import application_card, header, page
from utils import days_until_deadline, rows_to_dataframe

page("Dashboard", "📊")
header("📊", "Dashboard", "Everything you're working on, closest deadline first.")

df = rows_to_dataframe(get_all_applications())
if df.empty:
    st.info("No applications yet.")
    st.page_link("pages/2_Add_Application.py", label="Add your first application", icon="➕")
    st.stop()

df["days_left"] = df["deadline"].apply(days_until_deadline)
active = df[~df["status"].isin(DONE_STATUSES)]

m1, m2, m3, m4 = st.columns(4)
m1.metric("In progress", len(active))
m2.metric("Due in 7 days", int(active["days_left"].between(0, 7).sum()))
m3.metric("Due in 15 days", int(active["days_left"].between(0, 15).sum()))
m4.metric("Submitted", int((df["status"] == "Submitted").sum()))

f1, f2 = st.columns([3, 1])
query = f1.text_input("Search", placeholder="🔎  University, program or country", label_visibility="collapsed")
priority = f2.selectbox("Priority", ["Any priority"] + PRIORITIES, label_visibility="collapsed")

view = df
if query.strip():
    q = query.strip()
    view = view[
        view["university"].str.contains(q, case=False, na=False)
        | view["program"].str.contains(q, case=False, na=False)
        | view["country"].str.contains(q, case=False, na=False)
    ]
if priority != "Any priority":
    view = view[view["priority"] == priority]

tab_open, tab_sub, tab_closed, tab_table = st.tabs(["⏰ In progress", "✅ Submitted", "📁 Rejected / skipped", "📋 Table"])

with tab_open:
    rows = view[~view["status"].isin(DONE_STATUSES)].sort_values("days_left", na_position="last")
    if rows.empty:
        st.info("Nothing in progress here.")
    for _, row in rows.iterrows():
        application_card(row, prefix="dash_open")

with tab_sub:
    rows = view[view["status"] == "Submitted"].sort_values("deadline")
    if rows.empty:
        st.info("No submitted applications yet. You'll get there!")
    for _, row in rows.iterrows():
        application_card(row, prefix="dash_sub")

with tab_closed:
    rows = view[view["status"].isin(["Rejected", "Skipped"])].sort_values("deadline")
    if rows.empty:
        st.info("Nothing here.")
    for _, row in rows.iterrows():
        application_card(row, prefix="dash_closed")

with tab_table:
    table = view.sort_values("days_left", na_position="last").copy()
    parsed = pd.to_datetime(table["deadline"], errors="coerce", utc=True).dt.tz_convert("Asia/Kolkata")
    table["deadline"] = parsed.dt.strftime("%d %b %Y, %I:%M %p").fillna("")
    cols = ["university", "program", "country", "deadline", "status", "priority", "portal_link"]
    st.dataframe(
        table[cols],
        hide_index=True,
        width="stretch",
        column_config={"portal_link": st.column_config.LinkColumn("Portal")},
    )
