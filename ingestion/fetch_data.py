"""Ingestion step: pulls daily prices from Alpha Vantage into data/raw.csv."""
import logging
import os
import time
from pathlib import Path

import pandas as pd
import requests

try:  # optional: lets you keep the key in a .env file
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "data" / "raw.csv"

API_URL = "https://www.alphavantage.co/query"
SYMBOLS = ["AAPL", "MSFT"]   # free tier: 25 requests/day, so keep this list short
PAUSE_SECONDS = 15           # free tier: 5 requests/minute

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("ingest")


def get_api_key() -> str:
    key = os.environ.get("ALPHAVANTAGE_API_KEY")
    if not key:
        raise RuntimeError("Set the ALPHAVANTAGE_API_KEY environment variable (or put it in .env).")
    return key


def fetch_symbol(symbol: str, api_key: str) -> pd.DataFrame:
    params = {"function": "TIME_SERIES_DAILY", "symbol": symbol,
              "outputsize": "compact", "apikey": api_key}  # compact = last ~100 trading days
    resp = requests.get(API_URL, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    # Alpha Vantage returns HTTP 200 even for errors; the message hides in these keys
    for key in ("Error Message", "Note", "Information"):
        if key in data:
            raise RuntimeError(f"{symbol}: {data[key]}")

    series = data.get("Time Series (Daily)")
    if not series:
        raise RuntimeError(f"{symbol}: unexpected response {list(data)}")
    return parse_series(symbol, series)


def parse_series(symbol: str, series: dict) -> pd.DataFrame:
    rows = [
        {
            "symbol": symbol,
            "date": date,
            "open": float(v["1. open"]),
            "high": float(v["2. high"]),
            "low": float(v["3. low"]),
            "close": float(v["4. close"]),
            "volume": int(v["5. volume"]),
        }
        for date, v in series.items()
    ]
    return pd.DataFrame(rows)


def main() -> None:
    api_key = get_api_key()
    frames = []
    for i, symbol in enumerate(SYMBOLS):
        if i:
            time.sleep(PAUSE_SECONDS)
        try:
            frames.append(fetch_symbol(symbol, api_key))
            log.info("Fetched %s", symbol)
        except (RuntimeError, requests.RequestException) as exc:
            log.error("Skipping %s: %s", symbol, exc)
    if not frames:
        raise SystemExit("No data fetched. Check your key and daily limit.")
    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    pd.concat(frames, ignore_index=True).to_csv(OUTPUT_PATH, index=False)
    log.info("Saved %s", OUTPUT_PATH)


if __name__ == "__main__":
    main()
