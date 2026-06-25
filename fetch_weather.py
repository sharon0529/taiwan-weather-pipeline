import os
import ssl
import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter

# 讀取 .env 檔案裡的環境變數
load_dotenv()

# 從環境變數取得 API Key
API_KEY = os.getenv("CWA_API_KEY")

# 中央氣象署 API 網址
URL = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001"


class RelaxedSSLAdapter(HTTPAdapter):
    """
    Python 3.13+ 對 SSL 憑證驗證變得更嚴格，
    部分政府網站的憑證沒有包含新規格要求的欄位（Subject/Authority Key Identifier），
    這裡稍微放寬驗證標準，讓連線可以正常進行。
    """
    def init_poolmanager(self, *args, **kwargs):
        ctx = ssl.create_default_context()
        ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT
        kwargs['ssl_context'] = ctx
        return super().init_poolmanager(*args, **kwargs)


def fetch_weather_data():
    """呼叫氣象署 API，取得今明 36 小時天氣預報資料"""
    params = {
        "Authorization": API_KEY
    }

    session = requests.Session()
    session.mount("https://", RelaxedSSLAdapter())

    response = session.get(URL, params=params)

    print("狀態碼:", response.status_code)

    if response.status_code == 200:
        data = response.json()
        print("API 呼叫成功！")
        return data
    else:
        print("API 呼叫失敗")
        return None


if __name__ == "__main__":
    data = fetch_weather_data()
    
    if data:
        # 印出第一筆地區資料，看看長相
        first_location = data["records"]["location"][0]
        print("\n第一筆地區名稱:", first_location["locationName"])
        
        # 把完整資料存成 JSON 檔案
        import json
        with open("raw_weather_data.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("已儲存至 raw_weather_data.json")