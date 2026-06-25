import json
import pandas as pd


def load_raw_data(filepath="raw_weather_data.json"):
    """讀取原始 JSON 資料"""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data


def flatten_weather_data(data):
    """
    把巢狀的天氣資料攤平成一筆一筆的紀錄
    每筆紀錄代表：某縣市、某要素、某時段的數值
    """
    records = []

    locations = data["records"]["location"]

    for loc in locations:
        location_name = loc["locationName"]

        for element in loc["weatherElement"]:
            element_name = element["elementName"]

            for time_slot in element["time"]:
                record = {
                    "location_name": location_name,
                    "element_name": element_name,
                    "start_time": time_slot["startTime"],
                    "end_time": time_slot["endTime"],
                    "value": time_slot["parameter"]["parameterName"]
                }
                records.append(record)

    return records


def run_clean_pipeline(input_path="raw_weather_data.json", output_path="cleaned_weather.csv"):
    """完整的清洗流程，可被外部呼叫（例如 Airflow DAG）"""
    data = load_raw_data(input_path)
    records = flatten_weather_data(data)

    df = pd.DataFrame(records)
    df_pivot = df.pivot_table(
        index=["location_name", "start_time", "end_time"],
        columns="element_name",
        values="value",
        aggfunc="first"
    ).reset_index()

    # 把英文代碼欄位名稱，改成中文方便閱讀
    column_rename_map = {
        "location_name": "縣市",
        "start_time": "時段開始",
        "end_time": "時段結束",
        "Wx": "天氣現象",
        "PoP": "降雨機率",
        "MinT": "最低溫",
        "MaxT": "最高溫",
        "CI": "舒適度"
    }
    df_pivot = df_pivot.rename(columns=column_rename_map)

    # === 資料驗證 ===
    print("\n=== 資料驗證 ===")

    unique_locations = df_pivot["縣市"].nunique()
    print(f"縣市數量: {unique_locations} (預期: 22)")
    if unique_locations != 22:
        print("⚠️ 警告：縣市數量不符合預期！")

    missing_count = df_pivot.isnull().sum().sum()
    print(f"缺值總數: {missing_count}")
    if missing_count > 0:
        print("⚠️ 警告：發現缺值！")

    df_pivot["最高溫"] = pd.to_numeric(df_pivot["最高溫"], errors="coerce")
    df_pivot["最低溫"] = pd.to_numeric(df_pivot["最低溫"], errors="coerce")

    temp_out_of_range = df_pivot[
        (df_pivot["最高溫"] < -5) | (df_pivot["最高溫"] > 45) |
        (df_pivot["最低溫"] < -5) | (df_pivot["最低溫"] > 45)
    ]
    if len(temp_out_of_range) > 0:
        print("⚠️ 警告：發現異常溫度數值！")
    else:
        print("溫度數值範圍正常 ✓")

    # 存檔
    df_pivot.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"\n已儲存至 {output_path}")

    return df_pivot


if __name__ == "__main__":
    run_clean_pipeline()