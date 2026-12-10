"""Download the monthly İBB 'Hourly Public Transport Data Set' files for the study period.

* Reads the resource list from the CKAN API (and saves that answer unchanged).
* Downloads every month in FIRST_MONTH..LAST_MONTH into data/raw/ibb/ without changing it.
  Downloads are streamed, can be resumed after an interruption, and are retried.
* Compares the local file size with the size the portal reports and stores a SHA-256 hash.
* For months on the portal after LAST_MONTH, only the first 64 KB are read ("probe"),
  to document whether those files are empty.
* Writes data/raw/ibb/manifest.csv (one row per file).

Usage:  python data_collection/01_download_ibb.py               (all months)
        python data_collection/01_download_ibb.py --months 2023-01 2023-02
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import time

import requests

from config import (CKAN_API, FIRST_MONTH, IBB_DATASET, LAST_MONTH, RAW_IBB, USER_AGENT)

SESSION = requests.Session()
SESSION.headers["User-Agent"] = USER_AGENT
MONTH_RE = re.compile(r"hourly_transportation_(\d{4})(\d{2})\.csv$")


def get_resources():
    r = SESSION.get(CKAN_API + "package_show", params={"id": IBB_DATASET}, timeout=60)
    r.raise_for_status()
    pkg = r.json()
    stamp = dt.date.today().isoformat()
    (RAW_IBB / f"_package_show_{stamp}.json").write_text(json.dumps(pkg, ensure_ascii=False, indent=1), encoding="utf-8")
    out = []
    for res in pkg["result"]["resources"]:
        m = MONTH_RE.search(res["url"])
        out.append({
            "file_month": f"{m.group(1)}-{m.group(2)}" if m else "",
            "name": res["name"], "resource_id": res["id"], "url": res["url"],
            "ckan_size": res.get("size"), "last_modified": res.get("last_modified") or res.get("created"),
        })
    return out, pkg["result"].get("license_title")


def sha256(path, block=1 << 22):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(block), b""):
            h.update(b)
    return h.hexdigest()


def download(url, dest, expected_size=None, retries=5):
    part = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(1, retries + 1):
        try:
            done = part.stat().st_size if part.exists() else 0
            headers = {"Range": f"bytes={done}-"} if done else {}
            with SESSION.get(url, headers=headers, stream=True, timeout=(30, 300)) as r:
                if done and r.status_code == 200:  # server ignored Range: start again
                    done = 0
                    part.unlink()
                r.raise_for_status()
                total = done + int(r.headers.get("Content-Length", 0) or 0)
                with open(part, "ab") as f:
                    last = time.time()
                    for chunk in r.iter_content(chunk_size=1 << 20):
                        f.write(chunk)
                        done += len(chunk)
                        if time.time() - last > 15:
                            print(f"    {done / 1e9:6.2f} / {total / 1e9:.2f} GB", flush=True)
                            last = time.time()
            if expected_size and part.stat().st_size < int(expected_size):
                raise IOError(f"incomplete: {part.stat().st_size} of {expected_size} bytes")
            part.rename(dest)
            return
        except Exception as e:  # network errors: wait and resume
            wait = 20 * attempt
            print(f"    attempt {attempt} failed ({e}); retrying in {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"giving up on {url}")


def probe(url, n=65536):
    """Read only the first n bytes of a file (to check whether it is empty)."""
    try:
        r = SESSION.get(url, headers={"Range": f"bytes=0-{n - 1}"}, stream=True, timeout=(30, 60))
        data = next(r.iter_content(chunk_size=n), b"")
        r.close()
        lines = data.decode("utf-8", errors="replace").splitlines()
        return {"probe_status": r.status_code, "probe_header": lines[0] if lines else "",
                "probe_data_lines": max(len(lines) - 1, 0),
                "probe_first_row": lines[1] if len(lines) > 1 else ""}
    except Exception as e:
        return {"probe_status": f"error: {e}"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--months", nargs="*", help="only these months, e.g. 2023-01 2024-04")
    ap.add_argument("--no-probe", action="store_true")
    args = ap.parse_args()

    resources, licence = get_resources()
    print(f"{len(resources)} resources on the portal; licence: {licence}")
    manifest_path = RAW_IBB / "manifest.csv"
    old = {}
    if manifest_path.exists():
        with open(manifest_path, newline="", encoding="utf-8") as f:
            old = {row["file_month"]: row for row in csv.DictReader(f)}

    rows = []
    for res in sorted(resources, key=lambda r: r["file_month"]):
        fm = res["file_month"]
        if not fm:
            continue
        in_period = FIRST_MONTH <= fm <= LAST_MONTH
        if args.months and fm not in args.months:
            if fm in old:
                rows.append(old[fm])
            continue
        row = dict(res, in_period=in_period, local_file="", local_size="", size_match="",
                   sha256="", downloaded_at="")
        if in_period:
            dest = RAW_IBB / res["url"].rsplit("/", 1)[-1]
            if dest.exists() and str(dest.stat().st_size) == str(res["ckan_size"]):
                print(f"{fm}: already downloaded ({dest.stat().st_size / 1e9:.2f} GB)")
            else:
                print(f"{fm}: downloading {res['url']} ({int(res['ckan_size'] or 0) / 1e9:.2f} GB)", flush=True)
                download(res["url"], dest, res["ckan_size"])
                time.sleep(5)  # be gentle with the public server
            row.update(local_file=dest.name, local_size=dest.stat().st_size,
                       size_match=str(dest.stat().st_size) == str(res["ckan_size"]),
                       sha256=old.get(fm, {}).get("sha256") if old.get(fm, {}).get("local_size") == str(dest.stat().st_size) else sha256(dest),
                       downloaded_at=dt.datetime.fromtimestamp(dest.stat().st_mtime).isoformat(timespec="seconds"))
        elif fm > LAST_MONTH and not args.no_probe:
            row.update(probe(res["url"]))
            print(f"{fm}: probe -> {row.get('probe_data_lines')} data lines in first 64 KB")
        rows.append(row)

    fields = sorted({k for r in rows for k in r}, key=lambda k: (k.startswith("probe"), k))
    with open(manifest_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"manifest written: {manifest_path}")


if __name__ == "__main__":
    main()
