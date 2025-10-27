import streamlit as st
import sqlite3
import pandas as pd
import json

st.set_page_config(page_title="API Anomaly Dashboard", layout="wide")
st.title("📊 API Access Anomaly Dashboard")

# Connect to SQLite DB
conn = sqlite3.connect("database/anomaly_logs.db")
df = pd.read_sql_query("SELECT * FROM api_logs ORDER BY id DESC", conn)

# Convert log_data JSON column to DataFrame columns
logs = pd.json_normalize(df["log_data"].apply(json.loads))
df = pd.concat([df.drop(columns=["log_data"]), logs], axis=1)

# Filters
st.sidebar.header("Filters")
prediction_filter = st.sidebar.selectbox("Prediction", ["All", "Normal", "Anomalous"])
if prediction_filter != "All":
    df = df[df["prediction"] == prediction_filter]

# Show data
st.dataframe(df)

# Metrics
total = len(df)
anomalous = len(df[df["prediction"] == "Anomalous"])
st.metric("Total Logs", total)
st.metric("Anomalies Detected", anomalous)
