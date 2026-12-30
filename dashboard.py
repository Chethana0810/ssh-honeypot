import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Honeypot Threat Dashboard", layout="wide")
st.title("🛡️ Live Honeypot Attack Dashboard")
st.write("Monitoring decoy login attempts on `127.0.0.1:2222`")

def load_data():
    conn = sqlite3.connect("honeypot.db")
    df = pd.read_sql_query("SELECT * FROM logs ORDER BY id DESC", conn)
    conn.close()
    return df

if st.button("🔄 Refresh Logs"):
    st.rerun()

try:
    df = load_data()

    if df.empty:
        st.info("No attack attempts logged yet. Run a test attack to see data here!")
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Attack Attempts", len(df))
        col2.metric("Unique Attacker IPs", df["ip_address"].nunique())
        col3.metric("Unique Passwords Tried", df["password"].nunique())

        st.subheader("Top Guessed Passwords")
        st.bar_chart(df["password"].value_counts().head(10))

        st.subheader("Recent Intrusion Logs")
        st.dataframe(df, use_container_width=True)
except Exception as e:
    st.warning("Run `python database.py` or `python honeypot.py` first to create the database.")
