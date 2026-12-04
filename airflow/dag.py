from datetime import datetime
from pathlib import Path

from airflow import DAG
try:  # Airflow 3
    from airflow.providers.standard.operators.bash import BashOperator
except ImportError:  # Airflow 2
    from airflow.operators.bash import BashOperator

PROJECT_DIR = str(Path(__file__).resolve().parents[1])

with DAG(
    dag_id="stockpulse_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
) as dag:

    def step(task_id, script):
        return BashOperator(task_id=task_id, bash_command=f"python {script}", cwd=PROJECT_DIR)

    fetch = step("fetch_stock_data", "ingestion/fetch_data.py")
    clean = step("clean_raw_csv", "processing/clean_data.py")
    transform = step("transform_metrics", "processing/transform_data.py")
    load = step("load_to_sqlite", "database/load_data.py")

    fetch >> clean >> transform >> load