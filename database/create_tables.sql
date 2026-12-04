-- One row per stock per day. The primary key stops duplicates when the pipeline re-runs.
CREATE TABLE IF NOT EXISTS stock_prices (
    symbol            TEXT    NOT NULL,
    date              TEXT    NOT NULL,   -- ISO format: YYYY-MM-DD
    open              REAL    NOT NULL,
    high              REAL    NOT NULL,
    low               REAL    NOT NULL,
    close             REAL    NOT NULL,
    volume            INTEGER NOT NULL,
    price_change      REAL,
    price_change_pct  REAL,
    daily_return_pct  REAL,
    ma_5              REAL,
    ma_10             REAL,
    volatility_10     REAL,
    rsi_14            REAL,
    PRIMARY KEY (symbol, date)
);

CREATE INDEX IF NOT EXISTS idx_stock_prices_date ON stock_prices (date);