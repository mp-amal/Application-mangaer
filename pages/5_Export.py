from io import BytesIO

import streamlit as st

from database import get_all_applications
import gcal
from ics import ALARM_CHOICES, DEFAULT_ALARMS, build_calendar
from models import DONE_STATUSES, STATUSES
from ui import header, page
from utils import days_until_deadline, rows_to_dataframe

page("Export", "📦")
header("📦", "Export", "Put deadlines in your calendar, or take your data into a spreadsheet.")

df = rows_to_dataframe(get_all_applications())
if df.empty:
    st.info("Nothing to export yet.")
    st.stop()

tab_cal, tab_data = st.tabs(["📅 Calendar", "📊 Spreadsheet"])

with tab_cal:
    st.write("Keep your deadlines in Google Calendar, with reminders on your phone.")

    default_statuses = [s for s in STATUSES if s not in DONE_STATUSES]
    chosen = st.multiselect("Which applications?", STATUSES, default=default_statuses)
    alarms = st.multiselect("Remind me", list(ALARM_CHOICES), default=DEFAULT_ALARMS)
    upcoming_only = st.checkbox("Only deadlines that haven't passed yet", value=True)

    selected = df[df["status"].isin(chosen)]
    if upcoming_only:
        days = selected["deadline"].apply(days_until_deadline)
        selected = selected[days.notna() & (days >= 0)]
    records = selected.to_dict("records")

    st.divider()
    st.subheader("🔄 Sync to Google Calendar")
    config = gcal.load_config(st.secrets)
    if config is None:
        st.info(
            "Google Calendar sync isn't set up yet. Add a `[gcal]` section to your secrets "
            "(see the README for the 5 setup steps). Until then, use the file download below."
        )
    else:
        calendar_id, account_info = config
        st.caption(
            f"{len(records)} deadline(s) will be in the calendar. Applications outside this selection "
            "are removed from it. Only events created by this app are ever changed."
        )
        if st.button("Sync now", type="primary"):
            with st.spinner("Talking to Google Calendar..."):
                try:
                    service = gcal.get_service(account_info)
                    result = gcal.sync(service, calendar_id, records, alarms)
                    st.success(
                        f"Done: {result['created']} added, {result['updated']} updated, "
                        f"{result['deleted']} removed" + (f", {result['skipped']} skipped (no valid deadline)." if result["skipped"] else ".")
                    )
                except Exception as err:  # show a friendly message, not a traceback
                    st.error(gcal.explain_error(err, account_info.get("client_email", "")))

    st.divider()
    st.subheader("📥 Or download a calendar file")
    ics_text, skipped = build_calendar(records, alarms)
    count = len(records) - skipped
    if count == 0:
        st.warning("No applications with a deadline match your choices.")
    else:
        st.caption(f"{count} deadline(s) in the file." + (f" {skipped} skipped (no valid deadline)." if skipped else ""))
        st.download_button("Download calendar file (.ics)", ics_text.encode("utf-8"),
                           file_name="phd_deadlines.ics", mime="text/calendar")
    with st.expander("How do I import the file?"):
        st.markdown(
            """
- **Google Calendar (web):** Settings → *Import & export* → *Import* → choose the file.
- **Apple Calendar:** double-click the file and pick the calendar.
- **Outlook:** *File → Open & Export → Import/Export → iCalendar*.

Importing a fresh file later should update existing events instead of adding copies.
            """
        )

with tab_data:
    st.write(f"{len(df)} applications ready to download.")
    c1, c2 = st.columns(2)
    c1.download_button("Download CSV", df.to_csv(index=False).encode("utf-8"),
                       file_name="phd_applications.csv", mime="text/csv", width="stretch")
    buffer = BytesIO()
    df.to_excel(buffer, index=False)
    c2.download_button("Download Excel", buffer.getvalue(), file_name="phd_applications.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", width="stretch")
