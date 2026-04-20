import pandas as pd
import os

print(" Script started")

input_path = "data/raw.csv"

print(" Checking file:", input_path)

if not os.path.exists(input_path):
    print("raw.csv NOT FOUND")
    print(" Run ingestion first: python ingestion/fetch_data.py")
    exit()

print("File found, loading data...")

df = pd.read_csv(input_path)

print(" Rows loaded:", len(df))

print("Transforming data...")

df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date")

df["price_change"] = df["close"] - df["open"]
df["price_change_pct"] = (df["price_change"] / df["open"]) * 100
df["ma_5"] = df["close"].rolling(5).mean()
df["ma_10"] = df["close"].rolling(10).mean()

print("Transformation complete")

output_path = "data/transformed.csv"
df.to_csv(output_path, index=False)

print("Saved to:", output_path)