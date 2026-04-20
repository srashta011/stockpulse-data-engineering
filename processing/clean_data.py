import pandas as pd
import os

print("Loading raw data...")

file_path = "data/raw.csv"

if not os.path.exists(file_path):
    print("Raw file not found. Run ingestion first.")
    exit()

df = pd.read_csv(file_path)

print("Before cleaning:")
print(df.head())
print(df.isnull().sum())


df["date"] = pd.to_datetime(df["date"])

df = df.drop_duplicates()

df = df.sort_values(by="date")
df = df.reset_index(drop=True)
clean_path = "data/clean.csv"
df.to_csv(clean_path, index=False)

print("Cleaned data saved to data/clean.csv")