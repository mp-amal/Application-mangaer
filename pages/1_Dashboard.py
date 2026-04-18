import streamlit as st
import pandas as pd

from database import get_all_applications, init_db
from utils import rows_to_dataframe, classify_deadline,color_priority,color_deadline_status

init_db()
st.title("📊 Applications")

rows = get_all_applications()
df = rows_to_dataframe(rows)


if df.empty:
    st.warning("No applications added yet.")
    st.stop()


# st.dataframe(
#     df,
#     column_config={
#         "portal_link": st.column_config.LinkColumn("Official Link")
#     },
#     use_container_width=True
# )


# st.dataframe(df, use_container_width=True)
df["deadline_status"] = df["deadline"].apply(classify_deadline)


c1, c2, c3, c4 = st.columns(4)
c1.metric("Total", len(df))
c2.metric("Submited", int((df["status"] == "Submited").sum()))
c3.metric("Rejected", int((df["status"] == "Rejected").sum()))
c4.metric("Urgent", int(df["deadline_status"].isin([ "Within 15 days"]).sum()))


st.subheader("Upcoming / urgent")
# urgent = df[df["deadline_status"].isin([ "Within 7 days","Within 15 days", "Within 30 days"])].copy()
# urgent = urgent.sort_values(["deadline", "university"], na_position="last")

urgent = df[
    df['status'] == "Preparing"
    # df["deadline_status"].isin(["Within 7 days", "Within 15 days", "Within 30 days"])
    # & (df["deadline_status"] != "Submited")

].copy()

# urgent = urgent.sort_values(["deadline", "university"], na_position="last")




styled_urgent = urgent[
    # ["university", "program", "country", "portal_link","deadline", "deadline_status", "status", "priority"]
    ["university","program", "portal_link","deadline", "deadline_status", "status", "priority"]
].style.map(color_priority, subset=["priority"]).map(color_deadline_status,subset=['deadline_status'])

# styled_urgent = (
#     urgent[
#         ["program", "portal_link", "deadline", "deadline_status", "status", "priority"]
#     ]
#     .style
#     .map(color_priority, subset=["priority"])
#     .map(color_deadline_status, subset=["deadline_status"])
#     .format({
#         "portal_link": lambda x: f'<a href="{x}" target="_blank">{x}</a>' if pd.notna(x) else ""
#     }, escape=False)
# )



st.dataframe(
    styled_urgent,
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
