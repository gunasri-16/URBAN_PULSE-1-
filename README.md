# Urban Pulse: Citizen Complaint Intelligence & Resolution Analytics

An end-to-end analytics project on 100,000 NYC 311 service requests: API extraction, cleaning, MySQL storage, analysis and a Streamlit dashboard.

## Problem
311 data is large, incomplete and hard to explore. This project shows request types, agency workload, demand timing, location and recorded time to closure.

## Pipeline
NYC Open Data API → pandas cleaning → MySQL staging and publish → Streamlit dashboard

Data source: [NYC 311 Service Requests](https://data.cityofnewyork.us/resource/erm2-nwe9.json)

## Tools
Python, pandas, requests, matplotlib, MySQL, SQLAlchemy, Streamlit

## Files
| File | Purpose |
|---|---|
| `URBAN_pulse.ipynb` | API extraction, cleaning, statistics |
| `mysql.ipynb` | Staging load, row-count check, publish |
| `app.py` | Dashboard with 15 analyst tasks and SQL |
| `schema.sql` | MySQL table definition |
| `data_raw_sample.csv` | Raw extracted data |
| `urban_pulse_cleaned.csv` | Cleaned data |
| `requirements.txt` | Python libraries |
| `screenshots/` | Dashboard images |

## How to run
1. Install: `pip install -r requirements.txt`
2. Optional: run `URBAN_pulse.ipynb` to rebuild the data. This fetches newer records, so results will differ.
3. In MySQL, run `schema.sql` to create the database and table, then run `mysql.ipynb`.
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

## Insights and recommendations
- **Demand is concentrated:** illegal parking and heat / hot water make up 31% of requests, so staffing should be planned around them first.
- **Two agencies carry most of the work:** NYPD and HPD receive 72% of requests, so their backlogs are worth tracking separately.
- **Brooklyn is busiest:** it has 32% of requests. Compare requests per resident before judging its performance.
- **Heat / hot water is large and slow:** its median is 64.85 hours, against 2.91 hours overall, so it should be a winter priority.
- **Plumbing is also slow:** its median is 66.89 hours across 606 closed requests.
- **A few long cases raise the average:** the mean is 19.91 hours and the median 2.91, so the median shows a typical case better.
- **Long cases need review:** 9,653 durations are above the 56.45-hour IQR limit. They are flagged and kept.

## Limitations
- About 10 days of data cannot show monthly or seasonal trends.
- Open requests have no duration, so resolution times lean towards quicker cases.
- Recorded closure does not show citizen satisfaction.
- A new API extraction will give different results.

## Future work
- Collect a full year to study seasonal demand.
- Schedule automatic refresh with API retries.
- Compare boroughs per 1,000 residents.

