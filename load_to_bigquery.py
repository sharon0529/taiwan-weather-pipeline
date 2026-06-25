import pandas as pd
from google.cloud import bigquery

# GCP 設定
PROJECT_ID = "peerless-fabric-488406-m5"
DATASET_ID = "taiwan_weather"
TABLE_ID = "weather_forecast"
TABLE_FULL_ID = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"


def load_to_bigquery(csv_path="cleaned_weather.csv"):
    """讀取清洗後的 CSV，寫入 BigQuery"""

    # 讀取 CSV
    df = pd.read_csv(csv_path, encoding="utf-8-sig")
    print(f"讀取到 {len(df)} 列資料")
    print(f"欄位：{list(df.columns)}")

    # 建立 BigQuery 客戶端
    client = bigquery.Client(project=PROJECT_ID)

    # 設定寫入方式：WRITE_TRUNCATE = 每次覆蓋
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE",
        autodetect=True,
    )

    # 寫入 BigQuery
    print(f"\n開始寫入 {TABLE_FULL_ID}...")
    job = client.load_table_from_dataframe(df, TABLE_FULL_ID, job_config=job_config)
    job.result()

    # 確認寫入結果
    table = client.get_table(TABLE_FULL_ID)
    print(f"寫入成功！目前資料表共 {table.num_rows} 列")


if __name__ == "__main__":
    load_to_bigquery()