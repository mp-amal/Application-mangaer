import streamlit as st

conn = st.connection("neon", type="sql", pool_pre_ping=True)
st.dataframe(conn.query("SELECT current_database(), now()", ttl=0))
