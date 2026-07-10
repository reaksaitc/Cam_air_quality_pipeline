import requests
import json
from datetime import datetime

# 5 Cambodian cities with their coordinates
CITIES = {
    "Phnom Penh": {"lat": 11.5564, "lon": 104.9282},
    "Siem Reap": {"lat": 13.3671, "lon": 103.8448},
    "Battambang": {"lat": 13.0957, "lon": 103.2022},
    "Kampot": {"lat": 10.6104, "lon": 104.1817},
    "Sihanoukville": {"lat": 10.6253, "lon": 103.5222},
}

BASE_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

def fetch_city_data(city_name, lat, lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "pm10,pm2_5,carbon_monoxide,nitrogen_monoxide,sulphur_dioxide,ozone",
        "timezone": "auto"
    }
    response = requests.get(BASE_URL, params=params)
    response.raise_for_status()  # throws an error if the request failed
    return response.json()

def flatten_city_data(city_name, raw_json):
    hourly = raw_json["hourly"]
    times = hourly["time"]
    rows = []
    for i in range(len(times)):
        row = {
            "city": city_name,
            "timestamp": times[i],
            "pm10": hourly["pm10"][i],
            "pm2_5": hourly["pm2_5"][i],
            "carbon_monoxide": hourly["carbon_monoxide"][i],
            "nitrogen_monoxide": hourly["nitrogen_monoxide"][i],
            "sulphur_dioxide": hourly["sulphur_dioxide"][i],
            "ozone": hourly["ozone"][i],
        }
        rows.append(row)
    return rows

def main():
    all_rows = []
    for city_name, coords in CITIES.items():
        print(f"Fetching data for {city_name}...")
        raw_json = fetch_city_data(city_name, coords["lat"], coords["lon"])
        rows = flatten_city_data(city_name, raw_json)
        all_rows.extend(rows)
        print(f"  -> {len(rows)} hourly records")

    # Save raw combined data to a JSON file for now
    output_path = "data/raw_air_quality.json"
    with open(output_path, "w") as f:
        json.dump(all_rows, f, indent=2)

    print(f"\nDone. Saved {len(all_rows)} total records to {output_path}")

if __name__ == "__main__":
    main()