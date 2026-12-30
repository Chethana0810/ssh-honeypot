import sqlite3
import random
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Honeypot Threat Dashboard", layout="wide")
st.title("🛡️ Live Honeypot Attack Dashboard")
st.write("Monitoring decoy login attempts on `127.0.0.1:2222` (plus interactive demo mode for cloud preview)")

DB_NAME = "honeypot.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            ip_address TEXT,
            username TEXT,
            password TEXT
        )
    ''')
    conn.commit()
    conn.close()

def simulate_attack():
    sample_ips = ["192.168.1.45", "10.0.0.12", "185.220.101.4", "172.16.0.8", "127.0.0.1"]
    sample_users = ["admin", "root", "user", "ubuntu", "test"]
    sample_passwords = ["123456", "password", "admin123", "qwerty", "root", "toor", "letmein"]
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        "INSERT INTO logs (timestamp, ip_address, username, password) VALUES (?, ?, ?, ?)",
        (now, random.choice(sample_ips), random.choice(sample_users), random.choice(sample_passwords))
    )
    conn.commit()
    conn.close()

def load_data():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM logs ORDER BY id DESC", conn)
    conn.close()
    return df

init_db()

col_btn1, col_btn2 = st.columns([1, 4])
with col_btn1:
    if st.button("🔄 Refresh Logs"):
        st.rerun()
with col_btn2:
    if st.button("🚨 Simulate Attack (Demo)"):
        simulate_attack()
        st.rerun()

df = load_data()

if df.empty:
    st.info("No attack attempts logged yet. Click **Simulate Attack (Demo)** above or run a local attack on port 2222!")
else:
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Attack Attempts", len(df))
    col2.metric("Unique Attacker IPs", df["ip_address"].nunique())
    col3.metric("Unique Passwords Tried", df["password"].nunique())

    st.subheader("Top Guessed Passwords")
    st.bar_chart(df["password"].value_counts().head(10))

    st.subheader("Recent Intrusion Logs")
    st.dataframe(df, use_container_width=True)
