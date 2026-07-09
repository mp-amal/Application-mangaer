# import streamlit as st
# import pandas as pd


# from models import PRIORITIES, STATUSES
# from database import get_all_applications, init_db, update_application
# from utils import rows_to_dataframe, classify_deadline,color_priority,color_deadline_status





# init_db()
# st.title("📊 Applications")

# rows = get_all_applications()
# df = rows_to_dataframe(rows)


# # If not applicatios it will show no application
# if df.empty:
#     st.warning("No applications added yet.")
#     st.stop()

# df["deadline_status"] = df["deadline"].apply(classify_deadline)
# # df["deadline_status"]
# # len(df)
# c1, c2, c3, c4 = st.columns(4)
# c1.metric("Total", len(df))
# c2.metric("Submited", int((df["status"] == "Submited").sum()))
# # c3.metric("Within 7 days", int((df["status"] == "Rejected").sum()))
# c3.metric("Within 7 days", int(df["deadline_status"].isin([ "Within 7 days"]).sum()))
# c4.metric("Within 15 days", int(df["deadline_status"].isin([ "Within 15 days"]).sum()))

# # Urgent tab
# urgent = df[ df['deadline_status'] == "Within 15 days"].copy()


# # urgent = df[df['deadline_status'].isin(["Within 15 days", "within 7 days"])].copy()
# if not urgent.empty:
#     styled_urgent = urgent[
#         # ["university", "program", "country", "portal_link","deadline", "deadline_status", "status", "priority"]
#         ["university","program", "portal_link","deadline", "deadline_status", "status", "priority"]
#     ].style.map(color_priority, subset=["priority"]).map(color_deadline_status,subset=['deadline_status'])
#     st.dataframe(
#         styled_urgent,
#         column_config={
#             "portal_link": st.column_config.LinkColumn("Official Link")
#         },
#         # use_container_width=True
#         width='content'
#     )

# #  =====================================================================================================================
# # Editing form started
# # ======================================================================================================================
# if urgent.empty:
#     st.info("No urgent applications at the moment.")
# else:

#     st.subheader("Upcoming / urgent")
#     # 1. Initialize the edit state 
#     if "editing_now" not in st.session_state:
#         st.session_state["editing_now"] = False

#     with st.expander("Edit a Record", expanded=st.session_state["editing_now"]):
#         # Selection logic
#         selected_program = st.selectbox("Select Program to Edit", options=urgent["program"])
#         record = urgent[urgent["program"] == selected_program].iloc[0]
#         selected_id = record["id"]

#         if st.button("Open Edit Form"):
#             st.session_state["editing_now"] = True
#             st.rerun()

#         # 2. The Full Edit Form
#         if st.session_state["editing_now"]:
#             st.divider()
#             with st.form("Update Application"):
#                 col1, col2 = st.columns(2)
                
#                 with col1:
#                     u_univ = st.text_input("University *", value=record["university"] or "")
#                     u_prog = st.text_input("Program *", value=record["program"] or "")
#                     u_dept = st.text_input("Department", value=record["department"] or "")
#                     u_country = st.text_input("Country", value=record["country"] or "")
#                     u_status = st.selectbox("Status", STATUSES, index=STATUSES.index(record["status"]) if record["status"] in STATUSES else 0)
#                     u_priority = st.selectbox("Priority", PRIORITIES, index=PRIORITIES.index(record["priority"]) if record["priority"] in PRIORITIES else 1)
                
#                 with col2:
#                     u_s_name = st.text_input("Supervisor Name", value=record["supervisor_name"] or "")
#                     u_s_email = st.text_input("Supervisor Email", value=record["supervisor_email"] or "")
#                     u_portal = st.text_input("Portal Link", value=record["portal_link"] or "")
#                     u_deadline = st.text_input("Deadline (YYYY-MM-DD)", value=str(record["deadline"]) if record["deadline"] else "")
#                     u_fee = st.number_input("Application Fee", min_value=0.0, step=1.0, value=float(record["fee"] or 0))
                
#                 st.divider()
#                 c1, c2 = st.columns(2)
#                 u_fee_paid = c1.checkbox("Fee Paid", value=bool(record["fee_paid"]))
#                 u_contacted = c2.checkbox("Supervisor Contacted", value=bool(record["contacted_supervisor"]))
                
#                 u_notes = st.text_area("Notes", value=record["notes"] or "")
                
#                 submit_col, cancel_col = st.columns([1, 1])
#                 save_btn = submit_col.form_submit_button("Update Record")
#                 cancel_btn = cancel_col.form_submit_button("Cancel")

#             if save_btn:
#                 # Map the form variables back to your update function
#                 update_application(
#                     int(selected_id),
#                     {
#                         "university": u_univ.strip(),
#                         "department": u_dept.strip(),
#                         "program": u_prog.strip(),
#                         "country": u_country.strip(),
#                         "supervisor_name": u_s_name.strip(),
#                         "supervisor_email": u_s_email.strip(),
#                         "portal_link": u_portal.strip(),
#                         "deadline": u_deadline.strip() if u_deadline else None,
#                         "fee": u_fee,
#                         "fee_paid": u_fee_paid,
#                         "status": u_status,
#                         "priority": u_priority,
#                         "contacted_supervisor": u_contacted,
#                         "notes": u_notes.strip(),
#                     },
#                 )
#                 st.session_state["editing_now"] = False
#                 st.success(f"Successfully updated {u_prog}!")
#                 st.rerun()

#             if cancel_btn:
#                 st.session_state["editing_now"] = False
#                 st.rerun()





# st.divider()
# # ========================================== ==============================================
# # Editng form endied 
# # ==========================================================================================

# # Applying tab
# st.subheader("Apply")
# # urgent = df[
# #     df['deadline_status'] != "Within 7 days" and df['status'] != "submited"
# # ].copy()

# apply = df[
#     (df['status'] == "On Queue")
# ].copy()

# styled_apply = apply[
#     # ["university", "program", "country", "portal_link","deadline", "deadline_status", "status", "priority"]
#     ["university","program", "portal_link","deadline", "deadline_status", "status", "priority"]
# ].style.map(color_priority, subset=["priority"]).map(color_deadline_status,subset=['deadline_status'])
# st.dataframe(
#     styled_apply,
#     column_config={
#         "portal_link": st.column_config.LinkColumn("Official Link")
#     },
#     # use_container_width=True
#     width='content'
# )

# # Raejected tab
# st.subheader("Rejected")
# # urgent = df[
# #     df['deadline_status'] != "Within 7 days" and df['status'] != "submited"
# # ].copy()

# reject = df[
#     (df['status'] == "Rejected")
# ].copy()

# styled_rejected = reject[
#     # ["university", "program", "country", "portal_link","deadline", "deadline_status", "status", "priority"]
#     ["university","program", "portal_link","deadline", "deadline_status", "status", "priority"]
# ].style.map(color_priority, subset=["priority"]).map(color_deadline_status,subset=['deadline_status'])
# st.dataframe(
#     styled_rejected,
#     column_config={
#         "portal_link": st.column_config.LinkColumn("Official Link")
#     },
#     # use_container_width=True
#     width='content'
# )


# st.subheader("All applications summary")
# st.dataframe(
#     df[["id", "university", "program", "country", "deadline", "deadline_status", "status", "priority"]],
#     # use_container_width=True,
#     width='content'
# )


# import streamlit as st
# import pandas as pd

# from models import PRIORITIES, STATUSES
# from database import get_all_applications, init_db, update_application
# from utils import rows_to_dataframe, classify_deadline, color_priority, color_deadline_status


# DISPLAY_COLUMNS = ["university", "program", "portal_link", "deadline", "deadline_status", "status", "priority"]
# SUMMARY_COLUMNS = ["id", "university", "program", "country", "deadline", "deadline_status", "status", "priority"]


# def with_display_deadline(frame: pd.DataFrame) -> pd.DataFrame:
#     """
#     Returns a copy of `frame` with a human-readable `deadline` column
#     (e.g. 'Nov 15, 2026 11:59 PM') instead of the raw ISO timestamp that's
#     stored in the database. Rows with an unparseable/missing deadline are
#     left blank rather than crashing the page.
#     """
#     out = frame.copy()
#     parsed = pd.to_datetime(out["deadline"], errors="coerce")
#     out["deadline"] = parsed.dt.strftime("%b %d, %Y %I:%M %p").fillna("")
#     return out


# def show_table(frame: pd.DataFrame, empty_message: str):
#     """Renders a styled, deadline-sorted table, or an info message if empty."""
#     if frame.empty:
#         st.info(empty_message)
#         return

#     sorted_frame = frame.sort_values("deadline")
#     display_frame = with_display_deadline(sorted_frame)[DISPLAY_COLUMNS]

#     styled = display_frame.style.map(color_priority, subset=["priority"]).map(
#         color_deadline_status, subset=["deadline_status"]
#     )
#     st.dataframe(
#         styled,
#         column_config={"portal_link": st.column_config.LinkColumn("Official Link")},
#         width="content",
#         hide_index=True,
#     )


# init_db()
# st.title("📊 Applications")

# rows = get_all_applications()
# df = rows_to_dataframe(rows)

# # If there are no applications, stop here rather than rendering empty tables.
# if df.empty:
#     st.warning("No applications added yet.")
#     st.stop()

# df["deadline_status"] = df["deadline"].apply(classify_deadline)

# # --- Summary metrics ---
# c1, c2, c3, c4 = st.columns(4)
# c1.metric("Total", len(df))
# c2.metric("Submitted", int((df["status"] == "Submitted").sum()))
# c3.metric("Within 7 days", int((df["deadline_status"] == "Within 7 days").sum()))
# c4.metric("Within 15 days", int((df["deadline_status"] == "Within 15 days").sum()))

# # --- Urgent tab ---
# # Anything within 15 days is urgent, including the stricter "within 7 days"
# # bucket — previously this only matched "Within 15 days" and silently
# # excluded the most time-sensitive applications.
# urgent = df[df["deadline_status"].isin(["Within 7 days", "Within 15 days"])].copy()

# st.subheader("Upcoming / urgent")
# show_table(urgent, "No urgent applications at the moment.")

# # =====================================================================================
# # Editing form
# # =====================================================================================
# if not urgent.empty:
#     if "editing_now" not in st.session_state:
#         st.session_state["editing_now"] = False

#     with st.expander("Edit a Record", expanded=st.session_state["editing_now"]):
#         selected_program = st.selectbox("Select Program to Edit", options=urgent["program"])
#         record = urgent[urgent["program"] == selected_program].iloc[0]
#         selected_id = record["id"]

#         if st.button("Open Edit Form"):
#             st.session_state["editing_now"] = True
#             st.rerun()

#         if st.session_state["editing_now"]:
#             st.divider()
#             with st.form("Update Application"):
#                 col1, col2 = st.columns(2)

#                 with col1:
#                     u_univ = st.text_input("University *", value=record["university"] or "")
#                     u_prog = st.text_input("Program *", value=record["program"] or "")
#                     u_dept = st.text_input("Department", value=record["department"] or "")
#                     u_country = st.text_input("Country", value=record["country"] or "")
#                     u_status = st.selectbox(
#                         "Status", STATUSES,
#                         index=STATUSES.index(record["status"]) if record["status"] in STATUSES else 0,
#                     )
#                     u_priority = st.selectbox(
#                         "Priority", PRIORITIES,
#                         index=PRIORITIES.index(record["priority"]) if record["priority"] in PRIORITIES else 1,
#                     )

#                 with col2:
#                     u_s_name = st.text_input("Supervisor Name", value=record["supervisor_name"] or "")
#                     u_s_email = st.text_input("Supervisor Email", value=record["supervisor_email"] or "")
#                     u_portal = st.text_input("Portal Link", value=record["portal_link"] or "")
#                     u_deadline = st.text_input(
#                         "Deadline (YYYY-MM-DD)", value=str(record["deadline"]) if record["deadline"] else ""
#                     )
#                     u_fee = st.number_input(
#                         "Application Fee", min_value=0.0, step=1.0, value=float(record["fee"] or 0)
#                     )

#                 st.divider()
#                 cc1, cc2 = st.columns(2)
#                 u_fee_paid = cc1.checkbox("Fee Paid", value=bool(record["fee_paid"]))
#                 u_contacted = cc2.checkbox("Supervisor Contacted", value=bool(record["contacted_supervisor"]))

#                 u_notes = st.text_area("Notes", value=record["notes"] or "")

#                 submit_col, cancel_col = st.columns([1, 1])
#                 save_btn = submit_col.form_submit_button("Update Record")
#                 cancel_btn = cancel_col.form_submit_button("Cancel")

#             if save_btn:
#                 update_application(
#                     int(selected_id),
#                     {
#                         "university": u_univ.strip(),
#                         "department": u_dept.strip(),
#                         "program": u_prog.strip(),
#                         "country": u_country.strip(),
#                         "supervisor_name": u_s_name.strip(),
#                         "supervisor_email": u_s_email.strip(),
#                         "portal_link": u_portal.strip(),
#                         "deadline": u_deadline.strip() if u_deadline else None,
#                         "fee": u_fee,
#                         "fee_paid": u_fee_paid,
#                         "status": u_status,
#                         "priority": u_priority,
#                         "contacted_supervisor": u_contacted,
#                         "notes": u_notes.strip(),
#                     },
#                 )
#                 st.session_state["editing_now"] = False
#                 st.success(f"Successfully updated {u_prog}!")
#                 st.rerun()

#             if cancel_btn:
#                 st.session_state["editing_now"] = False
#                 st.rerun()

# st.divider()
# # =====================================================================================
# # Apply / Rejected / Summary tabs
# # =====================================================================================

# st.subheader("Apply")
# apply_df = df[df["status"] == "On Queue"].copy()
# show_table(apply_df, "No applications currently on the queue.")

# st.subheader("Rejected")
# reject_df = df[df["status"] == "Rejected"].copy()
# show_table(reject_df, "No rejected applications.")

# st.subheader("All applications summary")
# summary = with_display_deadline(df.sort_values("deadline"))[SUMMARY_COLUMNS]
# st.dataframe(summary, width="content", hide_index=True)



import streamlit as st
import pandas as pd

from models import PRIORITIES, STATUSES
from database import get_all_applications, init_db, update_application
from utils import rows_to_dataframe, classify_deadline, color_priority, color_deadline_status, days_until_deadline


DISPLAY_COLUMNS = ["university", "program", "portal_link", "deadline", "deadline_status", "status", "priority"]
SUMMARY_COLUMNS = ["id", "university", "program", "country", "deadline", "deadline_status", "status", "priority"]


def with_display_deadline(frame: pd.DataFrame) -> pd.DataFrame:
    """
    Returns a copy of `frame` with a human-readable `deadline` column
    (e.g. 'Nov 15, 2026 11:59 PM') instead of the raw ISO timestamp that's
    stored in the database. Rows with an unparseable/missing deadline are
    left blank rather than crashing the page.
    """
    out = frame.copy()
    parsed = pd.to_datetime(out["deadline"], errors="coerce")
    out["deadline"] = parsed.dt.strftime("%b %d, %Y %I:%M %p").fillna("")
    return out


def show_table(frame: pd.DataFrame, empty_message: str):
    """Renders a styled, deadline-sorted table, or an info message if empty."""
    if frame.empty:
        st.info(empty_message)
        return

    sorted_frame = frame.sort_values("deadline")
    display_frame = with_display_deadline(sorted_frame)[DISPLAY_COLUMNS]

    styled = display_frame.style.map(color_priority, subset=["priority"]).map(
        color_deadline_status, subset=["deadline_status"]
    )
    st.dataframe(
        styled,
        column_config={"portal_link": st.column_config.LinkColumn("Official Link")},
        width="content",
        hide_index=True,
    )


init_db()
st.title("📊 Applications")

rows = get_all_applications()
df = rows_to_dataframe(rows)

# If there are no applications, stop here rather than rendering empty tables.
if df.empty:
    st.warning("No applications added yet.")
    st.stop()

df["deadline_status"] = df["deadline"].apply(classify_deadline)
df["days_left"] = df["deadline"].apply(days_until_deadline)

# --- Summary metrics ---
# Use the numeric day count for filtering/counting, not the deadline_status
# label — that label is now a dynamic string like "Within 5 days", so it
# can't be exact-matched against fixed thresholds.
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total", len(df))
c2.metric("Submitted", int((df["status"] == "Submitted").sum()))
c3.metric("Within 7 days", int(df["days_left"].between(0, 7).sum()))
c4.metric("Within 15 days", int(df["days_left"].between(8, 15).sum()))

# --- Urgent tab ---
# Anything due within 15 days (including overdue-adjacent same-day items).
urgent = df[df["days_left"].notna() & (df["days_left"] <= 15)].copy()

st.subheader("Upcoming / urgent")
show_table(urgent, "No urgent applications at the moment.")

# =====================================================================================
# Editing form
# =====================================================================================
if not urgent.empty:
    if "editing_now" not in st.session_state:
        st.session_state["editing_now"] = False

    with st.expander("Edit a Record", expanded=st.session_state["editing_now"]):
        selected_program = st.selectbox("Select Program to Edit", options=urgent["program"])
        record = urgent[urgent["program"] == selected_program].iloc[0]
        selected_id = record["id"]

        if st.button("Open Edit Form"):
            st.session_state["editing_now"] = True
            st.rerun()

        if st.session_state["editing_now"]:
            st.divider()
            with st.form("Update Application"):
                col1, col2 = st.columns(2)

                with col1:
                    u_univ = st.text_input("University *", value=record["university"] or "")
                    u_prog = st.text_input("Program *", value=record["program"] or "")
                    u_dept = st.text_input("Department", value=record["department"] or "")
                    u_country = st.text_input("Country", value=record["country"] or "")
                    u_status = st.selectbox(
                        "Status", STATUSES,
                        index=STATUSES.index(record["status"]) if record["status"] in STATUSES else 0,
                    )
                    u_priority = st.selectbox(
                        "Priority", PRIORITIES,
                        index=PRIORITIES.index(record["priority"]) if record["priority"] in PRIORITIES else 1,
                    )

                with col2:
                    u_s_name = st.text_input("Supervisor Name", value=record["supervisor_name"] or "")
                    u_s_email = st.text_input("Supervisor Email", value=record["supervisor_email"] or "")
                    u_portal = st.text_input("Portal Link", value=record["portal_link"] or "")
                    u_deadline = st.text_input(
                        "Deadline (YYYY-MM-DD)", value=str(record["deadline"]) if record["deadline"] else ""
                    )
                    u_fee = st.number_input(
                        "Application Fee", min_value=0.0, step=1.0, value=float(record["fee"] or 0)
                    )

                st.divider()
                cc1, cc2 = st.columns(2)
                u_fee_paid = cc1.checkbox("Fee Paid", value=bool(record["fee_paid"]))
                u_contacted = cc2.checkbox("Supervisor Contacted", value=bool(record["contacted_supervisor"]))

                u_notes = st.text_area("Notes", value=record["notes"] or "")

                submit_col, cancel_col = st.columns([1, 1])
                save_btn = submit_col.form_submit_button("Update Record")
                cancel_btn = cancel_col.form_submit_button("Cancel")

            if save_btn:
                update_application(
                    int(selected_id),
                    {
                        "university": u_univ.strip(),
                        "department": u_dept.strip(),
                        "program": u_prog.strip(),
                        "country": u_country.strip(),
                        "supervisor_name": u_s_name.strip(),
                        "supervisor_email": u_s_email.strip(),
                        "portal_link": u_portal.strip(),
                        "deadline": u_deadline.strip() if u_deadline else None,
                        "fee": u_fee,
                        "fee_paid": u_fee_paid,
                        "status": u_status,
                        "priority": u_priority,
                        "contacted_supervisor": u_contacted,
                        "notes": u_notes.strip(),
                    },
                )
                st.session_state["editing_now"] = False
                st.success(f"Successfully updated {u_prog}!")
                st.rerun()

            if cancel_btn:
                st.session_state["editing_now"] = False
                st.rerun()

st.divider()
# =====================================================================================
# Apply / Rejected / Summary tabs
# =====================================================================================

st.subheader("Apply")
apply_df = df[df["status"] == "On Queue"].copy()
show_table(apply_df, "No applications currently on the queue.")

st.subheader("Rejected")
reject_df = df[df["status"] == "Rejected"].copy()
show_table(reject_df, "No rejected applications.")

st.subheader("All applications summary")
summary = with_display_deadline(df.sort_values("deadline"))[SUMMARY_COLUMNS]
st.dataframe(summary, width="content", hide_index=True)