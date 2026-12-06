# StockPulse: End-to-End Data Engineering Pipeline 📈

**🔴 [Click here to view the Live Dashboard](https://stockpulse-data-engineering.streamlit.app/)**

A modular data pipeline that fetches daily stock prices for AAPL and MSFT from Alpha Vantage, cleans them, computes technical indicators, loads them into SQLite and visualises them in an interactive dashboard.

## 🏗️ Architecture & Medallion-Style Design

1. **Extraction:** Python requests fetches daily prices from Alpha Vantage.
2. **Bronze:** Fetched prices are saved to `data/raw.csv`.
3. **Silver:** pandas fixes types, removes bad rows and duplicates, and writes `data/clean.csv`.
4. **Gold:** pandas validates prices, computes price changes, returns, moving averages, volatility and RSI, and writes `data/transformed.csv`.
5. **Loading:** Data is upserted into SQLite, so reloading does not create duplicate rows.
6. **Orchestration:** An Apache Airflow DAG defines the daily task sequence.
7. **Presentation:** A Streamlit dashboard shows candlestick, volume and RSI charts.

## 🛠️ Tech Stack

* **Language:** Python 3
* **Data Processing:** pandas
* **Data Source:** Alpha Vantage API
* **Database:** SQLite (composite primary key and UPSERT)
* **Orchestration:** Apache Airflow
* **Visualisation:** Streamlit, Plotly

## ✨ Dashboard Features

* Stock and date range filters
* Candlestick chart with 5-day and 10-day moving averages
* Volume and RSI panels
* Summary metrics, data table and CSV download

## 📂 Project Structure

```text
stockpulse-data-engineering/
├── .github/workflows/
│   └── update_data.yml        # GitHub Actions: daily automated pipeline run
├── airflow/dag.py             # Airflow DAG
├── dashboard/app.py           # Streamlit dashboard
├── data/                      # Raw, clean and transformed CSVs
├── database/
│   ├── create_tables.sql      # Table and index definitions
│   ├── load_data.py           # UPSERT into SQLite
│   └── query_data.py          # Example SQL queries
├── ingestion/fetch_data.py    # API ingestion
├── processing/
│   ├── clean_data.py          # Cleaning
│   └── transform_data.py      # Validation and indicators
├── stock_data.db              # Database used by the dashboard
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## ⚙️ Installation & Setup

```bash
git clone https://github.com/srashta011/stockpulse-data-engineering.git
cd stockpulse-data-engineering
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
```

To fetch new data, create a `.env` file with your Alpha Vantage key:

```text
ALPHAVANTAGE_API_KEY=your_key_here
```

## 🎯 How to Run

```bash
python ingestion/fetch_data.py       # 1. Fetch (Bronze)
python processing/clean_data.py      # 2. Clean (Silver)
python processing/transform_data.py  # 3. Transform (Gold)
python database/load_data.py         # 4. Load into SQLite
python database/query_data.py        # 5. Example queries
streamlit run dashboard/app.py       # 6. Dashboard
```

Airflow is not included in `requirements.txt` and must be installed and configured separately to use the DAG.

## 🚀 Future Improvements

* Add more stock symbols and keep raw data history
* Add automated tests
* Test and deploy scheduled Airflow runs

## 📄 License

This project is licensed under the MIT License.
