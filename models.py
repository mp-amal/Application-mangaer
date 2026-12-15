STATUSES = ["On Queue", "Preparing", "Submitted", "Rejected", "Skipped"]

# Statuses that mean "nothing more to do"
DONE_STATUSES = {"Submitted", "Rejected", "Skipped"}

# (background, text) colours for the little status pills
STATUS_COLORS = {
    "On Queue": ("#E6EEFB", "#2750A8"),
    "Preparing": ("#FFF1D0", "#8A5A00"),
    "Submitted": ("#DDF3E4", "#17693A"),
    "Rejected": ("#FBE3E1", "#A5281B"),
    "Skipped": ("#ECEEF1", "#565D69"),
}

PRIORITIES = ["High", "Medium", "Low"]

DEFAULT_DOCUMENTS = [
    "CV",
    "Statement of Purpose",
    "Personal Statement",
    "Research Proposal",
    "Transcript",
    "Degree Certificate",
    "English Test",
    "Recommendation Letters",
    "Passport",
    "Statement of Objective"
]


COUNTRY_TIMEZONES = {
    "Auto-Detect via Search": "AUTO",
    "United States (East Coast - MIT, Harvard)": "America/New_York",
    "United States (West Coast - Stanford, Berkeley)": "America/Los_Angeles",
    "United Kingdom (Oxford, Cambridge)": "Europe/London",
    "Germany / France / Switzerland (ETH, EPFL, Max Planck)": "Europe/Berlin",
    "Australia (East Coast - Melbourne, Sydney)": "Australia/Sydney",
    "Singapore (NUS, NTU)": "Asia/Singapore",
    "Canada (Toronto, McGill)": "America/Toronto",
    "Japan (Uni of Tokyo)": "Asia/Tokyo",
    "✨ Custom IANA Timezone...": "CUSTOM"
}
