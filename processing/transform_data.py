"""Transform step: reads data/clean.csv, adds metrics, writes data/transformed.csv."""
import logging
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT / "data" / "clean.csv"
OUTPUT_PATH = ROOT / "data" / "transformed.csv"

DEFAULT_SYMBOL = "AAPL"  # used only if the input has no 'symbol' column
PRICE_COLS = ["open", "high", "low", "close"]
REQUIRED_COLS = ["date", *PRICE_COLS, "volume"]

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("transform")


def load_clean(path: Path = INPUT_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run processing/clean_data.py first.")
    df = pd.read_csv(path, parse_dates=["date"])
    missing = set(REQUIRED_COLS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    if "symbol" not in df.columns:
        df["symbol"] = DEFAULT_SYMBOL
    return df


def validate(df: pd.DataFrame) -> pd.DataFrame:
    """Drop rows that cannot be real prices, and report how many."""
    bad = (df[PRICE_COLS] <= 0).any(axis=1) | (df["high"] < df["low"]) | df[PRICE_COLS].isna().any(axis=1)
    if bad.any():
        log.warning("Dropping %d invalid rows", bad.sum())
    return df[~bad].drop_duplicates(subset=["symbol", "date"])


def rsi(close: pd.Series, window: int = 14) -> pd.Series:
    """Relative Strength Index (Wilder smoothing)."""
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / window, min_periods=window).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / window, min_periods=window).mean()
    return 100 - 100 / (1 + gain / loss)


def add_metrics(g: pd.DataFrame) -> pd.DataFrame:
    """Metrics for ONE symbol, so rolling windows never mix different stocks."""
    g = g.sort_values("date").copy()
    g["price_change"] = g["close"] - g["open"]
    g["price_change_pct"] = g["price_change"] / g["open"] * 100
    g["daily_return_pct"] = g["close"].pct_change() * 100
    g["ma_5"] = g["close"].rolling(5).mean()
    g["ma_10"] = g["close"].rolling(10).mean()
    g["volatility_10"] = g["daily_return_pct"].rolling(10).std()
    g["rsi_14"] = rsi(g["close"])
    return g


def transform(df: pd.DataFrame) -> pd.DataFrame:
    parts = [add_metrics(g) for _, g in df.groupby("symbol")]
    out = pd.concat(parts, ignore_index=True)
    float_cols = out.select_dtypes("float").columns
    out[float_cols] = out[float_cols].round(4)
    return out


def main() -> None:
    df = validate(load_clean())
    log.info("Loaded %d rows for %d symbol(s)", len(df), df["symbol"].nunique())
    out = transform(df)
    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    out.to_csv(OUTPUT_PATH, index=False)
    log.info("Saved %d rows to %s", len(out), OUTPUT_PATH)


if __name__ == "__main__":
    main()