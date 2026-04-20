import sqlite3
import pandas as pd

# Connect to database
conn = sqlite3.connect("stock_data.db")

print("Connected to database")

# 1. Show latest 5 records
print("\nLatest 5 records:")
query1 = "SELECT * FROM stock_prices ORDER BY date DESC LIMIT 5"
df1 = pd.read_sql(query1, conn)
print(df1)

# 2. Average closing price
print("\nAverage closing price:")
query2 = "SELECT AVG(close) as avg_close FROM stock_prices"
df2 = pd.read_sql(query2, conn)
print(df2)

# 3. Highest price
print("\nHighest price:")
query3 = "SELECT MAX(high) as highest_price FROM stock_prices"
df3 = pd.read_sql(query3, conn)
print(df3)

# 4. Days where price increased
print("\nDays where price increased:")
query4 = """
SELECT date, open, close
FROM stock_prices
WHERE close > open
LIMIT 5
"""
df4 = pd.read_sql(query4, conn)
print(df4)

conn.close()
print("\nDone")