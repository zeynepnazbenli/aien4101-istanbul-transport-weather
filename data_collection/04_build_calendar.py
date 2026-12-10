"""Build the calendar table: public holidays, half days, bridge days, school holidays, special events.

Public holidays and half days come from the Python `holidays` package (Turkey). Bridge days
(administrative leave for public employees), MEB school holiday periods and special events were
added by hand and checked against the sources listed in SOURCES below (Dec 2026).

Outputs (data/raw/calendar/):
  calendar_daily.csv    one row per day of the study period
  special_events.csv    events to check in preprocessing (outliers), with sources
  calendar_sources.csv  where each hand-made entry comes from

Usage: python data_collection/04_build_calendar.py
"""
import holidays
import pandas as pd

from config import END_DATE, RAW_CALENDAR, START_DATE

# Administrative leave (idari izin) for public employees, announced by the Presidency.
BRIDGE_DAYS = {
    "2023-06-26": "Kurban Bayramı 2023 idari izin",
    "2023-06-27": "Kurban Bayramı 2023 idari izin (arife, half day from 13:00)",
    "2024-04-08": "Ramazan Bayramı 2024 idari izin",
    "2024-04-09": "Ramazan Bayramı 2024 idari izin (arife, half day from 13:00)",
    "2024-06-20": "Kurban Bayramı 2024 idari izin",
    "2024-06-21": "Kurban Bayramı 2024 idari izin",
}

# MEB (primary and secondary schools) periods without classes, Istanbul. Weekends inside a
# period are included; weekends are flagged separately anyway.
SCHOOL_HOLIDAYS = [
    ("2023-01-21", "2023-02-05", "semester break 2022-23 (23 Jan - 3 Feb)"),
    ("2023-02-06", "2023-02-19", "schools closed after the 6 Feb 2023 earthquakes (reopened 20 Feb in 71 provinces)"),
    ("2023-04-15", "2023-04-23", "2nd mid-term break 2022-23 (17-20 Apr) + Ramazan Bayramı"),
    ("2023-06-17", "2023-09-10", "summer holiday 2023 (last school day 16 Jun, first 11 Sep)"),
    ("2023-11-11", "2023-11-19", "1st mid-term break 2023-24 (13-17 Nov)"),
    ("2024-01-20", "2024-02-04", "semester break 2023-24 (22 Jan - 2 Feb)"),
    ("2024-04-06", "2024-04-14", "2nd mid-term break 2023-24 (8-12 Apr) + Ramazan Bayramı"),
    ("2024-06-15", "2024-09-08", "summer holiday 2024 (last school day 14 Jun, first 9 Sep)"),
]

# Days with a known reason for unusual ridership. To be compared with the counts in preprocessing.
SPECIAL_EVENTS = [
    ("2023-02-06", "earthquake", "Kahramanmaraş earthquakes; national mourning; schools closed until 20 Feb", "S4"),
    ("2023-04-21", "free_transport", "Ramazan Bayramı: İBB transport free for personalised İstanbulkart (21-23 Apr)", "S6"),
    ("2023-04-22", "free_transport", "Ramazan Bayramı: İBB transport free for personalised İstanbulkart", "S6"),
    ("2023-04-23", "free_transport", "Ramazan Bayramı + 23 Nisan: İBB transport free for personalised İstanbulkart", "S6"),
    ("2023-05-14", "election", "general and presidential elections; no İBB free-transport announcement found, metro hours extended", "S14"),
    ("2023-05-28", "election", "presidential run-off; no İBB free-transport announcement found", "-"),
    ("2023-06-28", "free_transport", "Kurban Bayramı: İBB transport free (28 Jun - 1 Jul)", "S12"),
    ("2023-06-29", "free_transport", "Kurban Bayramı: İBB transport free", "S12"),
    ("2023-06-30", "free_transport", "Kurban Bayramı: İBB transport free", "S12"),
    ("2023-07-01", "free_transport", "Kurban Bayramı: İBB transport free", "S12"),
    ("2023-10-28", "free_transport", "Republic Day eve, 100th anniversary: transport free 28-29 Oct", "S7"),
    ("2023-10-29", "free_transport", "Republic Day, 100th anniversary: transport free", "S7"),
    ("2024-03-31", "election", "local elections; no İBB free-transport announcement found", "-"),
    ("2024-04-10", "free_transport", "Ramazan Bayramı: İBB transport free for personalised İstanbulkart (10-12 Apr)", "S8"),
    ("2024-04-11", "free_transport", "Ramazan Bayramı: İBB transport free for personalised İstanbulkart", "S8"),
    ("2024-04-12", "free_transport", "Ramazan Bayramı: İBB transport free for personalised İstanbulkart", "S8"),
    ("2024-05-01", "free_transport", "1 May: İBB transport free for personalised İstanbulkart", "S13"),
    ("2024-05-29", "free_transport", "Anniversary of the conquest of Istanbul: İBB transport free (Marmaray not free)", "S9"),
    ("2024-06-16", "free_transport", "Kurban Bayramı: İBB transport free for personalised İstanbulkart (16-19 Jun)", "S10"),
    ("2024-06-17", "free_transport", "Kurban Bayramı: İBB transport free for personalised İstanbulkart", "S10"),
    ("2024-06-18", "free_transport", "Kurban Bayramı: İBB transport free for personalised İstanbulkart", "S10"),
    ("2024-06-19", "free_transport", "Kurban Bayramı: İBB transport free for personalised İstanbulkart", "S10"),
    ("2024-09-09", "free_transport", "first school day 2024-25: İBB transport free 06:00-16:00", "S11"),
]
# Not checked: other national days (e.g. 19 May, 15 July, 29 May 2023) may also have had free transport.

SOURCES = {
    "S1": ("public holidays and half days", "Python package holidays (Turkey), version " + holidays.__version__),
    "S2": ("bridge days 2024 (Ramazan 8-9 Apr; Kurban 20-21 Jun)",
           "https://www.capital.com.tr/haberler/tum-haberler/idari-yazisi-gonderildi-kamuda-bayram-tatili-9-gun ; "
           "https://www.cnnturk.com/turkiye/kurban-bayrami-tatili-kac-gun-9-gun-bayram-tatili-kimleri-kapsiyor-2120550"),
    "S3": ("bridge days 2023 (Kurban 26-27 Jun)",
           "https://www.cnnturk.com/turkiye/tam-9-gun-bayram-tatili-ve-yillik-izin-bu-detaylara-dikkat-2015644"),
    "S4": ("MEB 2022-23 calendar and earthquake closure",
           "https://www.cumhuriyet.com.tr/egitim/okullar-ne-zaman-kapanacak-2023-yaz-tatili-ne-zaman-basliyor-2023-2024-okullar-ne-zaman-acilacak-2083585 ; "
           "https://www.meb.gov.tr/education-has-been-suspended-until-march-1-in-10-provinces-affected-by-the-earthquake/haber/29029/minister.php"),
    "S5": ("MEB 2023-24 calendar",
           "https://meb.gov.tr/2023-2024-egitim-ogretim-yilina-ait-calisma-takvimi-aciklandi/haber/30337/tr ; "
           "https://kirklareli.meb.gov.tr/meb_iys_dosyalar/2023_08/18101216_2023-2024_CalYYma_Takvimi.pdf"),
    "S6": ("free transport Ramazan Bayramı 2023", "https://www.birgun.net/haber/istanbul-da-toplu-ulasim-bayramda-ucretsiz-olacak-430090"),
    "S7": ("free transport 28-29 Oct 2023", "https://www.cnnturk.com/yasam/istanbulda-bugun-toplu-tasima-bedava-mi-kaca-kadar-29-ekimde-otobus-metrobus-metro-ve-marmaray-ucretsiz-mi-2056147"),
    "S8": ("free transport Ramazan Bayramı 2024", "https://www.milliyet.com.tr/galeri/arefe-gunu-ve-bayramda-toplu-tasima-ucretsiz-mi-bayram-tatilinde-otobus-metrobus-metro-tramvay-marmaray-ucretsiz-mi-bedava-mi-olacak-7110219"),
    "S9": ("free transport 29 May 2024", "https://www.ntv.com.tr/turkiye/bugun-toplu-tasima-otobus-metro-metrobus-marmaray-ucretsiz-mi-ibbden-toplu-tasima-aciklamasi,tj5bUwDIjkyGGEdyXQgFTg"),
    "S10": ("free transport Kurban Bayramı 2024 (16-19 Jun)", "https://www.birgun.net/haber/ibb-bayram-tedbirlerini-duyurdu-toplu-ulasim-ucretsiz-olacak-535455"),
    "S11": ("free transport 9 Sep 2024", "https://www.haber7.com/guncel/haber/3457653-ibb-duyurdu-toplu-ulasim-ucretsiz-olacak"),
    "S12": ("free transport Kurban Bayramı 2023 (until 1 Jul)", "https://www.sozcu.com.tr/bayramda-toplu-tasima-ucretsiz-mi-otobus-marmaray-metro-ucretsiz-mi-wp7727705"),
    "S13": ("free transport 1 May 2024", "https://www.ntv.com.tr/turkiye/valilik-yasaklamisti-ibbdentoplu-ulasim-seferlerine-1-mayis-duzenlemesi,uPlFaVmkoESn5Qey-PjK1w"),
    "S14": ("election night 14 May 2023: extended metro hours", "https://www.hurriyet.com.tr/haberleri/istanbul-metro-hatlari"),
}


def main():
    days = pd.date_range(START_DATE, END_DATE, freq="D")
    years = sorted(set(days.year))
    full = holidays.Turkey(years=years)
    half = holidays.Turkey(years=years, categories=("half_day",))
    cal = pd.DataFrame({"date": days.strftime("%Y-%m-%d")})
    cal["weekday"] = days.day_name()
    cal["is_weekend"] = days.dayofweek >= 5
    cal["public_holiday"] = [d.date() in full for d in days]
    cal["public_holiday_name"] = [full.get(d.date(), "") for d in days]
    cal["half_day_holiday"] = [d.date() in half for d in days]
    cal["half_day_name"] = [half.get(d.date(), "") for d in days]
    cal["bridge_day"] = cal["date"].isin(BRIDGE_DAYS)
    cal["bridge_day_note"] = cal["date"].map(BRIDGE_DAYS).fillna("")
    cal["school_holiday"] = False
    cal["school_holiday_note"] = ""
    for first, last, note in SCHOOL_HOLIDAYS:
        m = (cal["date"] >= first) & (cal["date"] <= last)
        cal.loc[m, "school_holiday"] = True
        cal.loc[m, "school_holiday_note"] = note
    ev = pd.DataFrame(SPECIAL_EVENTS, columns=["date", "event_type", "description", "source"])
    cal = cal.merge(ev.groupby("date")["event_type"].agg(";".join).rename("special_event").reset_index(),
                    on="date", how="left").fillna({"special_event": ""})
    cal.to_csv(RAW_CALENDAR / "calendar_daily.csv", index=False)
    ev.to_csv(RAW_CALENDAR / "special_events.csv", index=False)
    pd.DataFrame([(k, *v) for k, v in SOURCES.items()], columns=["id", "content", "source"]) \
        .to_csv(RAW_CALENDAR / "calendar_sources.csv", index=False)
    print(f"{len(cal)} days; public holidays {cal.public_holiday.sum()}, half days {cal.half_day_holiday.sum()}, "
          f"bridge days {cal.bridge_day.sum()}, school-holiday days {cal.school_holiday.sum()}, "
          f"special events {len(ev)}")


if __name__ == "__main__":
    main()
