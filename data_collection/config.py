"""Shared settings for the AIEN4101 data collection scripts (Istanbul public transport and the weather)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW_IBB = RAW / "ibb"
RAW_WEATHER = RAW / "weather"
RAW_CALENDAR = RAW / "calendar"
INTERIM = ROOT / "data" / "interim"
REPORTS = ROOT / "reports"
for _p in (RAW_IBB, RAW_WEATHER, RAW_CALENDAR, INTERIM, REPORTS):
    _p.mkdir(parents=True, exist_ok=True)

# Study period from the proposal (first and last month, inclusive).
FIRST_MONTH = "2023-01"
LAST_MONTH = "2024-09"
START_DATE = "2023-01-01"
END_DATE = "2024-09-30"

# İBB Open Data Portal (CKAN)
CKAN_API = "https://data.ibb.gov.tr/api/3/action/"
IBB_DATASET = "hourly-public-transport-data-set"

# Columns of the 2023-2024 monthly files (checked on the portal's data dictionary, Dec 2026).
IBB_COLUMNS = [
    "transition_date", "transition_hour", "transport_type_id", "road_type", "line",
    "transfer_type", "number_of_passage", "number_of_passenger", "product_kind",
    "transaction_type_desc", "town", "line_name", "station_poi_desc_cd",
]
# Older files (2020-2022) have only the first 9 columns; they are outside our period.
IBB_REQUIRED = IBB_COLUMNS[:8]

# Open-Meteo Historical Weather API (free, no key, CC BY 4.0)
OPEN_METEO_URL = "https://archive-api.open-meteo.com/v1/archive"
WEATHER_VARS = [
    "temperature_2m", "apparent_temperature", "precipitation", "rain", "snowfall",
    "wind_speed_10m", "relative_humidity_2m", "weather_code",
]
# central: the point named in the proposal; the API returns the nearest grid cell
# (41.019 N, 29.016 E, cell centre on the Üsküdar shore of the Bosphorus).
# Two robustness checks in other grid cells:
#   check_asian    Kartal/Pendik  -> cell 40.949 N, 29.231 E
#   check_european Bakırköy       -> cell 41.019 N, 28.887 E
# Note: 40.99 N, 29.03 E (Kadıköy) and 41.07 N, 28.99 E (Mecidiyeköy) fall in the SAME
# grid cell as the central point, so they cannot serve as checks.
WEATHER_POINTS = {
    "central": (41.01, 28.98),
    "check_asian": (40.90, 29.19),
    "check_european": (40.98, 28.87),
}
TIMEZONE = "Europe/Istanbul"  # UTC+3 all year since 2016, no daylight saving time

USER_AGENT = "AIEN4101-student-project (Isik University; contact via course)"
