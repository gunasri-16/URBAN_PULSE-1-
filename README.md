# Urban Pulse: Citizen Complaint Intelligence & Resolution Analytics

An end-to-end analytics project on 100,000 NYC 311 service requests: API extraction, cleaning, MySQL storage, analysis and a Streamlit dashboard.

## Problem
311 data is large, incomplete and hard to explore. This project shows request types, agency workload, demand timing, location and recorded time to closure.

## Tools
Python, pandas, requests, matplotlib, MySQL, SQLAlchemy, Streamlit

## Files
| File | Purpose |
|---|---|
| `URBAN_pulse.ipynb` | API extraction, cleaning, statistics |
| `mysql.ipynb` | Staging load, row-count check, publish |
| `app.py` | Dashboard with 15 analyst tasks and SQL |
| `schema.sql` | MySQL table definition |
| `urban_pulse_cleaned.csv` | Cleaned data |

## How to run
1. Install: `pip install pandas requests matplotlib streamlit sqlalchemy mysql-connector-python`
2. Run `URBAN_pulse.ipynb`.
3. In MySQL, use database `urban_pulse_db_3`, create the table with `schema.sql`, then run `mysql.ipynb`.
4. Set the `MYSQL_PASSWORD` environment variable.
5. Run `python -m streamlit run app.py`.

## Screenshots
![Dashboard KPIs](screenshots/1_kpis.png)
![Top 10 complaint types](screenshots/2_top10.png)
![Geographic concentration](screenshots/3_map.png)
![High volume and slow](screenshots/4_volume_slow.png)
![Borough filter](screenshots/5_filter.png)

## Key findings
Data covers 10 to 20 December 2026.

- Illegal parking is the top complaint (17,504), followed by heat / hot water (13,557).
- NYPD (41,795) and HPD (29,974) receive the most requests.
- Brooklyn has the most requests (31,657).
- 69.5% of requests have a recorded closed date.
- Median resolution is 2.91 hours and the mean is 19.91 hours.
- 9.4% of valid durations exceed 72 hours.
- Heat / hot water is both high-volume and slow (median 64.85 hours).

## Limitations
- About 10 days of data cannot show monthly or seasonal trends.
- Open requests have no duration, so resolution times lean towards quicker cases.
- Recorded closure does not show citizen satisfaction.
- A new API extraction will give different results.
