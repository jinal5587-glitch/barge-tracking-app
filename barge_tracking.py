import streamlit as st
import pandas as pd
import requests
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
            st.rerun()
        else:
            st.error("Wrong Password..Please try again..!!")
    st.stop()

st.set_page_config(page_title="Barge Tracking System", layout="wide")
st.title("🚢 Barge Fleet Tracking System")
st.write("Monitor real-time status, location and operations of your entire fleet.")

API_URL = "https://sheetdb.io/api/v1/s6yu4vyyfkyun"

def get_all_records():
    try:
        r = requests.get(API_URL)
        data = r.json()
        if not data:
            return pd.DataFrame(columns=["barge_name","status","current_location","updated_date"])
        return pd.DataFrame(data)
    except:
        return pd.DataFrame(columns=["barge_name","status","current_location","updated_date"])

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
            payload = {"data": [{"barge_name": barge_name, "status": status, "current_location": location, "updated_date": str(updated_date)}]}
            res = requests.post(API_URL, json=payload)
            if res.status_code in [200, 201]:
                st.success("Vessel status updated successfully.")
                st.rerun()
            else:
                st.error("Save nahi hua, fir try karo!")

# --- Table + Search ---
df = get_all_records()
st.subheader("Fleet search/filter")
search = st.text_input("Search Vessel", placeholder="Search by Barge Name or Location...")
status_filter = st.selectbox("Filter by Status", ["All", "Loading", "Sailing", "Unloading", "Idle", "Maintenance"])

if not df.empty:
    if search:
        df = df[df['barge_name'].astype(str).str.contains(search, case=False, na=False) | df['current_location'].astype(str).str.contains(search, case=False, na=False)]
    if status_filter != "All":
        df = df[df['status'] == status_filter]
    st.dataframe(df, use_container_width=True)
else:
    st.info("No records found. Please add a vessel status above.")

# --- Download ---
st.subheader("Download Report")
df2 = get_all_records()
if not df2.empty:
    st.download_button("Download Fleet Report as CSV", data=df2.to_csv(index=False), file_name="fleet_report.csv", mime="text/csv")
else:
    st.info("No data to download yet.")
