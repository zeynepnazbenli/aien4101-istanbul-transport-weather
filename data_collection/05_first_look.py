"""First look at the collected data: row accounting, coverage and known problems.

Reads the outputs of scripts 01-04 and writes
  reports/first_look_summary.md        tables to copy into the collection report
  reports/coverage_by_day.csv          one row per date: hours with data, boardings per mode, flags
  reports/fig_daily_boardings.png      daily boardings per mode, incomplete days marked
  reports/fig_rows_per_month.png       raw rows per monthly file
Nothing here changes the raw data.

Usage: python data_collection/05_first_look.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import END_DATE, INTERIM, RAW_CALENDAR, RAW_IBB, RAW_WEATHER, REPORTS, START_DATE, WEATHER_VARS

# The CSV files write the sea mode as "DENİZ" (dotted capital İ); the portal datastore shows "DENZ".
MODES = {"OTOYOL": "road", "RAYLI": "rail", "DENİZ": "sea", "DENIZ": "sea", "DENZ": "sea"}


def md(df, index=False):
    return df.to_markdown(index=index) if hasattr(df, "to_markdown") else df.to_string(index=index)


def main():
    out = []
    man = pd.read_csv(RAW_IBB / "manifest.csv", dtype=str)
    checks = pd.read_csv(INTERIM / "ibb_file_checks.csv", dtype={"file_month": str})
    hm = pd.read_csv(INTERIM / "ibb_hour_mode.csv", dtype={"date": str})

    # 1. files
    per = man[man["in_period"].str.lower() == "true"].copy()
    per["GB"] = pd.to_numeric(per["local_size"], errors="coerce") / 1e9
    out.append("## 1. Downloaded İBB files\n")
    out.append(f"{len(per)} monthly files in the study period, {per['GB'].sum():.1f} GB in total; "
               f"size equal to the portal's size for {(per['size_match'].str.lower() == 'true').sum()} of {len(per)} files.\n")
    probes = man[man["probe_status"].notna()] if "probe_status" in man.columns else pd.DataFrame()
    if len(probes):
        out.append("Files after the study period (first 64 KB only):\n")
        out.append(md(probes[["file_month", "ckan_size", "probe_status", "probe_data_lines", "probe_first_row"]]))
        out.append("")

    # 2. row accounting per file
    cols = ["file_month", "bytes", "rows", "bad_date", "bad_hour", "bad_passage", "neg_passage", "zero_passage",
            "exact_duplicate_rows", "outside_month", "passenger_gt_passage", "n_dates",
            "days_with_lt_20_hours", "schema_ok", "separator", "encoding"]
    tab = checks[[c for c in cols if c in checks]].copy()
    tab["bytes"] = (tab["bytes"] / 1e9).round(2)
    tab = tab.rename(columns={"bytes": "GB"})
    tot = tab.select_dtypes("number").sum()
    out.append("## 2. Row accounting per monthly file\n")
    out.append(md(tab))
    out.append(f"\nTotal raw rows: {int(tot['rows']):,}; unparseable date {int(tot['bad_date']):,}; "
               f"hour {int(tot['bad_hour']):,}; boardings {int(tot['bad_passage']):,}; negative {int(tot['neg_passage']):,}; "
               f"exact duplicate rows {int(tot['exact_duplicate_rows']):,}; rows dated outside their file's month "
               f"{int(tot['outside_month']):,}.\n")
    schema_issues = checks[(checks["missing_columns"].fillna("") != "") | (checks["extra_columns"].fillna("") != "")]
    out.append(f"Files whose header differs from the 13-column schema: {len(schema_issues)}"
               + ("" if schema_issues.empty else "\n\n" + md(schema_issues[["file_month", "missing_columns", "extra_columns"]])) + "\n")

    # 3. coverage per day
    grid = pd.DataFrame({"date": pd.date_range(START_DATE, END_DATE).strftime("%Y-%m-%d")})
    city = hm.groupby(["date", "hour"])["passages"].sum().reset_index()
    cov = city[city["passages"] > 0].groupby("date").agg(hours_with_data=("hour", "nunique"),
                                                          boardings=("passages", "sum")).reset_index()
    hm["mode"] = hm["road_type"].map(MODES).fillna("other")
    by_mode = hm.groupby(["date", "mode"])["passages"].sum().unstack(fill_value=0).reset_index()
    cov = grid.merge(cov, on="date", how="left").merge(by_mode, on="date", how="left").fillna(0)
    for m in MODES.values():
        if m not in cov:
            cov[m] = 0
    cov["weekday"] = pd.to_datetime(cov["date"]).dt.dayofweek
    med = cov[cov["hours_with_data"] >= 20].groupby("weekday")["boardings"].median()
    cov["share_of_weekday_median"] = (cov["boardings"] / cov["weekday"].map(med)).round(3)
    cov["incomplete_day"] = (cov["hours_with_data"] < 20) | (cov["share_of_weekday_median"] < 0.3)
    cov["sea_missing"] = cov["sea"] == 0
    cov.to_csv(REPORTS / "coverage_by_day.csv", index=False)
    cov["month"] = cov["date"].str[:7]
    mon = cov.groupby("month").agg(days=("date", "size"), complete_days=("incomplete_day", lambda s: int((~s).sum())),
                                   incomplete_days=("incomplete_day", "sum"), days_without_sea=("sea_missing", "sum"),
                                   boardings_million=("boardings", lambda s: round(s.sum() / 1e6, 1))).reset_index()
    out.append("## 3. Coverage per month (complete day = boardings in at least 20 hours and at least 30 % of the median for that weekday)\n")
    out.append(md(mon))
    out.append(f"\nComplete days: {int((~cov['incomplete_day']).sum())} of {len(cov)}; "
               f"complete date-hours (city-wide boardings > 0): {int(cov['hours_with_data'].sum()):,} of {len(cov) * 24:,}.\n")
    bad = cov[cov["incomplete_day"]]
    if 0 < len(bad) <= 120:
        out.append("Incomplete days: " + ", ".join(bad["date"]) + "\n")
    elif len(bad):
        out.append(f"{len(bad)} incomplete days, see reports/coverage_by_day.csv\n")

    # 4. other field checks
    pt = pd.read_csv(INTERIM / "ibb_product_transaction.csv")
    ptx = pt.groupby(["product_kind", "transaction_type_desc"])[["rows", "passages"]].sum().reset_index()
    fam = ptx["transaction_type_desc"].str.split().str[0].str.upper().replace({"ÜCRETSIZ": "UCRETSIZ"})
    kind = ptx["product_kind"].str.replace(r"\d+$", "", regex=True).str.upper()
    ptx["kind_matches_description"] = kind == fam
    out.append("## 4. Card product vs. transaction type (all files)\n")
    out.append(md(ptx.sort_values("rows", ascending=False).head(25)))
    mm = ptx[~ptx["kind_matches_description"]]
    out.append(f"\nRows where product_kind and the first word of transaction_type_desc disagree: "
               f"{int(mm['rows'].sum()):,} ({mm['rows'].sum() / ptx['rows'].sum():.1%} of rows).\n")
    mf = pd.read_csv(INTERIM / "ibb_missing_fields.csv")
    mfx = mf.groupby(["road_type", "station_missing", "town_missing"])["rows"].sum().reset_index()
    out.append("## 5. Empty station and town values by mode (rows)\n")
    out.append(md(mfx))
    out.append("")

    # 5. weather and calendar
    out.append("## 6. Weather\n")
    wm = pd.read_csv(RAW_WEATHER / "weather_manifest.csv")
    for p, g in wm.groupby("point"):
        w = pd.read_csv(RAW_WEATHER / f"weather_hourly_{p}.csv")
        out.append(f"* {p}: {len(w):,} hours (expected {int(g['expected_hours'].sum()):,}), "
                   f"missing values {int(w[WEATHER_VARS].isna().sum().sum())}, duplicate hours {int(w['time'].duplicated().sum())}, "
                   f"grid cell {g['grid_lat'].iloc[0]} N {g['grid_lon'].iloc[0]} E, {g['elevation_m'].iloc[0]} m; "
                   f"temperature {w['temperature_2m'].min()} to {w['temperature_2m'].max()} °C; "
                   f"hours with precipitation > 0: {int((w['precipitation'] > 0).sum()):,}; hours with snowfall > 0: {int((w['snowfall'] > 0).sum())}")
    out.append("")
    cal = pd.read_csv(RAW_CALENDAR / "calendar_daily.csv")
    out.append("## 7. Calendar\n")
    out.append(f"{len(cal)} days; public holidays {int(cal.public_holiday.sum())}, half days {int(cal.half_day_holiday.sum())}, "
               f"bridge days {int(cal.bridge_day.sum())}, school-holiday days {int(cal.school_holiday.sum())}, "
               f"days with a special event {int((cal.special_event.fillna('') != '').sum())}.\n")

    (REPORTS / "first_look_summary.md").write_text("# First look at the collected data\n\n" + "\n".join(out), encoding="utf-8")

    # figures
    d = cov.copy()
    d["date"] = pd.to_datetime(d["date"])
    fig, ax = plt.subplots(figsize=(11, 4))
    for m, c in zip(["road", "rail", "sea"], ["#4e79a7", "#f28e2b", "#59a14f"]):
        ax.plot(d["date"], d[m] / 1e6, lw=0.8, color=c, label=m)
    for x in d.loc[d["incomplete_day"], "date"]:
        ax.axvspan(x, x + pd.Timedelta(days=1), color="#d62728", alpha=0.15, lw=0)
    ax.set_ylabel("boardings per day (million)")
    ax.set_title("Daily boardings per transport mode (red: incomplete days)")
    ax.legend(frameon=False, ncol=3)
    fig.tight_layout()
    fig.savefig(REPORTS / "fig_daily_boardings.png", dpi=150)
    fig, ax = plt.subplots(figsize=(11, 3.5))
    ax.bar(checks["file_month"], checks["rows"] / 1e6, color="#4e79a7")
    ax.set_ylabel("rows (million)")
    ax.set_title("Rows per monthly İBB file")
    ax.tick_params(axis="x", rotation=60)
    fig.tight_layout()
    fig.savefig(REPORTS / "fig_rows_per_month.png", dpi=150)
    print(f"written: {REPORTS / 'first_look_summary.md'} and figures")


if __name__ == "__main__":
    main()
