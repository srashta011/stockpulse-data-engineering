# StockPulse: End-to-End Data Engineering Pipeline 📈

**🔴 [Click here to view the Live Dashboard](https://stockpulse-data-engineering.streamlit.app/)**


A modular, scalable data pipeline designed to ingest, clean, and process large-scale stock market datasets. The system automates data preprocessing, builds optimized database structures, and provides interactive visualization for analytical insights.

## 🏗️ Architecture & Medallion Design

This project demonstrates a full **Medallion Architecture** pipeline, moving data from raw ingestion to a cloud-ready SQL database.

1.  **Extraction:** Python requests to fetch live market data.
2.  **Landing Zone (Bronze):** Raw CSV storage.
3.  **Processing (Silver):** Pandas cleaning, type casting, and duplicate removal.
4.  **Analytics Layer (Gold):** SQL transformations and feature engineering (RSI, Moving Averages).
5.  **Orchestration:** Apache Airflow DAGs for pipeline scheduling.
6.  **Presentation:** Streamlit Interactive Dashboard.

## 🛠️ Tech Stack

*   **Language:** Python 3.x
*   **Data Processing:** Pandas, NumPy
*   **Database:** SQLite (Star Schema design with UPSERT logic)
*   **Big Data (Scalability):** PySpark
*   **Orchestration:** Apache Airflow
*   **Frontend:** Streamlit

## 📂 Project Structure

```text
stockpulse-data-engineering/
├── airflow/                # Airflow DAG logic (dag.py)
├── dashboard/              # Streamlit interactive dashboard
├── data/                   # Landing zone (Raw/Bronze/Silver/Gold CSVs)
├── database/               # SQL schema and load scripts
│   ├── create_tables.sql   # Star schema definitions
│   ├── load_data.py        # Upsert logic (SQLite)
│   └── query_data.py       # Analytical SQL queries
├── ingestion/              # API fetching logic (fetch_data.py)
├── processing/             # Silver & Gold layer processing logic
│   ├── clean_data.py       # Data cleaning & validation
│   ├── transform_data.py   # Feature engineering (RSI, Moving Averages)
│   └── spark_processor.py  # PySpark scalability design
├── requirements.txt        # Project dependencies
├── .gitignore              # Ignored files (data, .db, env)
└── README.md               # Documentation
⚙️ Installation & Setup
1. Clone the repository
bash
git clone https://github.com/srashta011/stockpulse-data-engineering.git
cd stockpulse-data-engineering
2. Create a virtual environment
bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
3. Install dependencies
bash
pip install -r requirements.txt
🎯 How to Run the Pipeline
Step 1: Ingest Data (Bronze Layer)
Fetch raw stock data from the API and store it in the data/ folder.

bash
python ingestion/fetch_data.py
Step 2: Clean Data (Silver Layer)
Fix data types, remove bad rows, and handle duplicates to create clean.csv.

bash
python processing/clean_data.py
Step 3: Transform Data (Gold Layer)
Add technical indicators (Moving Averages, RSI, Volatility) and create transformed.csv.

bash
python processing/transform_data.py
Step 4: Load to Database (Data Warehouse)
Load the transformed data into the SQLite database using UPSERT logic (safe to re-run without creating duplicates).

bash
python database/load_data.py
Step 5: Run Analytical Queries
Execute SQL queries to extract insights directly from the database.

bash
python database/query_data.py
Step 6: Launch the Dashboard
Start the Streamlit app to visualize the insights.

bash
streamlit run dashboard/app.py
📄 License
This project is licensed under the MIT License.
