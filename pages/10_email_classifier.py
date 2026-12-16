"""
Supervisor reply classifier: a Streamlit page powered by Laya.

Where to put it: in your repo, create a folder called `pages/` next to your
main app file and save this as `pages/email_classifier.py`.
Streamlit will show it automatically in the sidebar.

Add to requirements.txt:  laya
"""
import streamlit as st
from laya import Router

st.set_page_config(page_title="Reply Classifier", page_icon="📬")
st.title("📬 Supervisor reply classifier")
st.caption("Paste a reply from a professor. Laya will tell you what kind of reply it is.")


# Load the model once and reuse it (it is slow to load, fast to run)
@st.cache_resource(show_spinner="Loading Laya model (first time only)...")
def load_router():
    return Router(preload=True)


# The questions we ask Laya about every email
QUESTIONS = {
    "reply_type": {
        "type": "choice",
        "instructions": "What kind of reply is this email from a professor?",
        "criteria": {
            "interested": "positive reply, wants to talk or learn more",
            "interview": "invites to a call, meeting or interview",
            "more_info": "asks for CV, documents or more details",
            "rejection": "polite no, no funding or no openings",
            "auto_reply": "automatic out-of-office or acknowledgement",
        },
    },
    "needs_response": {
        "type": "noul",
        "instructions": "Does this email require a reply or action from the applicant?",
    },
    "wants_call": {
        "type": "noul",
        "instructions": "Is the professor proposing a call, meeting or interview?",
    },
}

# Change these to match the exact status names used in YOUR tracker
SUGGESTED_STATUS = {
    "interested": "In discussion",
    "interview": "Interview / call",
    "more_info": "Action needed: send documents",
    "rejection": "Closed: rejected",
    "auto_reply": "Waiting",
}


def read(result, key):
    """Laya's output format may change between versions, so read defensively."""
    try:
        return result[key]
    except (TypeError, KeyError):
        return getattr(result, key, None)


email_text = st.text_area("Email text", height=220, placeholder="Paste the professor's reply here...")

if st.button("Classify", type="primary", disabled=not email_text.strip()):
    router = load_router()
    with st.spinner("Thinking..."):
        result = router.predict({"body": email_text}, QUESTIONS)

    st.session_state["last_result"] = result

result = st.session_state.get("last_result")
if result is not None:
    reply_type = read(result, "reply_type")
    st.subheader("Result")
    st.write("**Reply type:**", reply_type)
    st.write("**Needs my response:**", read(result, "needs_response"))
    st.write("**Proposes a call:**", read(result, "wants_call"))

    # If reply_type is a plain label string, suggest a status.
    if isinstance(reply_type, str) and reply_type in SUGGESTED_STATUS:
        st.info(f"Suggested status: **{SUGGESTED_STATUS[reply_type]}**")
        # TODO: connect to your app's data, e.g. a button that updates
        # the selected application's status in your database/sheet.

    # Always check the raw output the first time, to see the real structure.
    with st.expander("Raw Laya output (for debugging)"):
        st.write(result)

    st.caption("Laya can be wrong. Treat this as a suggestion and check important emails yourself.")
