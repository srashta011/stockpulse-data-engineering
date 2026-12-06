"""Ingestion step: pulls daily prices from Yahoo Finance (yfinance) into data/raw.csv."""
import logging
from pathlib import Path

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "data" / "raw.csv"

SYMBOLS = ["AAPL", "MSFT"]   
HISTORY_PERIOD = "1y"       

COLUMNS = ["symbol", "date", "open", "high", "low", "close", "volume"]

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("ingest")


def fetch_symbol(symbol: str) -> pd.DataFrame:
    """Download daily OHLCV for one symbol and return it in the raw.csv shape."""
    
    history = yf.Ticker(symbol).history(period=HISTORY_PERIOD, interval="1d", auto_adjust=False)
    if history.empty:
        raise RuntimeError(f"{symbol}: Yahoo Finance returned no rows")
    return parse_history(symbol, history)


def parse_history(symbol: str, history: pd.DataFrame) -> pd.DataFrame:
    df = history.reset_index()
    df["date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None).dt.strftime("%Y-%m-%d")
    df = df.rename(columns={"Open": "open", "High": "high", "Low": "low",
                            "Close": "close", "Volume": "volume"})
    df["symbol"] = symbol
    df["volume"] = df["volume"].astype("int64")
    return df[COLUMNS]


def main() -> None:
    frames = []
    for symbol in SYMBOLS:
        try:
            frames.append(fetch_symbol(symbol))
            log.info("Fetched %s", symbol)
        except Exception as exc:  
            log.error("Skipping %s: %s", symbol, exc)
    if not frames:
        raise SystemExit("No data fetched. Check your internet connection and the ticker symbols.")
    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    result = pd.concat(frames, ignore_index=True).sort_values(["symbol", "date"])
    result.to_csv(OUTPUT_PATH, index=False)
    log.info("Saved %s (latest date: %s)", OUTPUT_PATH, result["date"].max())


if __name__ == "__main__":
    main()
