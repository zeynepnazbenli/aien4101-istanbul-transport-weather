# Preprocessing log

Written by `notebooks/preprocessing.ipynb` (§4). Do not edit by hand: change the notebook and run it again.
Each row is one decision, in the order it is applied. "Where" is the notebook section that makes it.
Modelling period: 2023-01-01 to 2024-07-31.

## Decisions

|   # | Where   | What was found                                                                                                                                                                                                                                                   | What was done                                                                                                                                | Why                                                                                                                                                                                                           | Rows before → after   | Affected                                                         |
|----:|:--------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------|:-----------------------------------------------------------------|
|   1 | §1.2    | 316,817,377 raw rows in 21 files; the model target is boardings per hour and mode                                                                                                                                                                                | Raw rows summed per date, hour, road_type and transfer_type (data_collection/02_aggregate_ibb.py)                                            | Hourly totals per mode are what we model; line and station detail stays in the other tables of data/interim/                                                                                                  | 316,817,377 → 81,530  | 316,817,377 raw rows → 81,530 hourly rows; all raw rows included |
|   2 | §2.1    | 33,481,399 raw rows (10.6%) identical in all 13 columns; in April 2024 they add 1.4 % to daily boardings                                                                                                                                                         | Kept (counted in the hourly sums)                                                                                                            | Issue #4: they are separate partial records, not copies (keys repeat with different counts; rate falls from 22.3 % at 1 boarding to 0 % above 100; copies not adjacent)                                       | 81,530 → 81,530       | 0 rows removed                                                   |
|   3 | §2.2    | passengers counts a card again on every line; rows is a helper count                                                                                                                                                                                             | Dropped the columns passengers and rows                                                                                                      | The target is boardings (number_of_passage); summed passengers is not a count of people                                                                                                                       | 81,530 → 81,530       | 2 columns removed, 0 rows                                        |
|   4 | §2.3    | 3 road_type values: OTOYOL (28,502), DENİZ (26,813), RAYLI (26,215); the sea value is 'DENİZ' with a dotted capital İ                                                                                                                                            | Mapped exactly: OTOYOL → road, RAYLI → rail, DENİZ → sea; 0 values unmapped                                                                  | Readable labels; an inexact match ('DENZ') lost the sea mode in our first figure                                                                                                                              | 81,530 → 81,530       | 81,530 values relabelled, 0 rows removed                         |
|   5 | §2.4    | Each date, hour and mode has up to 2 rows: transfer_type Normal and Aktarma (transfer)                                                                                                                                                                           | Summed into one row per date, hour and mode: boardings (all) and transfer_boardings (Aktarma only)                                           | A transfer is also a boarding; one row per hour and mode is the unit of analysis                                                                                                                              | 81,530 → 41,950       | 39,580 rows merged, 0 boardings lost                             |
|   6 | §2.5    | 61 days after 2024-07-31 (Aug–Sep 2024); 47 of 61 have data in only 1–4 hours                                                                                                                                                                                    | Kept only 2023-01-01 to 2024-07-31                                                                                                           | A time-based test needs complete days (collection report, Sections 4 and 8)                                                                                                                                   | 41,950 → 40,814       | 1,136 rows removed (79,129,456 boardings, 2.0%)                  |
|   7 | §2.6    | 802 of 41,616 hour-mode cells have no record: rail 748, sea 54; 799 of them between 00:00 and 04:59, when metro and most ferries do not run; the others: 2023-11-19 05:00 sea, 2023-11-29 05:00 sea, 2023-11-29 10:00 sea                                        | Added the missing cells with 0 boardings                                                                                                     | No record means no tap-in: the service did not run. Night cells: metro and most ferries are closed; the daytime sea cells are on 19 and 29 Nov 2023, days with snow or heavy rain. A real 0, not missing data | 40,814 → 41,616       | 802 rows added with 0 boardings                                  |
|   8 | §2.7    | date and hour were stored as text in the raw files                                                                                                                                                                                                               | date → datetime, hour → integer 0–23, mode → category; checked: no negative boardings, hours 0–23                                            | Correct types for joins, sorting and models                                                                                                                                                                   | 41,616 → 41,616       | 0 rows removed; types only                                       |
|   9 | §2.8    | 16 days below 0.7 or above 1.3 × the median for their weekday; 16 of them fall on a holiday, half day, bridge day, special event, ≥ 20 mm of rain or snow                                                                                                        | Kept all; no values changed                                                                                                                  | These are the calendar and weather effects the project measures; they are explained by flags that go into the model                                                                                           | 41,616 → 41,616       | 0 rows removed                                                   |
|  10 | §2.9    | 15,336 hours, 0 missing values, 0 duplicate hours; temperature -2.9 to 38.7 °C, precipitation 0 to 14.0 mm/h: all plausible                                                                                                                                      | Kept 2023-01-01 to 2024-07-31; dropped the column time (same as date + hour)                                                                 | Same period as the İBB table; no value needed a fix                                                                                                                                                           | 15,336 → 13,872       | 1,464 rows removed                                               |
|  11 | §2.10   | 639 calendar days; note columns empty on ordinary days (2,626 empty cells in the modelling period)                                                                                                                                                               | Kept 2023-01-01 to 2024-07-31; filled empty note cells with ''                                                                               | An empty note means 'nothing to note', not an unknown value                                                                                                                                                   | 639 → 578             | 61 rows removed; 2,626 empty cells filled                        |
|  12 | §3.1    | İBB table 41,616 rows; weather 13,872 hours (central point), one row per date and hour                                                                                                                                                                           | Left join of the weather on date + hour; the Asian and European points are not joined                                                        | Merge plan §2: the central point gives the features; the check points are only for the robustness check                                                                                                       | 41,616 → 41,616       | 8 columns added, 0 missing values, 0 rows changed                |
|  13 | §3.1    | calendar 578 days, one row per date                                                                                                                                                                                                                              | Left join of the calendar on date                                                                                                            | Merge plan §2: daily flags apply to every hour of the day                                                                                                                                                     | 41,616 → 41,616       | 11 columns added, 0 missing values, 0 rows changed               |
|  14 | §3.1    | 22 special-event days in the period (free_transport 18, election 3, earthquake 1); the calendar column special_event holds the same event types as special_events.csv (checked)                                                                                  | Used the calendar column as event_type ('none' on ordinary days) instead of a second join                                                    | Same information, one join fewer; the check makes sure the two sources agree                                                                                                                                  | 41,616 → 41,616       | 1,584 hour-mode rows on event days                               |
|  15 | §3.2    | weather codes in the data: [np.int64(0), np.int64(1), np.int64(2), np.int64(3), np.int64(51), np.int64(53), np.int64(55), np.int64(61), np.int64(63), np.int64(65), np.int64(71), np.int64(73), np.int64(75)]; 1,937 of 13,872 hours with ≥ 0.1 mm precipitation | Added weekday_num, month, half_day_holiday_pm, free_transport, election, rainy_hour, weather_group, trend, lag_168h (rules in merge plan §4) | Calendar, weather, trend and lag information for RQ2 and RQ3; lag_168h gives the models the same information as the seasonal baseline (proposal §8)                                                           | 41,616 → 41,616       | 9 columns added; lag_168h missing in the first 7 days (504 rows) |
|  16 | §3.3    | lag_168h is missing for 2023-01-01 to 2023-01-07 (no week before)                                                                                                                                                                                                | Dropped these 7 days                                                                                                                         | A model with lag_168h cannot use them; filling the lag would invent values (merge plan §3)                                                                                                                    | 41,616 → 41,112       | 504 rows removed (49,880,670 boardings, 1.3%)                    |
|  17 | §3.4    | 41,112 hour-mode rows = 13,704 hours × 3 modes                                                                                                                                                                                                                   | City-wide table: boardings, transfer_boardings and lag_168h summed over the modes; weather and calendar once per hour                        | RQ3 is also answered at city level (merge plan §2)                                                                                                                                                            | 41,112 → 13,704       | 27,408 rows merged, 0 boardings lost                             |

## Before and after

### All stages

| Stage                                                  |        Rows |   Columns |   Missing values |
|:-------------------------------------------------------|------------:|----------:|-----------------:|
| 0. Raw İBB files (21 monthly CSV files)                | 316,817,377 |        13 |        201915017 |
| 1. Aggregated İBB table (ibb_hour_mode.csv)            |      81,530 |         7 |                0 |
| 1. Weather, central point (weather_hourly_central.csv) |      15,336 |        11 |                0 |
| 1. Calendar (calendar_daily.csv)                       |         639 |        12 |             2890 |
| 2. Cleaned İBB table                                   |      41,616 |         5 |                0 |
| 2. Cleaned weather, central point                      |      13,872 |        10 |                0 |
| 2. Cleaned calendar                                    |         578 |        12 |                0 |
| 4. Final table per mode (hourly_mode.csv)              |      41,112 |        33 |                0 |
| 4. Final city-wide table (hourly_city.csv)             |      13,704 |        32 |                0 |

### Before: 0. Raw İBB files (21 monthly CSV files)

316,817,377 rows × 13 columns. "not counted": the collection script did not check this column for empty values.

| Column                | Missing values   |
|:----------------------|:-----------------|
| transition_date       | 0                |
| transition_hour       | 0                |
| transport_type_id     | not counted      |
| road_type             | 0                |
| line                  | not counted      |
| transfer_type         | 0                |
| number_of_passage     | 0                |
| number_of_passenger   | 0                |
| product_kind          | 4,770,911        |
| transaction_type_desc | 0                |
| town                  | 8,092,272        |
| line_name             | not counted      |
| station_poi_desc_cd   | 189,051,834      |

### After: 4. Final table per mode (hourly_mode.csv)

41,112 rows × 33 columns.

| Column               |   Missing values |
|:---------------------|-----------------:|
| date                 |                0 |
| hour                 |                0 |
| mode                 |                0 |
| boardings            |                0 |
| transfer_boardings   |                0 |
| lag_168h             |                0 |
| trend                |                0 |
| weekday              |                0 |
| weekday_num          |                0 |
| month                |                0 |
| is_weekend           |                0 |
| public_holiday       |                0 |
| public_holiday_name  |                0 |
| half_day_holiday     |                0 |
| half_day_holiday_pm  |                0 |
| half_day_name        |                0 |
| bridge_day           |                0 |
| bridge_day_note      |                0 |
| school_holiday       |                0 |
| school_holiday_note  |                0 |
| event_type           |                0 |
| free_transport       |                0 |
| election             |                0 |
| temperature_2m       |                0 |
| apparent_temperature |                0 |
| precipitation        |                0 |
| rain                 |                0 |
| snowfall             |                0 |
| wind_speed_10m       |                0 |
| relative_humidity_2m |                0 |
| weather_code         |                0 |
| weather_group        |                0 |
| rainy_hour           |                0 |
