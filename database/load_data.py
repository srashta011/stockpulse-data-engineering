import pandas as pd
import sqlite3
import os

print("Starting database load...")

file_path = "data/transformed.csv"

# Check file
if not os.path.exists(file_path):
    print("Error: transformed.csv not found")
    exit()

print("File found")

# Load CSV
df = pd.read_csv(file_path)
print("Data loaded. Rows:", len(df))

# Connect to database
conn = sqlite3.connect("stock_data.db")
print("Database connected")

# Store data
df.to_sql("stock_prices", conn, if_exists="replace", index=False)
print("Data inserted into table")

# Read back data
result = pd.read_sql("SELECT * FROM stock_prices LIMIT 5", conn)

print("Sample data:")
print(result)

conn.close()
print("Done")