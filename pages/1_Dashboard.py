import streamlit as st
import pandas as pd

from database import get_all_applications, init_db
from utils import rows_to_dataframe, classify_deadline,color_priority,color_deadline_status





init_db()
st.title("📊 Applications")

rows = get_all_applications()
df = rows_to_dataframe(rows)


# If not applicatios it will show no application
if df.empty:
    st.warning("No applications added yet.")
    st.stop()

df["deadline_status"] = df["deadline"].apply(classify_deadline)
# df["deadline_status"]
# len(df)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total", len(df))
c2.metric("Submited", int((df["status"] == "Submited").sum()))
c3.metric("Rejected", int((df["status"] == "Rejected").sum()))
c4.metric("Urgent", int(df["deadline_status"].isin([ "Within 7 days"]).sum()))

# Urgent tab
st.subheader("Upcoming / urgent")
urgent = df[
    df['deadline_status'] == "Within 7 days"
].copy()
styled_urgent = urgent[
    # ["university", "program", "country", "portal_link","deadline", "deadline_status", "status", "priority"]
    ["university","program", "portal_link","deadline", "deadline_status", "status", "priority"]
].style.map(color_priority, subset=["priority"]).map(color_deadline_status,subset=['deadline_status'])
st.dataframe(
    styled_urgent,
    column_config={
        "portal_link": st.column_config.LinkColumn("Official Link")
    },
    # use_container_width=True
    width='content'
)


# Applying tab
st.subheader("Apply")
# urgent = df[
#     df['deadline_status'] != "Within 7 days" and df['status'] != "submited"
# ].copy()

apply = df[
    (df['deadline_status'] != "Within 7 days") & (df['status'] != "Submited") & (df['status'] != 'Rejected')
].copy()

styled_apply = apply[
    # ["university", "program", "country", "portal_link","deadline", "deadline_status", "status", "priority"]
    ["university","program", "portal_link","deadline", "deadline_status", "status", "priority"]
].style.map(color_priority, subset=["priority"]).map(color_deadline_status,subset=['deadline_status'])
st.dataframe(
    styled_apply,
    column_config={
        "portal_link": st.column_config.LinkColumn("Official Link")
    },
    # use_container_width=True
    width='content'
)

# Raejected tab
st.subheader("Rejected")
# urgent = df[
#     df['deadline_status'] != "Within 7 days" and df['status'] != "submited"
# ].copy()

reject = df[
    (df['status'] == "Rejected")
].copy()

styled_rejected = reject[
    # ["university", "program", "country", "portal_link","deadline", "deadline_status", "status", "priority"]
    ["university","program", "portal_link","deadline", "deadline_status", "status", "priority"]
].style.map(color_priority, subset=["priority"]).map(color_deadline_status,subset=['deadline_status'])
st.dataframe(
    styled_rejected,
    column_config={
        "portal_link": st.column_config.LinkColumn("Official Link")
    },
    # use_container_width=True
    width='content'
)


st.subheader("All applications summary")
st.dataframe(
    df[["id", "university", "program", "country", "deadline", "deadline_status", "status", "priority"]],
    # use_container_width=True,
    width='content'
)
