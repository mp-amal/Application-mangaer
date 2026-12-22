import streamlit as st
from sqlalchemy import text

conn = st.connection("neon", type="sql", pool_pre_ping=True)

# Create the table if it doesn't exist
with conn.session as s:
    s.execute(text("""
        CREATE TABLE IF NOT EXISTS applications (
            id SERIAL PRIMARY KEY,
            university TEXT NOT NULL,
            supervisor TEXT,
            deadline DATE,
            status TEXT DEFAULT 'Planned'
        )
    """))
    s.commit()

# Add a row
with st.form("add", clear_on_submit=True):
    uni = st.text_input("University")
    sup = st.text_input("Supervisor")
    deadline = st.date_input("Deadline")
    if st.form_submit_button("Save") and uni:
        with conn.session as s:
            s.execute(
                text("INSERT INTO applications (university, supervisor, deadline) "
                     "VALUES (:u, :s, :d)"),
                {"u": uni, "s": sup, "d": deadline},
            )
            s.commit()

# Show the rows (ttl=0 means always fetch fresh data)
st.dataframe(conn.query("SELECT * FROM applications ORDER BY deadline", ttl=0))
