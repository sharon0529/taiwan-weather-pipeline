import sys
import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

PROJECT_PATH = os.path.join(os.path.dirname(__file__), "taiwan-weather-pipeline")
sys.path.insert(0, PROJECT_PATH)

from fetch_weather import fetch_weather_data
from clean_weather import run_clean_pipeline
from load_to_bigquery import load_to_bigquery

import json


def task_fetch_weather():
    data = fetch_weather_data()
    if data:
        filepath = os.path.join(PROJECT_PATH, "raw_weather_data.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"已儲存至 {filepath}")
    else:
        raise Exception("API 呼叫失敗，無法取得天氣資料")


def task_clean_weather():
    input_path = os.path.join(PROJECT_PATH, "raw_weather_data.json")
    output_path = os.path.join(PROJECT_PATH, "cleaned_weather.csv")
    run_clean_pipeline(input_path=input_path, output_path=output_path)


def task_load_to_bigquery():
    csv_path = os.path.join(PROJECT_PATH, "cleaned_weather.csv")
    load_to_bigquery(csv_path=csv_path)


default_args = {
    "owner": "sharon",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="taiwan_weather_pipeline",
    default_args=default_args,
    description="抓取並清洗台灣氣象署天氣預報資料，寫入 BigQuery",
    schedule_interval="@daily",
    start_date=datetime(2026, 6, 21),
    catchup=False,
    tags=["weather", "portfolio"],
) as dag:

    fetch_task = PythonOperator(
        task_id="fetch_weather",
        python_callable=task_fetch_weather,
    )

    clean_task = PythonOperator(
        task_id="clean_weather",
        python_callable=task_clean_weather,
    )

    load_task = PythonOperator(
        task_id="load_to_bigquery",
        python_callable=task_load_to_bigquery,
    )

    fetch_task >> clean_task >> load_task