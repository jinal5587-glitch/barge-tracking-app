import streamlit as st
import sqlite3
from datetime import date

# --- Login ---
if "login" not in st.session_state:
    st.session_state.login = False

if not st.session_state.login:
    st.title("🔒 Barge Tracking - Login")
    password = st.text_input("Password Daalo", type="password")
    if st.button("Login"):
        if password == "Theme@123":
            st.session_state.login = True
            st.success("Welcome! 🎉")
            st.rerun()
        else:
            st.error("Wrong Password..Please try again..!!")
    st.stop()  # Yaha ruk jao, aage mat jao

DB_NAME = "tracking.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS barge_tracking (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            barge_name TEXT NOT NULL,
            status TEXT NOT NULL,
            current_location TEXT NOT NULL,
            updated_date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_record(barge_name, status, location, updated_date):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO barge_tracking (barge_name, status, current_location, updated_date) VALUES (?, ?, ?, ?)",
                   (barge_name, status, location, str(updated_date)))
    conn.commit()
    conn.close()

def get_all_records():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT barge_name, status, current_location, updated_date FROM barge_tracking ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

init_db()

st.set_page_config(page_title="Barge Tracking System", layout="wide")
st.title("🚢 Barge Fleet Tracking System")
st.write("Monitor real-time status, location and operations of your entire fleet.")

# --- Form ---
st.subheader("Update Vessel Status")
with st.form("tracking_form", clear_on_submit=True):
    barge_name = st.text_input("Vessel / Barge Name", placeholder="e.g. MV Bhadra")
    status = st.selectbox("Operational Status", ["Loading", "Sailing", "Unloading", "Idle", "Maintenance"])
    location = st.text_input("Current Port / Location", placeholder="e.g. KRIBHCO, Hazira")
    updated_date = st.date_input("Date", value=date.today())
    submit = st.form_submit_button("Update Status")
    if submit:
        if not barge_name or not location:
            st.warning("Please enter Barge Name and Location.")
        else:
            add_record(barge_name, status, location, updated_date)
            st.success("Vessel status updated successfully.")

# --- Table ---
st.subheader("Fleet Overview")
rows = get_all_records()
if rows:
    st.table(rows)
else:
    st.info("No records found. Please add a vessel status above.")


# --- Search & Filter ---
st.subheader("Fleet Overview")

search = st.text_input("Search Vessel", placeholder="Search by Barge Name or Location...")
status_filter = st.selectbox("Filter by Status", ["All", "Loading", "Sailing", "Unloading", "Idle", "Maintenance"])

rows = get_all_records()

# Search lagao
if search:
    rows = [r for r in rows if search.lower() in r[0].lower() or search.lower() in r[2].lower()]

# Status Filter lagao
if status_filter != "All":
    rows = [r for r in rows if r[1] == status_filter]

if rows:
    st.table(rows)
else:
    st.info("No records found for selected filters.")   

# --- Download Report ---
st.subheader("Download Report")

rows = get_all_records()

if rows:
    csv_text = "Barge Name,Status,Location,Date\n"
    for r in rows:
        csv_text += f"{r[0]},{r[1]},{r[2]},{r[3]}\n"

    st.download_button(
        label="Download Fleet Report as CSV",
        data=csv_text,
        file_name="fleet_report.csv",
        mime="text/csv"
    )
else:
    st.info("No data to download yet.")    