# StockPulse: End-to-End Data Engineering Pipeline
**Industry-Level SAP Simulation Project**

## 📌 Project Overview
This project demonstrates a full Medallion Architecture pipeline, simulating the extraction of SAP S/4HANA business data (using Stock APIs as a proxy) into a Cloud-ready SQL Lakehouse.

## 🏗️ Architecture
1. **Extraction:** Python requests (OData simulation)
2. **Landing Zone (Bronze):** Raw CSV storage
3. **Processing (Silver):** Pandas cleaning and duplicate removal
4. **Analytics Layer (Gold):** SQL transformations and feature engineering
5. **Orchestration:** Conceptual Airflow DAGs
6. **Presentation:** Streamlit Interactive Dashboard

## 🛠️ Mapping to 30 Task Assignments
- **Tasks 1-2 (System):** Implemented Linux-based directory structure and API protocols.
- **Tasks 3-5 (Python):** Large-scale data manipulation using NumPy/Pandas.
- **Tasks 6-9 (SQL):** Star-schema design in SQLite with Window functions.
- **Tasks 14-17 (Big Data):** Designed for PySpark scalability (see `processing/spark_processor.py`).
- **Tasks 22-23 (Orchestration):** Airflow DAG logic implemented in `airflow/dag.py`.
- **Task 30 (Final):** Fully integrated pipeline from Ingestion to Dashboard.