import streamlit as st

from database import get_all_applications, init_db
from utils import rows_to_dataframe, classify_deadline

init_db()
st.title("📊 Dashboard")

rows = get_all_applications()
df = rows_to_dataframe(rows)

if df.empty:
    st.warning("No applications added yet.")
    st.stop()

df["deadline_status"] = df["deadline"].apply(classify_deadline)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total", len(df))
c2.metric("Submitted", int((df["status"] == "Submitted").sum()))
c3.metric("Offers", int((df["status"] == "Offer Received").sum()))
c4.metric("Urgent", int(df["deadline_status"].isin(["Overdue", "Within 7 days"]).sum()))

st.subheader("Upcoming / urgent")
urgent = df[df["deadline_status"].isin(["Overdue", "Within 7 days", "Within 30 days"])].copy()
urgent = urgent.sort_values(["deadline", "university"], na_position="last")
st.dataframe(
    urgent[["university", "program", "country", "deadline", "deadline_status", "status", "priority"]],
    use_container_width=True,
)

st.subheader("All applications summary")
st.dataframe(
    df[["id", "university", "program", "country", "deadline", "deadline_status", "status", "priority"]],
    use_container_width=True,
)
