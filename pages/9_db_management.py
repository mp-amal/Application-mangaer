# import streamlit as st
# import pandas as pd
# import altair as alt

# from database import get_all_applications, init_db, delete_application, delete_all_applications
# from utils import rows_to_dataframe, classify_deadline


# init_db()
# st.title("🛠️ Database Management")

# rows = get_all_applications()
# df = rows_to_dataframe(rows)

# if df.empty:
#     st.warning("No applications in the database yet. Add one from the main page first.")
#     st.stop()

# df["deadline_status"] = df["deadline"].apply(classify_deadline)

# # Normalized columns for metrics — tolerant of fee/fee_paid/contacted_supervisor
# # being stored as strings, ints, or booleans depending on how sqlite returned them.
# df["fee_numeric"] = pd.to_numeric(df["fee"], errors="coerce").fillna(0)
# df["fee_paid_bool"] = df["fee_paid"].astype(bool)
# df["contacted_bool"] = df["contacted_supervisor"].astype(bool)

# # =====================================================================================
# # Overview
# # =====================================================================================
# st.subheader("Database Overview")
# o1, o2, o3, o4 = st.columns(4)
# o1.metric("Total Records", len(df))
# o2.metric("Fee Paid", int(df["fee_paid_bool"].sum()))
# o3.metric("Supervisor Contacted", int(df["contacted_bool"].sum()))
# o4.metric("Total Fees Recorded", f"{df['fee_numeric'].sum():,.0f}")

# st.divider()

# # =====================================================================================
# # Raw data viewer
# # =====================================================================================
# st.subheader("Raw Records")
# search = st.text_input("Filter by university, program, or country", "")

# view_df = df.copy()
# if search.strip():
#     mask = (
#         view_df["university"].str.contains(search, case=False, na=False)
#         | view_df["program"].str.contains(search, case=False, na=False)
#         | view_df["country"].str.contains(search, case=False, na=False)
#     )
#     view_df = view_df[mask]

# st.dataframe(view_df.drop(columns=["fee_numeric", "fee_paid_bool", "contacted_bool"]), width="content", hide_index=True)
# st.caption(f"Showing {len(view_df)} of {len(df)} records.")

# st.divider()

# # =====================================================================================
# # Delete a single record
# # =====================================================================================
# st.subheader("Delete a Record")

# options = {f"#{row.id} — {row.university} / {row.program}": row.id for row in df.itertuples()}
# selected_label = st.selectbox("Select a record to delete", options=list(options.keys()))
# selected_id = options[selected_label]
# record = df[df["id"] == selected_id].iloc[0]

# with st.expander("Record details"):
#     st.json(
#         {
#             "university": record["university"],
#             "program": record["program"],
#             "country": record["country"],
#             "status": record["status"],
#             "priority": record["priority"],
#             "deadline": record["deadline"],
#         }
#     )

# confirm_delete = st.checkbox(
#     f"I understand this will permanently delete record #{selected_id} and its document checklist."
# )
# if st.button("Delete Record", disabled=not confirm_delete, type="primary"):
#     delete_application(int(selected_id))
#     st.success(f"Deleted record #{selected_id}.")
#     st.rerun()

# st.divider()

# # =====================================================================================
# # Danger zone — full reset
# # =====================================================================================
# st.subheader("⚠️ Danger Zone")
# st.write("This permanently deletes **all** applications and their document checklists. This cannot be undone.")

# type_confirm = st.text_input('Type "DELETE" to enable the reset button', "")
# if st.button("Reset Entire Database", disabled=(type_confirm.strip() != "DELETE"), type="primary"):
#     delete_all_applications()
#     st.success("Database has been reset.")
#     st.rerun()

# st.divider()

# # =====================================================================================
# # Visualizations
# # =====================================================================================
# st.subheader("📈 Data Visualizations")

# v1, v2 = st.columns(2)

# with v1:
#     st.markdown("**Applications by Status**")
#     status_counts = df["status"].value_counts().reset_index()
#     status_counts.columns = ["status", "count"]
#     status_chart = alt.Chart(status_counts).mark_bar().encode(
#         x=alt.X("status", sort="-y"),
#         y="count",
#         tooltip=["status", "count"],
#     )
#     st.altair_chart(status_chart, use_container_width=True)

# with v2:
#     st.markdown("**Applications by Priority**")
#     priority_counts = df["priority"].value_counts().reset_index()
#     priority_counts.columns = ["priority", "count"]
#     priority_chart = alt.Chart(priority_counts).mark_arc().encode(
#         theta="count",
#         color="priority",
#         tooltip=["priority", "count"],
#     )
#     st.altair_chart(priority_chart, use_container_width=True)

# v3, v4 = st.columns(2)

# with v3:
#     st.markdown("**Applications by Country**")
#     country_counts = df["country"].replace("", "Unspecified").fillna("Unspecified").value_counts().reset_index()
#     country_counts.columns = ["country", "count"]
#     country_chart = alt.Chart(country_counts).mark_bar().encode(
#         x="count",
#         y=alt.Y("country", sort="-x"),
#         tooltip=["country", "count"],
#     )
#     st.altair_chart(country_chart, use_container_width=True)

# with v4:
#     st.markdown("**Deadline Urgency Breakdown**")
#     urgency_counts = df["deadline_status"].value_counts().reset_index()
#     urgency_counts.columns = ["deadline_status", "count"]
#     urgency_chart = alt.Chart(urgency_counts).mark_bar().encode(
#         x=alt.X("deadline_status", sort="-y"),
#         y="count",
#         tooltip=["deadline_status", "count"],
#     )
#     st.altair_chart(urgency_chart, use_container_width=True)

# st.markdown("**Deadlines Timeline**")
# timeline_df = df.copy()
# timeline_df["deadline_dt"] = pd.to_datetime(timeline_df["deadline"], errors="coerce")
# timeline_df = timeline_df.dropna(subset=["deadline_dt"])

# if not timeline_df.empty:
#     timeline_chart = alt.Chart(timeline_df).mark_circle(size=90).encode(
#         x=alt.X("deadline_dt:T", title="Deadline"),
#         y=alt.Y("university:N", title="University"),
#         color=alt.Color("status:N"),
#         tooltip=["university", "program", "deadline_dt", "status"],
#     )
#     st.altair_chart(timeline_chart, use_container_width=True)
# else:
#     st.info("No valid deadlines to plot yet.")


import re

import streamlit as st
import pandas as pd
import altair as alt

from models import PRIORITIES, STATUSES
from database import (
    get_all_applications,
    init_db,
    delete_application,
    delete_all_applications,
    update_application,
    get_table_columns_with_types,
    add_column,
    drop_column,
    PROTECTED_COLUMNS,
)
from utils import rows_to_dataframe, classify_deadline


init_db()
st.title("🛠️ Database Management")

rows = get_all_applications()
df = rows_to_dataframe(rows)

if df.empty:
    st.warning("No applications in the database yet. Add one from the main page first.")
    st.stop()

df["deadline_status"] = df["deadline"].apply(classify_deadline)

# Normalized columns for metrics — tolerant of fee/fee_paid/contacted_supervisor
# being stored as strings, ints, or booleans depending on how sqlite returned them.
df["fee_numeric"] = pd.to_numeric(df["fee"], errors="coerce").fillna(0)
df["fee_paid_bool"] = df["fee_paid"].astype(bool)
df["contacted_bool"] = df["contacted_supervisor"].astype(bool)

# =====================================================================================
# Overview
# =====================================================================================
st.subheader("Database Overview")
o1, o2, o3, o4 = st.columns(4)
o1.metric("Total Records", len(df))
o2.metric("Fee Paid", int(df["fee_paid_bool"].sum()))
o3.metric("Supervisor Contacted", int(df["contacted_bool"].sum()))
o4.metric("Total Fees Recorded", f"{df['fee_numeric'].sum():,.0f}")

st.divider()

# =====================================================================================
# Raw data viewer
# =====================================================================================
st.subheader("Raw Records")
search = st.text_input("Filter by university, program, or country", "")

view_df = df.copy()
if search.strip():
    mask = (
        view_df["university"].str.contains(search, case=False, na=False)
        | view_df["program"].str.contains(search, case=False, na=False)
        | view_df["country"].str.contains(search, case=False, na=False)
    )
    view_df = view_df[mask]

st.dataframe(view_df.drop(columns=["fee_numeric", "fee_paid_bool", "contacted_bool"]), width="content", hide_index=True)
st.caption(f"Showing {len(view_df)} of {len(df)} records.")

st.divider()

# =====================================================================================
# Schema management — add / remove columns
# =====================================================================================
st.subheader("🧬 Manage Table Columns")

columns_info = get_table_columns_with_types()
schema_df = pd.DataFrame(columns_info, columns=["column", "type"])
schema_df["core (protected)"] = schema_df["column"].isin(PROTECTED_COLUMNS)
st.dataframe(schema_df, width="content", hide_index=True)

sc1, sc2 = st.columns(2)

with sc1:
    st.markdown("**Add a column**")
    new_col_name = st.text_input("Column name", key="new_col_name")
    new_col_type = st.selectbox("Type", ["TEXT", "INTEGER", "REAL", "NUMERIC"], key="new_col_type")

    existing_names = {c for c, _ in columns_info}
    valid_identifier = bool(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", new_col_name.strip()))
    name_taken = new_col_name.strip() in existing_names

    if new_col_name and not valid_identifier:
        st.caption("⚠️ Use letters, numbers, and underscores only, starting with a letter.")
    elif name_taken:
        st.caption("⚠️ A column with that name already exists.")

    if st.button("Add Column", disabled=not (valid_identifier and not name_taken)):
        add_column(new_col_name.strip(), new_col_type)
        st.success(f"Added column '{new_col_name.strip()}' ({new_col_type}).")
        st.rerun()

with sc2:
    st.markdown("**Remove a column**")
    droppable = [c for c, _ in columns_info if c not in PROTECTED_COLUMNS]

    if not droppable:
        st.caption("No custom columns to remove — only core app columns exist.")
    else:
        col_to_drop = st.selectbox("Column to remove", droppable, key="col_to_drop")
        confirm_drop = st.checkbox(
            f"I understand this permanently deletes the '{col_to_drop}' column and all its data.",
            key="confirm_drop_col",
        )
        if st.button("Remove Column", disabled=not confirm_drop, type="primary"):
            drop_column(col_to_drop)
            st.success(f"Removed column '{col_to_drop}'.")
            st.rerun()

st.caption(
    "Core columns used by the rest of the app (university, program, deadline, status, priority, etc.) "
    "are protected from removal here to avoid breaking the add/edit forms."
)

st.divider()

# =====================================================================================
# Manage a single record — Edit / Delete
# =====================================================================================
st.subheader("Manage a Record")

options = {f"#{row.id} — {row.university} / {row.program}": row.id for row in df.itertuples()}
selected_label = st.selectbox("Select a record", options=list(options.keys()), key="manage_record_select")
selected_id = options[selected_label]
record = df[df["id"] == selected_id].iloc[0]

edit_tab, delete_tab = st.tabs(["✏️ Edit", "🗑️ Delete"])

with edit_tab:
    with st.form("edit_record_form"):
        col1, col2 = st.columns(2)

        with col1:
            e_univ = st.text_input("University *", value=record["university"] or "")
            e_prog = st.text_input("Program *", value=record["program"] or "")
            e_dept = st.text_input("Department", value=record["department"] or "")
            e_country = st.text_input("Country", value=record["country"] or "")
            e_status = st.selectbox(
                "Status", STATUSES,
                index=STATUSES.index(record["status"]) if record["status"] in STATUSES else 0,
            )
            e_priority = st.selectbox(
                "Priority", PRIORITIES,
                index=PRIORITIES.index(record["priority"]) if record["priority"] in PRIORITIES else 1,
            )

        with col2:
            e_s_name = st.text_input("Supervisor Name", value=record["supervisor_name"] or "")
            e_s_email = st.text_input("Supervisor Email", value=record["supervisor_email"] or "")
            e_portal = st.text_input("Portal Link", value=record["portal_link"] or "")
            e_deadline = st.text_input(
                "Deadline (ISO format)", value=str(record["deadline"]) if record["deadline"] else ""
            )
            e_fee = st.number_input(
                "Application Fee", min_value=0.0, step=1.0, value=float(record["fee"] or 0)
            )

        st.divider()
        ec1, ec2 = st.columns(2)
        e_fee_paid = ec1.checkbox("Fee Paid", value=bool(record["fee_paid"]))
        e_contacted = ec2.checkbox("Supervisor Contacted", value=bool(record["contacted_supervisor"]))

        e_notes = st.text_area("Notes", value=record["notes"] or "")

        # Custom fields added via the schema manager above, pre-filled from this record.
        custom_columns = [c for c, _ in get_table_columns_with_types() if c not in PROTECTED_COLUMNS]
        edit_custom_values = {}
        if custom_columns:
            st.divider()
            st.markdown("### Custom fields")
            for col_name in custom_columns:
                existing_value = record[col_name] if col_name in record.index else ""
                edit_custom_values[col_name] = st.text_input(
                    col_name.replace("_", " ").title(),
                    value="" if pd.isna(existing_value) else str(existing_value),
                    key=f"dbmgmt_edit_custom_{col_name}",
                )

        save_edit = st.form_submit_button("Save Changes", type="primary")

    if save_edit:
        if not e_univ.strip() or not e_prog.strip():
            st.error("University and Program are required fields.")
        else:
            update_application(
                int(selected_id),
                {
                    "university": e_univ.strip(),
                    "department": e_dept.strip(),
                    "program": e_prog.strip(),
                    "country": e_country.strip(),
                    "supervisor_name": e_s_name.strip(),
                    "supervisor_email": e_s_email.strip(),
                    "portal_link": e_portal.strip(),
                    "deadline": e_deadline.strip() if e_deadline else None,
                    "fee": e_fee,
                    "fee_paid": e_fee_paid,
                    "status": e_status,
                    "priority": e_priority,
                    "contacted_supervisor": e_contacted,
                    "notes": e_notes.strip(),
                    **{k: (v.strip() if isinstance(v, str) else v) for k, v in edit_custom_values.items()},
                },
            )
            st.success(f"Updated record #{selected_id}.")
            st.rerun()

with delete_tab:
    st.json(
        {
            "university": record["university"],
            "program": record["program"],
            "country": record["country"],
            "status": record["status"],
            "priority": record["priority"],
            "deadline": record["deadline"],
        }
    )

    confirm_delete = st.checkbox(
        f"I understand this will permanently delete record #{selected_id} and its document checklist.",
        key="dbmgmt_confirm_delete",
    )
    if st.button("Delete Record", disabled=not confirm_delete, type="primary"):
        delete_application(int(selected_id))
        st.success(f"Deleted record #{selected_id}.")
        st.rerun()

st.divider()

# =====================================================================================
# Danger zone — full reset
# =====================================================================================
st.subheader("⚠️ Danger Zone")
st.write("This permanently deletes **all** applications and their document checklists. This cannot be undone.")

type_confirm = st.text_input('Type "DELETE" to enable the reset button', "")
if st.button("Reset Entire Database", disabled=(type_confirm.strip() != "DELETE"), type="primary"):
    delete_all_applications()
    st.success("Database has been reset.")
    st.rerun()

st.divider()

# =====================================================================================
# Visualizations
# =====================================================================================
st.subheader("📈 Data Visualizations")

v1, v2 = st.columns(2)

with v1:
    st.markdown("**Applications by Status**")
    status_counts = df["status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]
    status_chart = alt.Chart(status_counts).mark_bar().encode(
        x=alt.X("status", sort="-y"),
        y="count",
        tooltip=["status", "count"],
    )
    st.altair_chart(status_chart, use_container_width=True)

with v2:
    st.markdown("**Applications by Priority**")
    priority_counts = df["priority"].value_counts().reset_index()
    priority_counts.columns = ["priority", "count"]
    priority_chart = alt.Chart(priority_counts).mark_arc().encode(
        theta="count",
        color="priority",
        tooltip=["priority", "count"],
    )
    st.altair_chart(priority_chart, use_container_width=True)

v3, v4 = st.columns(2)

with v3:
    st.markdown("**Applications by Country**")
    country_counts = df["country"].replace("", "Unspecified").fillna("Unspecified").value_counts().reset_index()
    country_counts.columns = ["country", "count"]
    country_chart = alt.Chart(country_counts).mark_bar().encode(
        x="count",
        y=alt.Y("country", sort="-x"),
        tooltip=["country", "count"],
    )
    st.altair_chart(country_chart, use_container_width=True)

with v4:
    st.markdown("**Deadline Urgency Breakdown**")
    urgency_counts = df["deadline_status"].value_counts().reset_index()
    urgency_counts.columns = ["deadline_status", "count"]
    urgency_chart = alt.Chart(urgency_counts).mark_bar().encode(
        x=alt.X("deadline_status", sort="-y"),
        y="count",
        tooltip=["deadline_status", "count"],
    )
    st.altair_chart(urgency_chart, use_container_width=True)

st.markdown("**Deadlines Timeline**")
timeline_df = df.copy()
timeline_df["deadline_dt"] = pd.to_datetime(timeline_df["deadline"], errors="coerce")
timeline_df = timeline_df.dropna(subset=["deadline_dt"])

if not timeline_df.empty:
    timeline_chart = alt.Chart(timeline_df).mark_circle(size=90).encode(
        x=alt.X("deadline_dt:T", title="Deadline"),
        y=alt.Y("university:N", title="University"),
        color=alt.Color("status:N"),
        tooltip=["university", "program", "deadline_dt", "status"],
    )
    st.altair_chart(timeline_chart, use_container_width=True)
else:
    st.info("No valid deadlines to plot yet.")