"""Download hourly historical weather for Istanbul from the Open-Meteo archive API.

* One request per month and point (21 months x 3 points = 63 small requests, 1.5 s apart).
  Months already downloaded are skipped, so a re-run only fetches what is missing.
* Every API answer is saved unchanged as JSON in data/raw/weather/<point>/<YYYY-MM>.json.
* The months are combined into data/raw/weather/weather_hourly_<point>.csv (local time,
  Europe/Istanbul = UTC+3 all year, so there are no daylight-saving gaps or duplicate hours).
* Writes data/raw/weather/weather_manifest.csv with the grid cell the API actually used.

Usage: python data_collection/03_download_weather.py
"""
import calendar
import json
import time

import pandas as pd
import requests

from config import (END_DATE, OPEN_METEO_URL, RAW_WEATHER, START_DATE, TIMEZONE, USER_AGENT,
                    WEATHER_POINTS, WEATHER_VARS)


def months(start, end):
    p = pd.period_range(start[:7], end[:7], freq="M")
    for m in p:
        first = max(pd.Timestamp(start), m.start_time).date()
        last = min(pd.Timestamp(end), m.end_time).date()
        yield str(m), first.isoformat(), last.isoformat()


def fetch(lat, lon, first, last, retries=4):
    params = {"latitude": lat, "longitude": lon, "start_date": first, "end_date": last,
              "hourly": ",".join(WEATHER_VARS), "timezone": TIMEZONE}
    for attempt in range(1, retries + 1):
        r = requests.get(OPEN_METEO_URL, params=params, timeout=60, headers={"User-Agent": USER_AGENT})
        if r.status_code == 200:
            return r.json()
        print(f"    HTTP {r.status_code}: {r.text[:200]}; retry {attempt}")
        time.sleep(10 * attempt)
    r.raise_for_status()


def main():
    manifest = []
    for point, (lat, lon) in WEATHER_POINTS.items():
        folder = RAW_WEATHER / point
        folder.mkdir(exist_ok=True)
        frames = []
        for month, first, last in months(START_DATE, END_DATE):
            path = folder / f"{month}.json"
            if not path.exists():
                data = fetch(lat, lon, first, last)
                path.write_text(json.dumps(data), encoding="utf-8")
                time.sleep(1.5)
            data = json.loads(path.read_text(encoding="utf-8"))
            h = pd.DataFrame(data["hourly"])
            expected = (calendar.monthrange(int(month[:4]), int(month[5:]))[1]) * 24
            manifest.append({"point": point, "month": month, "requested_lat": lat, "requested_lon": lon,
                             "grid_lat": data["latitude"], "grid_lon": data["longitude"],
                             "elevation_m": data["elevation"], "timezone": data["timezone"],
                             "utc_offset_s": data["utc_offset_seconds"], "hours": len(h),
                             "expected_hours": expected,
                             "missing_values": int(h[WEATHER_VARS].isna().sum().sum()),
                             "file": path.relative_to(RAW_WEATHER).as_posix()})  # same on Windows and macOS
            frames.append(h)
        df = pd.concat(frames, ignore_index=True)
        df.insert(0, "date", df["time"].str[:10])
        df.insert(1, "hour", df["time"].str[11:13].astype(int))
        df.to_csv(RAW_WEATHER / f"weather_hourly_{point}.csv", index=False)
        units = data.get("hourly_units", {})
        print(f"{point}: {len(df)} hours, {df[WEATHER_VARS].isna().sum().sum()} missing values, "
              f"{df['time'].duplicated().sum()} duplicate hours; grid {data['latitude']}, {data['longitude']}; units {units}")
    pd.DataFrame(manifest).to_csv(RAW_WEATHER / "weather_manifest.csv", index=False)


if __name__ == "__main__":
    main()
