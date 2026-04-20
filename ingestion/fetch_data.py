import requests
import pandas as pd
import os

API_KEY = "YOUR_API_KEY"

SYMBOL = "AAPL"

url = "https://www.alphavantage.co/query"

params = {
    "function": "TIME_SERIES_DAILY",
    "symbol": SYMBOL,
    "apikey": API_KEY
}

print("Fetching stock data...")
response = requests.get(url, params=params)
data = response.json()

if "Time Series (Daily)" not in data:
    print("Error fetching data. Check API key or wait for API limit.")
    exit()

time_series = data["Time Series (Daily)"]
records = []

for date in time_series:
    values = time_series[date]

    record = {
        "date": date,
        "open": float(values["1. open"]),
        "high": float(values["2. high"]),
        "low": float(values["3. low"]),
        "close": float(values["4. close"]),
        "volume": int(values["5. volume"])
    }

    records.append(record)

df = pd.DataFrame(records)

if not os.path.exists("data"):
    os.makedirs("data")

df.to_csv("data/raw.csv", index=False)

print("Data saved to data/raw.csv")