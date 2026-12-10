# AIEN4101 – Istanbul Public Transport and the Weather: data collection

Milestone 2 (data collection). Team: Arda Can Güvendi (23COMP1020), Zeynep Naz Benli (23SOFT1017).

## How to run

```bash
pip install -r requirements.txt
cd data_collection
python 01_download_ibb.py        # 31.2 GB, 21 monthly CSV files; resumable, can be re-run
python 02_aggregate_ibb.py       # checks + aggregated tables; ~2-4 min per file
python 03_download_weather.py    # 42 small API requests, < 2 min
python 04_build_calendar.py      # holidays, bridge days, school holidays, special events
python 05_first_look.py          # row accounting, coverage, figures -> reports/
```

Disk: the raw İBB files are 31.2 GB; keep about 35 GB free. To test first, run
`python 01_download_ibb.py --months 2024-04` and `python 02_aggregate_ibb.py --months 2024-04`.

## Folders

| Path | Content | In Git? |
|---|---|---|
| `data/raw/ibb/` | monthly İBB CSV files, unchanged; `manifest.csv` (URL, size, SHA-256); `_package_show_*.json` (portal answer) | only manifest + JSON (files are 1.3–1.8 GB each) |
| `data/raw/weather/` | Open-Meteo answers per month and point (JSON, unchanged), combined CSV per point, manifest | yes |
| `data/raw/calendar/` | `calendar_daily.csv`, `special_events.csv`, `calendar_sources.csv` | yes |
| `data/interim/` | aggregated İBB tables (`ibb_hour_mode.csv` is the main one) and `ibb_file_checks.csv` | yes |
| `reports/` | `first_look_summary.md`, `coverage_by_day.csv`, figures | yes |

The raw İBB files are not committed. Anyone can download the identical files again with
`01_download_ibb.py`; `manifest.csv` stores size and SHA-256 hash of every file to check this.

## Sources and licences

* İBB Open Data Portal, "Hourly Public Transport Data Set" (data.ibb.gov.tr), İBB Open Data License.
* Open-Meteo Historical Weather API (archive-api.open-meteo.com), CC BY 4.0. Weather data by Open-Meteo.com.
* Python package `holidays` (MIT licence); MEB calendars and news sources listed in `data/raw/calendar/calendar_sources.csv`.
