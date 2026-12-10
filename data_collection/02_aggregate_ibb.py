"""Check and aggregate the raw monthly İBB files (raw files are only read, never changed).

For every file in data/raw/ibb/manifest.csv that is in the study period:
  1. detect separator and encoding, map the header to the common schema, log deviations;
  2. read the file in chunks (the 2023-2024 files are 1.3-1.8 GB each);
  3. record quality checks (rows, unparseable dates/hours/counts, negative counts,
     exact duplicate rows, rows outside the file's month, hours present per day, ...);
  4. build small aggregated tables (sums of number_of_passage = boardings).

Outputs (data/interim/):
  ibb_hour_mode.csv            date, hour, road_type, transfer_type -> passages, passengers, rows
  ibb_hour_mode_product.csv    date, hour, road_type, product_kind  -> passages
  ibb_day_line.csv             date, road_type, line_name, line      -> passages
  ibb_day_station.csv          date, road_type, line_name, station, town -> passages (rows with a station)
  ibb_day_town.csv             date, road_type, town                 -> passages
  ibb_product_transaction.csv  month, product_kind, transaction_type_desc -> rows, passages
  ibb_missing_fields.csv       month, road_type, station_missing, town_missing -> rows
  ibb_file_checks.csv          one row per monthly file
No cleaning decisions are made here: values that cannot be parsed are counted and left out
of the sums; exact duplicate rows are counted but KEPT in the sums (about 10.6 % of rows); deciding what to do with them is part of the preprocessing milestone.

Usage: python data_collection/02_aggregate_ibb.py [--months 2023-01 ...] [--chunksize 1000000]
"""
import argparse
import csv
import io
import time

import numpy as np
import pandas as pd

from config import IBB_COLUMNS, IBB_REQUIRED, INTERIM, RAW_IBB

ALIASES = {"transition_hour ": "transition_hour", "station": "station_poi_desc_cd",
           "number_of_passages": "number_of_passage", "number_of_passengers": "number_of_passenger"}
OUT = INTERIM / "ibb_agg_by_month"
OUT.mkdir(parents=True, exist_ok=True)


def sniff(path):
    raw = open(path, "rb").read(65536)
    enc = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
    try:
        text = raw.decode(enc)
    except UnicodeDecodeError:
        enc = "cp1254"  # Turkish Windows encoding
        text = raw.decode(enc, errors="replace")
    header = text.splitlines()[0] if text else ""
    sep = max([",", ";", "\t", "|"], key=header.count)
    cols = [c.strip().strip('"').lower() for c in next(csv.reader(io.StringIO(header), delimiter=sep))]
    cols = [ALIASES.get(c, c) for c in cols]
    return enc, sep, cols


def process(path, month, chunksize):
    enc, sep, cols = sniff(path)
    missing = [c for c in IBB_REQUIRED if c not in cols]
    extra = [c for c in cols if c not in IBB_COLUMNS]
    check = {"file_month": month, "file": path.name, "bytes": path.stat().st_size, "encoding": enc,
             "separator": repr(sep), "n_columns": len(cols), "missing_columns": ";".join(missing),
             "extra_columns": ";".join(extra), "schema_ok": not missing}
    if missing:
        print(f"  !! {month}: required columns missing: {missing} -> skipped")
        return check, None

    agg = {k: [] for k in ("hour_mode", "hour_mode_product", "day_line", "day_station", "day_town",
                           "prod_tx", "missing_fields")}
    hashes, hours_seen = [], set()
    c = dict(rows=0, bad_date=0, bad_hour=0, bad_passage=0, bad_passenger=0, neg_passage=0,
             zero_passage=0, outside_month=0, passenger_gt_passage=0, empty_road_type=0)
    reader = pd.read_csv(path, sep=sep, encoding=enc, encoding_errors="replace", dtype=str,
                         names=cols, header=0, chunksize=chunksize, keep_default_na=False,
                         na_values=[""], on_bad_lines="warn", low_memory=False)
    for chunk in reader:
        n = len(chunk)
        c["rows"] += n
        hashes.append(pd.util.hash_pandas_object(chunk, index=False).to_numpy())
        for col in ("road_type", "transfer_type", "product_kind", "transaction_type_desc",
                    "line", "line_name", "town", "station_poi_desc_cd"):
            if col in chunk:
                chunk[col] = chunk[col].str.strip()
            else:
                chunk[col] = np.nan
        date = pd.to_datetime(chunk["transition_date"].str.strip(), format="%Y-%m-%d", errors="coerce")
        hour = pd.to_numeric(chunk["transition_hour"].str.strip(), errors="coerce")
        bad_hour = hour.isna() | (hour < 0) | (hour > 23)
        pas = pd.to_numeric(chunk["number_of_passage"].str.strip(), errors="coerce")
        psg = pd.to_numeric(chunk["number_of_passenger"].str.strip(), errors="coerce")
        c["bad_date"] += int(date.isna().sum())
        c["bad_hour"] += int(bad_hour.sum())
        c["bad_passage"] += int(pas.isna().sum())
        c["bad_passenger"] += int(psg.isna().sum())
        c["neg_passage"] += int((pas < 0).sum())
        c["zero_passage"] += int((pas == 0).sum())
        c["passenger_gt_passage"] += int((psg > pas).sum())
        c["empty_road_type"] += int(chunk["road_type"].isna().sum())
        c["outside_month"] += int((date.notna() & (date.dt.strftime("%Y-%m") != month)).sum())

        df = pd.DataFrame({
            "date": date.dt.strftime("%Y-%m-%d"), "hour": hour.where(~bad_hour).astype("Int64"),
            "road_type": chunk["road_type"].fillna("(empty)"),
            "transfer_type": chunk["transfer_type"].fillna("(empty)"),
            "product_kind": chunk["product_kind"].fillna("(empty)"),
            "transaction_type_desc": chunk["transaction_type_desc"].fillna("(empty)"),
            "line": chunk["line"].fillna("(empty)"), "line_name": chunk["line_name"].fillna("(empty)"),
            "town": chunk["town"], "station": chunk["station_poi_desc_cd"],
            "passages": pas, "passengers": psg,
        })
        dh = df[["date", "hour"]].dropna().drop_duplicates()
        hours_seen.update(zip(dh["date"], dh["hour"].astype(int)))
        ok = df["date"].notna() & df["hour"].notna() & df["passages"].notna()
        d = df[ok]
        agg["hour_mode"].append(d.groupby(["date", "hour", "road_type", "transfer_type"])
                                .agg(passages=("passages", "sum"), passengers=("passengers", "sum"),
                                     rows=("passages", "size")).reset_index())
        agg["hour_mode_product"].append(d.groupby(["date", "hour", "road_type", "product_kind"])
                                        ["passages"].sum().reset_index())
        agg["day_line"].append(d.groupby(["date", "road_type", "line_name", "line"])["passages"].sum().reset_index())
        agg["day_station"].append(d[d["station"].notna()].groupby(
            ["date", "road_type", "line_name", "station", "town"], dropna=False)["passages"].sum().reset_index())
        agg["day_town"].append(d.groupby(["date", "road_type", d["town"].fillna("(empty)")])["passages"].sum().reset_index())
        agg["prod_tx"].append(df.groupby(["product_kind", "transaction_type_desc"])
                              .agg(rows=("passages", "size"), passages=("passages", "sum")).reset_index())
        agg["missing_fields"].append(df.assign(station_missing=df["station"].isna(), town_missing=df["town"].isna())
                                     .groupby(["road_type", "station_missing", "town_missing"]).size()
                                     .rename("rows").reset_index())

    keys = {"hour_mode": ["date", "hour", "road_type", "transfer_type"],
            "hour_mode_product": ["date", "hour", "road_type", "product_kind"],
            "day_line": ["date", "road_type", "line_name", "line"],
            "day_station": ["date", "road_type", "line_name", "station", "town"],
            "day_town": ["date", "road_type", "town"],
            "prod_tx": ["product_kind", "transaction_type_desc"],
            "missing_fields": ["road_type", "station_missing", "town_missing"]}
    tables = {k: pd.concat(v).groupby(keys[k], dropna=False).sum(numeric_only=True).reset_index()
              for k, v in agg.items()}
    for k in ("prod_tx", "missing_fields"):
        tables[k].insert(0, "file_month", month)

    allh = np.concatenate(hashes) if hashes else np.array([], dtype="uint64")
    c["exact_duplicate_rows"] = int(len(allh) - len(np.unique(allh)))
    per_day = pd.Series([d for d, _ in hours_seen]).value_counts()
    hm = tables["hour_mode"]
    c.update({
        "min_date": hm["date"].min(), "max_date": hm["date"].max(), "n_dates": int(per_day.size),
        "n_date_hours": len(hours_seen),
        "days_with_lt_20_hours": int((per_day < 20).sum()),
        "days_with_lt_20_hours_list": " ".join(sorted(per_day[per_day < 20].index)),
        "road_types": " ".join(sorted(hm["road_type"].unique())),
        "transfer_types": " ".join(sorted(hm["transfer_type"].unique())),
        "total_passages": int(hm["passages"].sum()), "total_passengers": int(hm["passengers"].sum()),
    })
    for mode in sorted(hm["road_type"].unique()):  # sea is "DENİZ" in the CSV files
        c[f"passages_{mode}"] = int(hm.loc[hm["road_type"] == mode, "passages"].sum())
    check.update(c)
    return check, tables


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--months", nargs="*")
    ap.add_argument("--chunksize", type=int, default=1_000_000)
    args = ap.parse_args()
    man = pd.read_csv(RAW_IBB / "manifest.csv", dtype=str)
    man = man[man["in_period"].str.lower() == "true"]
    if args.months:
        man = man[man["file_month"].isin(args.months)]

    for _, m in man.iterrows():
        path = RAW_IBB / m["local_file"]
        if not path.exists():
            print(f"{m['file_month']}: raw file missing, run 01_download_ibb.py first")
            continue
        t0 = time.time()
        print(f"{m['file_month']}: reading {path.name} ({path.stat().st_size / 1e9:.2f} GB)", flush=True)
        check, tables = process(path, m["file_month"], args.chunksize)
        pd.DataFrame([check]).to_csv(OUT / f"{m['file_month']}_checks.csv", index=False)
        if tables:
            for k, t in tables.items():
                t.to_csv(OUT / f"{m['file_month']}_{k}.csv", index=False)
        print(f"  done in {time.time() - t0:.0f}s: {check.get('rows', 0):,} rows, "
              f"{check.get('n_dates')} dates, {check.get('days_with_lt_20_hours')} days with <20 hours", flush=True)

    # combine all months (also months processed in earlier runs)
    names = {"hour_mode": "ibb_hour_mode", "hour_mode_product": "ibb_hour_mode_product",
             "day_line": "ibb_day_line", "day_station": "ibb_day_station", "day_town": "ibb_day_town",
             "prod_tx": "ibb_product_transaction", "missing_fields": "ibb_missing_fields",
             "checks": "ibb_file_checks"}
    for k, name in names.items():
        files = sorted(OUT.glob(f"*_{k}.csv"))
        if files:
            pd.concat([pd.read_csv(f, dtype={"date": str}) for f in files]).to_csv(INTERIM / f"{name}.csv", index=False)
    print(f"combined tables written to {INTERIM}")


if __name__ == "__main__":
    main()
