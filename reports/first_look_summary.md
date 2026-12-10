# First look at the collected data

## 1. Downloaded İBB files

21 monthly files in the study period, 31.2 GB in total; size equal to the portal's size for 21 of 21 files.

Files after the study period (first 64 KB only):

| file_month   |   ckan_size |   probe_status |   probe_data_lines | probe_first_row                                                               |
|:-------------|------------:|---------------:|-------------------:|:------------------------------------------------------------------------------|
| 2024-10      |   274570733 |            200 |                595 | 2024-10-01,00,1,OTOYOL,CEBECI - TAKSIM,Normal,3,3,TAM,Tam Kontur,SARIYER,36T, |
| 2024-11      |         187 |            200 |                  0 | nan                                                                           |
| 2025-12      |         187 |            200 |                  0 | nan                                                                           |

## 2. Row accounting per monthly file

| file_month   |   GB |     rows |   bad_date |   bad_hour |   bad_passage |   neg_passage |   zero_passage |   exact_duplicate_rows |   outside_month |   passenger_gt_passage |   n_dates |   days_with_lt_20_hours | schema_ok   | separator   | encoding   |
|:-------------|-----:|---------:|-----------:|-----------:|--------------:|--------------:|---------------:|-----------------------:|----------------:|-----------------------:|----------:|------------------------:|:------------|:------------|:-----------|
| 2023-01      | 1.48 | 15094696 |          0 |          0 |             0 |             0 |              0 |                1394806 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2023-02      | 1.3  | 13325989 |          0 |          0 |             0 |             0 |              0 |                1176562 |               0 |                      0 |        28 |                       0 | True        | ','         | utf-8      |
| 2023-03      | 1.52 | 15409759 |          0 |          0 |             0 |             0 |              0 |                1599350 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2023-04      | 1.5  | 15235670 |          0 |          0 |             0 |             0 |              0 |                1616563 |               0 |                      0 |        30 |                       0 | True        | ','         | utf-8      |
| 2023-05      | 1.63 | 16530169 |          0 |          0 |             0 |             0 |              0 |                1769324 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2023-06      | 1.55 | 15707148 |          0 |          0 |             0 |             0 |              0 |                1661392 |               0 |                      0 |        30 |                       0 | True        | ','         | utf-8      |
| 2023-07      | 1.58 | 15997124 |          0 |          0 |             0 |             0 |              0 |                1682714 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2023-08      | 1.6  | 16254271 |          0 |          0 |             0 |             0 |              0 |                1714548 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2023-09      | 1.62 | 16439146 |          0 |          0 |             0 |             0 |              0 |                1764370 |               0 |                      0 |        30 |                       0 | True        | ','         | utf-8      |
| 2023-10      | 1.7  | 17227770 |          0 |          0 |             0 |             0 |              0 |                1887826 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2023-11      | 1.59 | 16107029 |          0 |          0 |             0 |             0 |              0 |                1756354 |               0 |                      0 |        30 |                       0 | True        | ','         | utf-8      |
| 2023-12      | 1.65 | 16693084 |          0 |          0 |             0 |             0 |              0 |                1832369 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2024-01      | 1.65 | 16727406 |          0 |          0 |             0 |             0 |              0 |                1835238 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2024-02      | 1.62 | 16360672 |          0 |          0 |             0 |             0 |              0 |                1791237 |               0 |                      0 |        29 |                       0 | True        | ','         | utf-8      |
| 2024-03      | 1.7  | 17172222 |          0 |          0 |             0 |             0 |              0 |                1883227 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2024-04      | 1.66 | 16785692 |          0 |          0 |             0 |             0 |              0 |                1824653 |               0 |                      0 |        30 |                       0 | True        | ','         | utf-8      |
| 2024-05      | 1.81 | 18338197 |          0 |          0 |             0 |             0 |              0 |                2019649 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2024-06      | 1.65 | 16787260 |          0 |          0 |             0 |             0 |              0 |                1690278 |               0 |                      0 |        30 |                       0 | True        | ','         | utf-8      |
| 2024-07      | 1.75 | 17711578 |          0 |          0 |             0 |             0 |              0 |                1918489 |               0 |                      0 |        31 |                       0 | True        | ','         | utf-8      |
| 2024-08      | 0.29 |  2954106 |          0 |          0 |             0 |             0 |              0 |                 281233 |               0 |                      0 |        31 |                      25 | True        | ','         | utf-8      |
| 2024-09      | 0.39 |  3958389 |          0 |          0 |             0 |             0 |              0 |                 381217 |               0 |                      0 |        30 |                      22 | True        | ','         | utf-8      |

Total raw rows: 316,817,377; unparseable date 0; hour 0; boardings 0; negative 0; exact duplicate rows 33,481,399; rows dated outside their file's month 0.

Files whose header differs from the 13-column schema: 0

## 3. Coverage per month (complete day = boardings in at least 20 hours and at least 30 % of the median for that weekday)

| month   |   days |   complete_days |   incomplete_days |   days_without_sea |   boardings_million |
|:--------|-------:|----------------:|------------------:|-------------------:|--------------------:|
| 2023-01 |     31 |              31 |                 0 |                  0 |               211.6 |
| 2023-02 |     28 |              28 |                 0 |                  0 |               169.9 |
| 2023-03 |     31 |              31 |                 0 |                  0 |               206   |
| 2023-04 |     30 |              30 |                 0 |                  0 |               195.5 |
| 2023-05 |     31 |              31 |                 0 |                  0 |               214.8 |
| 2023-06 |     30 |              30 |                 0 |                  0 |               195.5 |
| 2023-07 |     31 |              31 |                 0 |                  0 |               187.4 |
| 2023-08 |     31 |              31 |                 0 |                  0 |               189.6 |
| 2023-09 |     30 |              30 |                 0 |                  0 |               200.8 |
| 2023-10 |     31 |              31 |                 0 |                  0 |               236.7 |
| 2023-11 |     30 |              30 |                 0 |                  0 |               217   |
| 2023-12 |     31 |              31 |                 0 |                  0 |               225.8 |
| 2024-01 |     31 |              31 |                 0 |                  0 |               208.4 |
| 2024-02 |     29 |              29 |                 0 |                  0 |               212.9 |
| 2024-03 |     31 |              31 |                 0 |                  0 |               223.5 |
| 2024-04 |     30 |              30 |                 0 |                  0 |               212.8 |
| 2024-05 |     31 |              31 |                 0 |                  0 |               238   |
| 2024-06 |     30 |              30 |                 0 |                  0 |               190.5 |
| 2024-07 |     31 |              31 |                 0 |                  0 |               193.9 |
| 2024-08 |     31 |               6 |                25 |                  3 |                33   |
| 2024-09 |     30 |               8 |                22 |                  3 |                46.2 |

Complete days: 592 of 639; complete date-hours (city-wide boardings > 0): 14,260 of 15,336.

Incomplete days: 2024-08-02, 2024-08-03, 2024-08-04, 2024-08-05, 2024-08-06, 2024-08-07, 2024-08-08, 2024-08-09, 2024-08-10, 2024-08-11, 2024-08-12, 2024-08-13, 2024-08-14, 2024-08-15, 2024-08-16, 2024-08-17, 2024-08-18, 2024-08-19, 2024-08-20, 2024-08-21, 2024-08-22, 2024-08-23, 2024-08-24, 2024-08-26, 2024-08-29, 2024-09-02, 2024-09-03, 2024-09-11, 2024-09-12, 2024-09-13, 2024-09-14, 2024-09-15, 2024-09-16, 2024-09-17, 2024-09-18, 2024-09-19, 2024-09-20, 2024-09-21, 2024-09-22, 2024-09-23, 2024-09-24, 2024-09-25, 2024-09-26, 2024-09-27, 2024-09-28, 2024-09-29, 2024-09-30

## 4. Card product vs. transaction type (all files)

| product_kind   | transaction_type_desc   |     rows |   passages | kind_matches_description   |
|:---------------|:------------------------|---------:|-----------:|:---------------------------|
| UCRETSIZ       | Ucretsiz                | 61849012 |  503266494 | True                       |
| TAM            | Tam Kontur              | 53250065 | 1121176801 | True                       |
| TAM            | Tam Aktarma             | 25230868 |  206213867 | True                       |
| INDIRIMLI1     | Indirimli Kontur        | 24876098 |  319711673 | True                       |
| INDIRIMLI1     | Indirimli Abonman       | 23225287 | 1203422509 | True                       |
| INDIRIMLI2     | Indirimli Tip 2 Kontur  | 19387964 |   76162726 | True                       |
| INDIRIMLI1     | Tam Kontur              | 16973696 |  132078267 | False                      |
| TAM            | Tam Abonman             | 15536268 |  201566515 | True                       |
| INDIRIMLI1     | Indirimli Aktarma       | 14001060 |   95762736 | True                       |
| UCRETSIZ       | Tam Kontur              | 12051747 |   29850828 | False                      |
| INDIRIMLI2     | Indirimli Tip 2 Abonman |  9615448 |   21467554 | True                       |
| INDIRIMLI2     | Indirimli Tip 2 Aktarma |  8714505 |   22799974 | True                       |
| INDIRIMLI1     | Tam Aktarma             |  6879947 |   28418622 | False                      |
| INDIRIMLI2     | Tam Kontur              |  4648234 |    6983496 | False                      |
| PERSONEL       | Tam Kontur              |  4201422 |    4776500 | False                      |
| UCRETSIZ       | Tam Aktarma             |  3706998 |    6399088 | False                      |
| PERSONEL       | Tam Abonman             |  3130968 |    4147697 | False                      |
| TAM            | TekliBilet Tarifeli     |  2317739 |    6797369 | False                      |
| (empty)        | Ucretsiz                |  1878916 |    2570639 | False                      |
| PERSONEL       | Tam Aktarma             |  1021837 |    1071201 | False                      |
| (empty)        | Tam Kontur              |   943346 |    5238573 | False                      |
| INDIRIMLI2     | Tam Aktarma             |   923605 |    1108189 | False                      |
| (empty)        | Indirimli Kontur        |   866301 |    4828309 | False                      |
| (empty)        | Indirimli Aktarma       |   419876 |    1508421 | False                      |
| (empty)        | Tam Aktarma             |   370881 |    1140572 | False                      |

Rows where product_kind and the first word of transaction_type_desc disagree: 61,128,245 (19.3% of rows).

## 5. Empty station and town values by mode (rows)

| road_type   | station_missing   | town_missing   |      rows |
|:------------|:------------------|:---------------|----------:|
| DENİZ       | False             | False          |  13027048 |
| DENİZ       | True              | False          |    333238 |
| OTOYOL      | False             | False          |  17276387 |
| OTOYOL      | True              | False          | 188362330 |
| RAYLI       | False             | False          |  89369836 |
| RAYLI       | False             | True           |   8092272 |
| RAYLI       | True              | False          |    356266 |

## 6. Weather

* central: 15,336 hours (expected 15,336), missing values 0, duplicate hours 0, grid cell 41.01933 N 29.015692 E, 36.0 m; temperature -2.9 to 38.7 °C; hours with precipitation > 0: 2,126; hours with snowfall > 0: 59
* check_asian: 15,336 hours (expected 15,336), missing values 0, duplicate hours 0, grid cell 40.94903 N 29.23077 E, 74.0 m; temperature -3.0 to 40.2 °C; hours with precipitation > 0: 2,310; hours with snowfall > 0: 98
* check_european: 15,336 hours (expected 15,336), missing values 0, duplicate hours 0, grid cell 41.01933 N 28.887304 E, 29.0 m; temperature -2.9 to 38.2 °C; hours with precipitation > 0: 2,056; hours with snowfall > 0: 59

## 7. Calendar

639 days; public holidays 26, half days 5, bridge days 6, school-holiday days 245, days with a special event 23.
