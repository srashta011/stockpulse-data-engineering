"""StockPulse Dashboard: Explore Stock Prices and Indicators Stored In stock_data.db."""
import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "stock_data.db"

st.set_page_config(page_title="StockPulse", page_icon="📈", layout="wide")


@st.cache_data(ttl=3600)
def load_data(db_path: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql("SELECT * FROM stock_prices ORDER BY symbol, date", conn)
    df["date"] = pd.to_datetime(df["date"])
    return df


def pick_date_range(min_d: date, max_d: date) -> tuple[date, date]:
    """Return (start, end). While the user is mid-selection, Streamlit hands back
    a single date, so we pause the app until both ends are chosen."""
    # Allow picking up to today, even if the newest data is older (weekends, holidays,
    # or a pipeline that hasn't run yet). Days with no data are handled by the empty check.
    upper = max(max_d, date.today())
    picked = st.sidebar.date_input(
        "Date range", (min_d, max_d), min_value=min_d, max_value=upper
    )
    if not isinstance(picked, (tuple, list)) or len(picked) != 2:
        st.info("Pick an end date to continue.")
        st.stop()
    return picked[0], picked[1]


def filter_by_date(df: pd.DataFrame, start: date, end: date) -> pd.DataFrame:
    return df[(df["date"].dt.date >= start) & (df["date"].dt.date <= end)]


def build_chart(df: pd.DataFrame, show_ma5: bool, show_ma10: bool) -> go.Figure:
    fig = make_subplots(
        rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.03,
        row_heights=[0.6, 0.2, 0.2],
    )
    fig.add_trace(go.Candlestick(
        x=df["date"], open=df["open"], high=df["high"], low=df["low"], close=df["close"],
        name="Price"), row=1, col=1)
    if show_ma5:
        fig.add_trace(go.Scatter(x=df["date"], y=df["ma_5"], name="MA 5", line=dict(width=1.5)), row=1, col=1)
    if show_ma10:
        fig.add_trace(go.Scatter(x=df["date"], y=df["ma_10"], name="MA 10", line=dict(width=1.5)), row=1, col=1)

    fig.add_trace(go.Bar(x=df["date"], y=df["volume"], name="Volume", marker_color="#8899aa"), row=2, col=1)

    fig.add_trace(go.Scatter(x=df["date"], y=df["rsi_14"], name="RSI 14", line=dict(width=1.5)), row=3, col=1)
    fig.add_hline(y=70, line_dash="dot", line_color="red", row=3, col=1)
    fig.add_hline(y=30, line_dash="dot", line_color="green", row=3, col=1)

    fig.update_yaxes(title_text="Price", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    fig.update_yaxes(title_text="RSI", range=[0, 100], row=3, col=1)
    fig.update_layout(height=750, xaxis_rangeslider_visible=False,
                      legend=dict(orientation="h", y=1.02), margin=dict(t=30, b=10))
    return fig


def show_metrics(df: pd.DataFrame) -> None:
    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest
    change = (latest["close"] / prev["close"] - 1) * 100 if prev["close"] else 0
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Latest close", f"{latest['close']:.2f}", f"{change:+.2f}%")
    c2.metric("Period high", f"{df['high'].max():.2f}")
    c3.metric("Period low", f"{df['low'].min():.2f}")
    c4.metric("Avg volume", f"{df['volume'].mean():,.0f}")
    rsi = latest["rsi_14"]
    c5.metric("RSI (14)", "n/a" if pd.isna(rsi) else f"{rsi:.1f}")


def main() -> None:
    st.title("📈 StockPulse")
    st.caption("A data engineering pipeline: source API → clean → transform → SQLite → Streamlit")

    if not DB_PATH.exists():
        st.error("No database found. Run the pipeline first (fetch, clean, transform, load).")
        st.stop()

    data = load_data(str(DB_PATH))
    if data.empty:
        st.warning("The database is empty. Run the pipeline to load some data.")
        st.stop()

    st.sidebar.header("Filters")
    symbol = st.sidebar.selectbox("Stock", sorted(data["symbol"].unique()))
    stock = data[data["symbol"] == symbol]

    min_d, max_d = stock["date"].min().date(), stock["date"].max().date()
    st.sidebar.caption(f"Data available: {min_d:%d %b %Y} to {max_d:%d %b %Y}")

    start, end = pick_date_range(min_d, max_d)
    show_ma5 = st.sidebar.checkbox("Show 5-day average", True)
    show_ma10 = st.sidebar.checkbox("Show 10-day average", True)

    view = filter_by_date(stock, start, end)
    if view.empty:
        st.warning("No data in that date range.")
        st.stop()

    st.subheader(f"{symbol}  ·  {view['date'].min():%d %b %Y} to {view['date'].max():%d %b %Y}")
    show_metrics(view)
    st.plotly_chart(build_chart(view, show_ma5, show_ma10), width="stretch")

    with st.expander("View data"):
        st.dataframe(view.sort_values("date", ascending=False), width="stretch", hide_index=True)
        st.download_button("Download CSV", view.to_csv(index=False), f"{symbol}_stockpulse.csv", "text/csv")


main()
