# Merge plan: İBB + weather + calendar on date and hour

Issue #5. Plan for joining the three sources into one hourly analysis table in the preprocessing milestone. Nothing is merged yet; this file fixes the rules before we write the code.

## 1. Inputs

| Source | File | Grain | Key |
|---|---|---|---|
| İBB boardings | `data/interim/ibb_hour_mode.csv` (from `02_aggregate_ibb.py`) | date × hour × mode × transfer type | `date`, `hour`, `road_type` |
| Weather, main | `data/raw/weather/weather_hourly_central.csv` | date × hour | `date`, `hour` |
| Weather, checks | `weather_hourly_check_asian.csv`, `weather_hourly_check_european.csv` | date × hour | `date`, `hour` |
| Calendar | `data/raw/calendar/calendar_daily.csv` | date | `date` |
| Special events | `data/raw/calendar/special_events.csv` | date | `date` |

## 2. Join rules

- **Key:** `date` (YYYY-MM-DD) + `hour` (integer 0–23). All sources are in local time, Europe/Istanbul (UTC+3 all year, no daylight saving time), so no time-zone conversion is needed. A check in the code asserts that every source has exactly one row per key.
- **Base table:** a complete grid of every date × hour × mode from 2023-01-01 00:00 to 2024-07-31 23:00 (578 days × 24 hours × 3 modes = 41,616 rows). İBB rows are summed over `transfer_type` and joined onto the grid. A grid cell without İBB rows gets **0 boardings**, not missing (night hours on the sea and rail modes can be truly zero); the number of such cells goes into the preprocessing log.
- **Weather:** left join of the central point on `date` + `hour`. The two check points are not features; they are only used to repeat the weather analysis as a robustness check.
- **Calendar:** daily table, left join on `date` (every hour of a day gets the day's flags). The half-day holiday is turned into an hourly flag: true only from 13:00 on that day.
- **Special events:** left join on `date`; one column `event_type` (free_transport, election, earthquake, empty otherwise). The 9 September 2024 free-transport day is outside the modelling period.
- **City-wide table:** the same table summed over the three modes (13,872 rows), for RQ3 at city level.
- After every join the code checks: row count unchanged, no duplicate keys, number of missing values per column. The results go into the preprocessing log.

## 3. Period

- **Modelling period:** 1 January 2023 – 31 July 2024 (13,872 hours), all complete.
- **Kept out of modelling:** August–September 2024, because 47 of 61 days have data in only 1–4 hours (collection report, Section 4). The 14 complete days may be used only as an extra descriptive check.
- **Train / test:** train 2023, test January–July 2024.
- **Lag feature:** the first 7 days of 2023 have no value one week earlier, so modelling rows start on 8 January 2023 (lag rows are not filled in).

## 4. Features added during the merge

| Feature | Rule |
|---|---|
| `hour`, `weekday`, `month`, `is_weekend` | from `date` and `hour` |
| `public_holiday`, `bridge_day`, `school_holiday` | from `calendar_daily.csv` |
| `half_day_holiday_pm` | half-day holiday and hour ≥ 13 |
| `free_transport`, `election` | from `special_events.csv` |
| `rainy_hour` | `precipitation` ≥ 0.1 mm in that hour (central point) |
| `weather_group` | `weather_code` grouped: clear/cloudy 0–3, drizzle 51–55, rain 61–65, snow 71–75 |
| `temperature_2m`, `apparent_temperature`, `wind_speed_10m`, `relative_humidity_2m`, `snowfall` | central point, unchanged |
| `lag_168h` | boardings in the same hour and mode one week earlier |
| `trend` | days since 1 January 2023 |
| `mode` | `road_type` mapped: OTOYOL → road, RAYLI → rail, DENİZ → sea (dotted İ, exactly as in the files) |

## 5. Open points

- **Exact duplicate rows (#4):** `ibb_hour_mode.csv` currently includes them. If we decide to drop them, the aggregated table has to be rebuilt from the raw files without the extra copies **before** this merge; the merge rules above stay the same.
- **University terms** are not in the calendar (collection report, Section 7); a university-term flag can be added later as one more daily column.

## 6. Output

- `data/processed/hourly_mode.csv`: one row per date × hour × mode (modelling period)
- `data/processed/hourly_city.csv`: one row per date × hour, summed over modes
- Every decision and its row counts go into `docs/preprocessing_log.md` (#6).
