"""Load step: reads data/transformed.csv and upserts it into SQLite."""
import logging
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT / "data" / "transformed.csv"
DB_PATH = ROOT / "stock_data.db"
SCHEMA_PATH = Path(__file__).with_name("create_tables.sql")

TABLE = "stock_prices"
COLUMNS = [
    "symbol", "date", "open", "high", "low", "close", "volume",
    "price_change", "price_change_pct", "daily_return_pct",
    "ma_5", "ma_10", "volatility_10", "rsi_14",
]

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("load")


def read_transformed(path: Path = INPUT_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run processing/transform_data.py first.")
    df = pd.read_csv(path, parse_dates=["date"])
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    # SQLite wants None, not NaN, for empty cells
    return df[COLUMNS].astype(object).where(df[COLUMNS].notna(), None)


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_PATH.read_text())


def upsert(conn: sqlite3.Connection, df: pd.DataFrame) -> int:
    """Insert new rows; update existing (symbol, date) rows. Safe to re-run."""
    placeholders = ", ".join("?" for _ in COLUMNS)
    updates = ", ".join(f"{c}=excluded.{c}" for c in COLUMNS if c not in ("symbol", "date"))
    sql = (
        f"INSERT INTO {TABLE} ({', '.join(COLUMNS)}) VALUES ({placeholders}) "
        f"ON CONFLICT(symbol, date) DO UPDATE SET {updates}"
    )
    with conn:  # one transaction: all rows land, or none do
        conn.executemany(sql, df.itertuples(index=False, name=None))
    return len(df)


def main() -> None:
    df = read_transformed()
    with sqlite3.connect(DB_PATH) as conn:
        init_db(conn)
        n = upsert(conn, df)
        total = conn.execute(f"SELECT COUNT(*) FROM {TABLE}").fetchone()[0]
    log.info("Upserted %d rows. Table now holds %d rows.", n, total)


if __name__ == "__main__":
    main()