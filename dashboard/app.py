import streamlit as st
import pandas as pd
import sqlite3

st.title("Stock Market Dashboard")

# Connect to database
conn = sqlite3.connect("stock_data.db")

# Load data
df = pd.read_sql("SELECT * FROM stock_prices", conn)

# Convert date
df["date"] = pd.to_datetime(df["date"])

# Sort data
df = df.sort_values(by="date")

# Show raw data
st.subheader("Raw Data")
st.dataframe(df.tail(10))

# Line chart (closing price)
st.subheader("Closing Price Trend")
st.line_chart(df.set_index("date")["close"])

# Volume chart
st.subheader("Volume")
st.bar_chart(df.set_index("date")["volume"])

# Metrics
st.subheader("Key Metrics")

col1, col2 = st.columns(2)

with col1:
    st.metric("Average Close Price", round(df["close"].mean(), 2))

with col2:
    st.metric("Highest Price", df["high"].max())

conn.close()