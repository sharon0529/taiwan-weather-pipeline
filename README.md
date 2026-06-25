# Taiwan Weather Forecast Pipeline 🌤️

自動化 ETL Pipeline，每日抓取台灣中央氣象署天氣預報資料，
經過清洗轉換後，載入 Google BigQuery 供後續分析使用。

## 專案架構

```
中央氣象署 API
      ↓ (Python + requests)
原始 JSON 資料
      ↓ (Python + pandas)
清洗後的結構化資料
      ↓ (Google Cloud BigQuery)
雲端資料倉儲
      ↑
Airflow DAG（每日自動排程）
```

## 使用技術

| 工具 | 用途 |
|------|------|
| Python | 資料抓取、清洗、轉換 |
| Apache Airflow | 排程自動化（Docker 部署） |
| Google BigQuery | 雲端資料倉儲 |
| pandas | 資料處理與轉換 |
| Docker | Airflow 環境容器化 |

## 資料來源

中央氣象署開放資料平台（opendata.cwa.gov.tw）
- 資料集：F-C0032-001（今明 36 小時天氣預報）
- 涵蓋範圍：台灣全部 22 縣市
- 更新頻率：每日自動抓取

## 資料欄位

| 欄位 | 說明 |
|------|------|
| 縣市 | 台灣各縣市名稱 |
| 時段開始 | 預報時段起始時間 |
| 時段結束 | 預報時段結束時間 |
| 天氣現象 | 天氣描述（晴、多雲、雨等） |
| 降雨機率 | 降雨機率（%） |
| 最低溫 | 預測最低氣溫（°C） |
| 最高溫 | 預測最高氣溫（°C） |
| 舒適度 | 體感舒適程度描述 |

## 專案檔案說明

```
taiwan-weather-pipeline/
├── fetch_weather.py       # 從氣象署 API 抓取原始資料
├── clean_weather.py       # 清洗資料、欄位轉換、資料驗證
├── load_to_bigquery.py    # 將清洗後資料寫入 BigQuery
├── dags/
│   └── weather_pipeline_dag.py  # Airflow DAG 排程設定
├── .gitignore             # 排除敏感資訊與暫存檔
└── README.md              # 專案說明文件
```

## Pipeline 流程

**Task 1 - fetch_weather**
- 呼叫中央氣象署 API 取得 36 小時天氣預報
- 處理 Python 3.14 SSL 憑證相容性問題
- 將原始 JSON 資料存檔備用

**Task 2 - clean_weather**
- 將三層巢狀 JSON 結構攤平成結構化表格
- Pivot 轉換：將各天氣要素合併為同一列
- 欄位中文化
- 資料品質驗證（縣市數量、缺值、溫度範圍）

**Task 3 - load_to_bigquery**
- 讀取清洗後的資料
- 以 WRITE_TRUNCATE 模式寫入 BigQuery
- 確保每日資料為最新版本

## 環境設定

### 必要條件
- Python 3.8+
- Docker Desktop
- Google Cloud SDK
- BigQuery 專案與資料集

### 安裝套件
```bash
pip install requests python-dotenv pandas google-cloud-bigquery pyarrow
```

### 環境變數設定
建立 `.env` 檔案：
```
CWA_API_KEY=你的中央氣象署授權碼
```

### 啟動 Airflow
```bash
docker-compose up -d
```

## BigQuery 資料集

- **專案**：peerless-fabric-488406-m5
- **資料集**：taiwan_weather
- **資料表**：weather_forecast