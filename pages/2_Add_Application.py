
# import streamlit as st
# import zoneinfo
# from datetime import datetime, time, datetime as dt
# from zoneinfo import ZoneInfo
# from database import create_application, init_db, upsert_document
# from models import DEFAULT_DOCUMENTS, PRIORITIES, STATUSES, COUNTRY_TIMEZONES
# from utils import get_timezone_from_university, convert_to_ist

# from geopy.geocoders import Nominatim
# from timezonefinder import TimezoneFinder


# # --- Initialize Global Geolocation Objects ---
# geolocator = Nominatim(user_agent="phd_deadline_tracker_app")
# tf = TimezoneFinder()

# st.set_page_config(page_title="Smart PhD Deadline Tracker", page_icon="🎓",)

# # --- Supported Timezone Database (Curated Dropdown fallback) ---



# # --- Streamlit UI Layout ---
# st.title("🎓 Smart PhD Application Deadline Tracker")
# st.write("Provide the university and local deadline details below. The system automatically processes structural coordinates, conversions, and status flags instantly.")
# st.markdown("---")

# # col_uni, col_mode = st.columns([2, 1])

# # with col_uni:
# #     university_name = st.text_input(
# #         "Enter University Name", 
# #         placeholder="e.g., EPFL, Stanford University, University of Cambridge",
# #         help="Type the full or abbreviated name. The app will search for its geographical position automatically."
# #     )

# # with col_mode:
# #     timezone_mode = st.selectbox("Location Profile Mode", options=list(COUNTRY_TIMEZONES.keys()))
# #     selected_tz_preset = COUNTRY_TIMEZONES[timezone_mode]

# # # Dynamic field for explicit manual override entry
# # if selected_tz_preset == "CUSTOM":
# #     custom_tz_input = st.text_input(
# #         "Enter IANA Timezone Identifier", 
# #         value="Europe/Zurich",
# #         help="Must be a valid database key. Examples: 'Europe/Amsterdam', 'Asia/Seoul'."
# #     ).strip()
# #     target_timezone = custom_tz_input
# # else:
# #     target_timezone = selected_tz_preset

# # col1, col2 = st.columns(2)
# # with col1:
# #     deadline_date = st.date_input("Local Deadline Date", value=datetime.today())
# # with col2:
# #     deadline_time = st.time_input("Local Deadline Time", value=time(23, 59))
# # ist_dt_obj = None
# # # --- Automatic Calculation Logic Execution ---
# # if university_name.strip():
# #     detected_timezone = None
# #     resolved_address = "Preset / Custom Override Profile Active"
# #     valid_global_timezones = zoneinfo.available_timezones()

# #     # Step 1: Handle Resolution Strategy
# #     if target_timezone == "AUTO":
# #         with st.spinner("Searching for university coordinates and time offsets..."):
# #             detected_timezone, resolved_address = get_timezone_from_university(university_name)
# #     else:
# #         if target_timezone in valid_global_timezones:
# #             detected_timezone = target_timezone

# #     # Step 2: Handle Presentation and Conversions
# #     if not detected_timezone:
# #         st.error(
# #             f"⚠️ **Could not dynamically resolve timezone profiles for '{university_name}'.** \n\n"
# #             "Try switching 'Location Profile Mode' to a preset profile, or type out the full official country name (e.g., 'Ecole Polytechnique Federale de Lausanne')."
# #         )
# #     else:
        
# #         # Calculate metric profiles
# #         ist_result, ist_dt_obj, dst_active = convert_to_ist(deadline_date, deadline_time, detected_timezone)
# #         # st.text(ist_dt_obj.isoformat())  # Debug: Show the raw IST datetime object for verification
# #         # Real-time processing checks to verify if the window is closed
# #         current_ist_now = datetime.now(ZoneInfo("Asia/Kolkata"))
# #         is_past_deadline = current_ist_now > ist_dt_obj

# #         st.success(f"### 🕰️ Live Target Deadline Details:")
# #         st.metric(label="Indian Standard Time (IST) Deadline", value=ist_result)
        
# #         # Immediate Warning Alert Trigger if out of time
# #         if is_past_deadline:
# #             st.error("🚨 **Warning:** This application deadline has already passed relative to Indian Standard Time!")
# #         else:
# #             time_remaining = ist_dt_obj - current_ist_now
# #             days = time_remaining.days
# #             hours, remainder = divmod(time_remaining.seconds, 3600)
# #             minutes, _ = divmod(remainder, 60)
# #             st.warning(f"⏳ **Time Remaining:** {days}d {hours}h {minutes}m until submission close.")
# #             st.text(f"deadline IST Time: {ist_dt_obj.strftime('%A, %B %d, %Y at %I:%M %p')}")  # Show current IST time for reference

# #         # Context layout diagnostics
# #         st.markdown(f"**📍 Parsed Location String:** `{resolved_address}`")
# #         dst_status_msg = "Daylight Saving Time (DST) **is active** there on this date." if dst_active else "Standard Time **is active** (No DST) there on this date."
# #         st.info(f"**Zone Resolved:** `{detected_timezone}`. {dst_status_msg}")
# # else:
# #     st.info("💡 Enter a university name above to see real-time automatic calculations.")



# col_uni, col_mode = st.columns([2, 1])

# with col_uni:
#     university_name = st.text_input(
#         "Enter University Name", 
#         placeholder="e.g., EPFL, Stanford University, University of Cambridge",
#         help="Type the full or abbreviated name. The app will search for its geographical position automatically."
#     )

# with col_mode:
#     timezone_mode = st.selectbox("Location Profile Mode", options=list(COUNTRY_TIMEZONES.keys()))
#     selected_tz_preset = COUNTRY_TIMEZONES[timezone_mode]

# # Dynamic field for explicit manual override entry
# if selected_tz_preset == "CUSTOM":
#     custom_tz_input = st.text_input(
#         "Enter IANA Timezone Identifier", 
#         value="Europe/Zurich",
#         help="Must be a valid database key. Examples: 'Europe/Amsterdam', 'Asia/Seoul'."
#     ).strip()
#     target_timezone = custom_tz_input
# else:
#     target_timezone = selected_tz_preset

# col1, col2 = st.columns(2)
# with col1:
#     deadline_date = st.date_input("Local Deadline Date", value=datetime.today())
# with col2:
#     deadline_time = st.time_input("Local Deadline Time", value=time(23, 59))

# # --- Automatic Calculation Logic Execution ---
# if university_name.strip():
#     detected_timezone = None
#     resolved_address = "Preset / Custom Override Profile Active"
#     valid_global_timezones = zoneinfo.available_timezones()

#     # Step 1: Handle Resolution Strategy
#     if target_timezone == "AUTO":
#         with st.spinner("Searching for university coordinates and time offsets..."):
#             detected_timezone, resolved_address = get_timezone_from_university(university_name)
#     else:
#         if target_timezone in valid_global_timezones:
#             detected_timezone = target_timezone

#     # Step 2: Handle Presentation and Conversions
#     if not detected_timezone:
#         st.error(
#             f"⚠️ **Could not dynamically resolve timezone profiles for '{university_name}'.** \n\n"
#             "Try switching 'Location Profile Mode' to a preset profile, or type out the full official country name (e.g., 'Ecole Polytechnique Federale de Lausanne')."
#         )
#     else:
#         # Calculate metric profiles
#         ist_result, ist_dt_obj, dst_active = convert_to_ist(deadline_date, deadline_time, detected_timezone)
        
#         # Real-time processing checks to verify if the window is closed
#         current_ist_now = datetime.now(ZoneInfo("Asia/Kolkata"))
#         is_past_deadline = current_ist_now > ist_dt_obj

#         st.success(f"### 🕰️ Live Target Deadline Details:")
#         st.metric(label="Indian Standard Time (IST) Deadline", value=ist_result)
        
#         # Immediate Warning Alert Trigger if out of time
#         if is_past_deadline:
#             st.error("🚨 **Warning:** This application deadline has already passed relative to Indian Standard Time!")
#         else:
#             time_remaining = ist_dt_obj - current_ist_now
#             days = time_remaining.days
#             hours, remainder = divmod(time_remaining.seconds, 3600)
#             minutes, _ = divmod(remainder, 60)
#             st.warning(f"⏳ **Time Remaining:** {days}d {hours}h {minutes}m until submission close.")

#         # Context layout diagnostics
#         st.markdown(f"**📍 Parsed Location String:** `{resolved_address}`")
#         dst_status_msg = "Daylight Saving Time (DST) **is active** there on this date." if dst_active else "Standard Time **is active** (No DST) there on this date."
#         st.info(f"**Zone Resolved:** `{detected_timezone}`. {dst_status_msg}")
# else:
#     st.info("💡 Enter a university name above to see real-time automatic calculations.")














# st.markdown("---")

# # --- Form Section for Meta Specifications ---
# with st.form("add_application_form", clear_on_submit=True):
#     st.markdown("### 📋 Application Details")
#     department = st.text_input("Department")
#     program = st.text_input("Program *")
#     country = st.text_input("Country")
#     supervisor_name = st.text_input("Supervisor name")
#     supervisor_email = st.text_input("Supervisor email")
#     portal_link = st.text_input("Portal link")
    
#     fee = st.number_input("Application fee", min_value=0.0, step=1.0)
#     fee_paid = st.checkbox("Fee paid")
#     status = st.selectbox("Status", STATUSES, index=1)
#     priority = st.selectbox("Priority", PRIORITIES, index=1)
#     contacted_supervisor = st.checkbox("Supervisor contacted")
#     notes = st.text_area("Notes")

#     st.markdown("### Default document checklist")
#     selected_docs = st.multiselect(
#         "Documents to create for this application",
#         DEFAULT_DOCUMENTS,
#         default=DEFAULT_DOCUMENTS,
#     )
#     # deadline_iso_to_save = ist_dt_obj.isoformat() if ist_dt_obj else None

#     deadline_iso_to_save = ist_dt_obj.isoformat() if ist_dt_obj else None
#     # deadline_dt = ist_dt_obj.strftime("%I:%M:%S %p") if ist_dt_obj else None
#     # st.text(f"Debug: IST Deadline ISO to Save: {deadline_iso_to_save}, IST Deadline Timestamp: {deadline_dt}")  # Debug output for verification

#     is_disabled = ist_dt_obj is not None

#     # Pass that boolean directly to the disabled parameter
#     submitted = st.form_submit_button("Save application", disabled=is_disabled)

# if submitted:
#     if not university_name.strip() or not program.strip():
#         st.error("University and Program are required fields.")
#     elif not deadline_iso_to_save:
#         st.error("Cannot save application without resolving a valid location deadline. Please verify the University Name.")
#     else:
#         app_id = create_application(
#             {
#                 "university": university_name.strip(),
#                 "department": department.strip(),
#                 "program": program.strip(),
#                 "country": country.strip(),
#                 "supervisor_name": supervisor_name.strip(),
#                 "supervisor_email": supervisor_email.strip(),
#                 "portal_link": portal_link.strip(),
#                 "deadline": deadline_iso_to_save,  # Saves the absolute, localized IST-offset ISO string
#                 # "deadline_dt":deadline_dt,
#                 "fee": fee,
#                 "fee_paid": fee_paid,
#                 "status": status,
#                 "priority": priority,
#                 "contacted_supervisor": contacted_supervisor,
#                 "notes": notes.strip(),
#             }
#         )

#         for doc in selected_docs:
#             upsert_document(app_id, doc, True, False, "", "")

#         st.success(f"Application saved with ID {app_id}. Integrated deadline saved: {deadline_iso_to_save}")



import streamlit as st
import zoneinfo
from datetime import datetime, time, datetime as dt
from zoneinfo import ZoneInfo
from database import create_application, init_db, upsert_document
from models import DEFAULT_DOCUMENTS, PRIORITIES, STATUSES, COUNTRY_TIMEZONES
from utils import get_timezone_from_university, convert_to_ist

from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder


# --- Initialize Global Geolocation Objects ---
geolocator = Nominatim(user_agent="phd_deadline_tracker_app")
tf = TimezoneFinder()

st.set_page_config(page_title="Smart PhD Deadline Tracker", page_icon="🎓",)

# --- Streamlit UI Layout ---
st.title("🎓 Smart PhD Application Deadline Tracker")
st.write("Provide the university and local deadline details below. The system automatically processes structural coordinates, conversions, and status flags instantly.")
st.markdown("---")

col_uni, col_mode = st.columns([2, 1])

with col_uni:
    university_name = st.text_input(
        "Enter University Name",
        placeholder="e.g., EPFL, Stanford University, University of Cambridge",
        help="Type the full or abbreviated name. The app will search for its geographical position automatically."
    )

with col_mode:
    timezone_mode = st.selectbox("Location Profile Mode", options=list(COUNTRY_TIMEZONES.keys()))
    selected_tz_preset = COUNTRY_TIMEZONES[timezone_mode]

# Dynamic field for explicit manual override entry
if selected_tz_preset == "CUSTOM":
    custom_tz_input = st.text_input(
        "Enter IANA Timezone Identifier",
        value="Europe/Zurich",
        help="Must be a valid database key. Examples: 'Europe/Amsterdam', 'Asia/Seoul'."
    ).strip()
    target_timezone = custom_tz_input
else:
    target_timezone = selected_tz_preset

col1, col2 = st.columns(2)
with col1:
    deadline_date = st.date_input("Local Deadline Date", value=datetime.today())
with col2:
    deadline_time = st.time_input("Local Deadline Time", value=time(23, 59))

# IMPORTANT: must be initialized before the conditional block below, otherwise
# it may never be defined at all (e.g. when university_name is blank), which
# causes a NameError later when the form section checks `if ist_dt_obj`.
ist_dt_obj = None

# --- Automatic Calculation Logic Execution ---
if university_name.strip():
    detected_timezone = None
    resolved_address = "Preset / Custom Override Profile Active"
    valid_global_timezones = zoneinfo.available_timezones()

    # Step 1: Handle Resolution Strategy
    if target_timezone == "AUTO":
        with st.spinner("Searching for university coordinates and time offsets..."):
            detected_timezone, resolved_address = get_timezone_from_university(university_name)
    else:
        if target_timezone in valid_global_timezones:
            detected_timezone = target_timezone

    # Step 2: Handle Presentation and Conversions
    if not detected_timezone:
        st.error(
            f"⚠️ **Could not dynamically resolve timezone profiles for '{university_name}'.** \n\n"
            "Try switching 'Location Profile Mode' to a preset profile, or type out the full official country name (e.g., 'Ecole Polytechnique Federale de Lausanne')."
        )
    else:
        # Calculate metric profiles
        ist_result, ist_dt_obj, dst_active = convert_to_ist(deadline_date, deadline_time, detected_timezone)

        # Real-time processing checks to verify if the window is closed
        current_ist_now = datetime.now(ZoneInfo("Asia/Kolkata"))
        is_past_deadline = current_ist_now > ist_dt_obj

        st.success("### 🕰️ Live Target Deadline Details:")
        st.metric(label="Indian Standard Time (IST) Deadline", value=ist_result)

        # Immediate Warning Alert Trigger if out of time
        if is_past_deadline:
            st.error("🚨 **Warning:** This application deadline has already passed relative to Indian Standard Time!")
        else:
            time_remaining = ist_dt_obj - current_ist_now
            days = time_remaining.days
            hours, remainder = divmod(time_remaining.seconds, 3600)
            minutes, _ = divmod(remainder, 60)
            st.warning(f"⏳ **Time Remaining:** {days}d {hours}h {minutes}m until submission close.")

        # Context layout diagnostics
        st.markdown(f"**📍 Parsed Location String:** `{resolved_address}`")
        dst_status_msg = "Daylight Saving Time (DST) **is active** there on this date." if dst_active else "Standard Time **is active** (No DST) there on this date."
        st.info(f"**Zone Resolved:** `{detected_timezone}`. {dst_status_msg}")
else:
    st.info("💡 Enter a university name above to see real-time automatic calculations.")

st.markdown("---")

# --- Form Section for Meta Specifications ---
with st.form("add_application_form", clear_on_submit=True):
    st.markdown("### 📋 Application Details")
    department = st.text_input("Department")
    program = st.text_input("Program *")
    country = st.text_input("Country")
    supervisor_name = st.text_input("Supervisor name")
    supervisor_email = st.text_input("Supervisor email")
    portal_link = st.text_input("Portal link")

    fee = st.number_input("Application fee", min_value=0.0, step=1.0)
    fee_paid = st.checkbox("Fee paid")
    status = st.selectbox("Status", STATUSES, index=1)
    priority = st.selectbox("Priority", PRIORITIES, index=1)
    contacted_supervisor = st.checkbox("Supervisor contacted")
    notes = st.text_area("Notes")

    st.markdown("### Default document checklist")
    selected_docs = st.multiselect(
        "Documents to create for this application",
        DEFAULT_DOCUMENTS,
        default=DEFAULT_DOCUMENTS,
    )

    deadline_iso_to_save = ist_dt_obj.isoformat() if ist_dt_obj else None

    # The button should be disabled when we DON'T have a resolved deadline yet,
    # not when we do. (This was previously inverted: `ist_dt_obj is not None`.)
    is_disabled = ist_dt_obj is None

    submitted = st.form_submit_button("Save application", disabled=is_disabled)

if submitted:
    if not university_name.strip() or not program.strip():
        st.error("University and Program are required fields.")
    elif not deadline_iso_to_save:
        st.error("Cannot save application without resolving a valid location deadline. Please verify the University Name.")
    else:
        app_id = create_application(
            {
                "university": university_name.strip(),
                "department": department.strip(),
                "program": program.strip(),
                "country": country.strip(),
                "supervisor_name": supervisor_name.strip(),
                "supervisor_email": supervisor_email.strip(),
                "portal_link": portal_link.strip(),
                "deadline": deadline_iso_to_save,  # Saves the absolute, localized IST-offset ISO string
                "fee": fee,
                "fee_paid": fee_paid,
                "status": status,
                "priority": priority,
                "contacted_supervisor": contacted_supervisor,
                "notes": notes.strip(),
            }
        )

        for doc in selected_docs:
            upsert_document(app_id, doc, True, False, "", "")

        st.success(f"Application saved with ID {app_id}. Integrated deadline saved: {deadline_iso_to_save}")