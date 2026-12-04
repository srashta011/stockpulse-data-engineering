"""Clean step: reads data/raw.csv, fixes types, removes bad rows, writes data/clean.csv."""
import logging
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT / "data" / "raw.csv"
OUTPUT_PATH = ROOT / "data" / "clean.csv"

DEFAULT_SYMBOL = "AAPL"  # used only if the input has no 'symbol' column
NUMERIC_COLS = ["open", "high", "low", "close", "volume"]
REQUIRED_COLS = ["date", *NUMERIC_COLS]

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("clean")


def load_raw(path: Path = INPUT_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run ingestion/fetch_data.py first.")
    df = pd.read_csv(path)
    missing = set(REQUIRED_COLS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    if "symbol" not in df.columns:
        df["symbol"] = DEFAULT_SYMBOL
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.copy()
    df["symbol"] = df["symbol"].astype(str).str.strip().str.upper()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")  # junk text becomes NaN

    df = df.dropna(subset=["date", *NUMERIC_COLS])
    df = df.drop_duplicates(subset=["symbol", "date"], keep="last")
    df = df.sort_values(["symbol", "date"]).reset_index(drop=True)
    df["volume"] = df["volume"].astype("int64")

    log.info("Kept %d of %d rows", len(df), before)
    return df[["symbol", "date", *NUMERIC_COLS]]


def main() -> None:
    df = clean(load_raw())
    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    log.info("Saved %d rows to %s", len(df), OUTPUT_PATH)


if __name__ == "__main__":
    main()