import streamlit as st
from auth import require_login

current_user = require_login()

# st.title("Analysis")


# Authentication ==============



import streamlit as st

def run_analyzer():
    st.title("📝 Text Count Analyzer")
    st.markdown("Paste your text below to get instant counts for words, spaces, and characters.")

    # Input area
    user_text = st.text_area("Input Text", placeholder="Paste your content here...", height=300)

    if user_text:
        # Logic calculations
        words = user_text.split()
        word_count = len(words)
        total_chars_with_spaces = len(user_text)
        space_count = user_text.count(' ')
        # Removes all whitespace (spaces, tabs, newlines)
        chars_no_spaces = len(''.join(words))

        st.divider()
        
        # Displaying results in columns for a professional look
        col1, col2 = st.columns(2)
        col3, col4 = st.columns(2)

        with col1:
            st.metric("Word Count", word_count)
        with col2:
            st.metric("Space Count", space_count)
        with col3:
            st.metric("Total Chars (with spaces)", total_chars_with_spaces)
        with col4:
            st.metric("Total Chars (no spaces)", chars_no_spaces)

        # Optional: Character density or preview
        with st.expander("View Raw Data"):
            st.write({
                "Word Count": word_count,
                "Space Count": space_count,
                "Chars (Incl. Space)": total_chars_with_spaces,
                "Chars (Excl. Space)": chars_no_spaces
            })
    else:
        st.info("Waiting for text input...")

if __name__ == "__main__":
    run_analyzer()