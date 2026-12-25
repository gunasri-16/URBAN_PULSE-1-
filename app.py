import os

import pandas as pd
import streamlit as st
from sqlalchemy import bindparam, create_engine, text
from sqlalchemy.engine import URL

st.set_page_config(page_title="Urban Pulse", layout="wide")

# Filtered rows that every query reads from. Hours come from the dates,
# so capped values stored in the table are ignored.
BASE = """
WITH f AS (
  SELECT *, CASE WHEN closed_date >= created_date
      THEN TIMESTAMPDIFF(SECOND, created_date, closed_date) / 3600.0 END AS hours
  FROM service_requests
  WHERE DATE(created_date) BETWEEN :start AND :end
    AND borough IN :boroughs AND complaint_type IN :types
)
"""


def median_by(column, extra=""):
    return f""", r AS (
  SELECT {column}, hours,
    ROW_NUMBER() OVER (PARTITION BY {column} ORDER BY hours) AS rn,
    COUNT(*) OVER (PARTITION BY {column}) AS n
  FROM f WHERE hours IS NOT NULL
)
SELECT {column}, AVG(hours) AS median_hours, MAX(n) AS closed_requests
FROM r WHERE rn IN (FLOOR((n + 1) / 2), FLOOR((n + 2) / 2))
GROUP BY {column} {extra}"""


def count_by(column, extra="ORDER BY requests DESC"):
    return f"SELECT {column}, COUNT(*) AS requests FROM f GROUP BY {column} {extra}"


# name: (SQL, chart type or None)
QUERIES = {
    "1. Total distinct requests": ("SELECT COUNT(DISTINCT unique_key) AS requests FROM f", None),
    "2. Top 10 complaint types": (count_by("complaint_type", "ORDER BY requests DESC LIMIT 10"), "bar"),
    "3. Agency workload": (count_by("agency"), "bar"),
    "4. Requests by borough": (count_by("borough"), "bar"),
    "5. Monthly trend": ("SELECT DATE_FORMAT(created_date, '%Y-%m') AS period, COUNT(*) AS requests FROM f GROUP BY period ORDER BY period", "bar"),
    "6. Demand by weekday and hour": ("SELECT DAYNAME(created_date) AS weekday, HOUR(created_date) AS hour, COUNT(*) AS requests FROM f GROUP BY weekday, hour", None),
    "7. Status distribution": (count_by("status"), "bar"),
    "8. Resolution statistics": ("SELECT COUNT(hours) AS n, AVG(hours) AS mean, MIN(hours) AS min, MAX(hours) AS max, STDDEV_SAMP(hours) AS std FROM f", None),
    "9. Median hours by complaint type": (median_by("complaint_type", "ORDER BY median_hours DESC"), None),
    "10. Median hours by agency": (median_by("agency", "ORDER BY median_hours DESC"), "bar"),
    "11. IQR outliers": ("SELECT hours FROM f WHERE hours IS NOT NULL", None),
    "12. Skewness and distribution": ("SELECT hours FROM f WHERE hours IS NOT NULL", None),
    "13. Geographic concentration": ("SELECT latitude, longitude FROM f WHERE latitude BETWEEN 40.4 AND 41.0 AND longitude BETWEEN -74.3 AND -73.7", None),
    "14. Closure rate by borough": ("SELECT borough, 100.0 * COUNT(closed_date) / COUNT(*) AS closure_pct, COUNT(*) AS requests FROM f GROUP BY borough ORDER BY closure_pct DESC", "bar"),
    "15. High volume and slow": (median_by("complaint_type", "HAVING MAX(n) >= 500 ORDER BY median_hours DESC"), None),
}


@st.cache_resource
def get_engine():
    return create_engine(URL.create(
        "mysql+mysqlconnector",
        username=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        database=os.getenv("MYSQL_DATABASE", "urban_pulse_db_3"),
    ))


@st.cache_data(ttl=600)
def run(sql, params=None):
    query = text(sql)
    if params:
        query = query.bindparams(bindparam("boroughs", expanding=True),
                                 bindparam("types", expanding=True))
    return pd.read_sql(query, get_engine(), params=params)


st.title("Urban Pulse: NYC 311 requests")

try:
    limits = run("SELECT MIN(DATE(created_date)) AS a, MAX(DATE(created_date)) AS b FROM service_requests")
    boroughs = run("SELECT DISTINCT borough FROM service_requests ORDER BY borough")["borough"].tolist()
    types = run("SELECT DISTINCT complaint_type FROM service_requests ORDER BY complaint_type")["complaint_type"].tolist()
except Exception as error:
    st.error(f"Could not read from MySQL. Check that it is running and MYSQL_PASSWORD is set.\n\n{error}")
    st.stop()

first, last = pd.to_datetime(limits.loc[0, ["a", "b"]]).dt.date
dates = st.sidebar.date_input("Created between", (first, last), min_value=first, max_value=last)
chosen_boroughs = st.sidebar.multiselect("Borough", boroughs, placeholder="All boroughs")
chosen_types = st.sidebar.multiselect("Complaint type", types, placeholder="All types")
if len(dates) != 2:
    st.info("Choose an end date.")
    st.stop()

params = {"start": dates[0], "end": dates[1],
          "boroughs": chosen_boroughs or boroughs, "types": chosen_types or types}

kpi = run(BASE + """
SELECT COUNT(DISTINCT unique_key) AS total, COUNT(closed_date) AS closed,
  COUNT(*) AS total_rows, COUNT(hours) AS valid,
  SUM(CASE WHEN hours > 72 THEN 1 ELSE 0 END) AS slow
FROM f""", params).loc[0]
if kpi["total_rows"] == 0:
    st.warning("No requests match these filters.")
    st.stop()

median = run(BASE + median_by("g").replace("FROM f WHERE", "FROM (SELECT 1 AS g, hours FROM f) AS x WHERE"), params)
median = median["median_hours"].iloc[0] if not median.empty else None
valid = int(kpi["valid"])
cols = st.columns(5)
cols[0].metric("Total requests", f"{int(kpi['total']):,}")
cols[1].metric("Recorded closure", f"{kpi['closed'] / kpi['total_rows']:.1%}")
cols[2].metric("Open requests", f"{int(kpi['total_rows'] - kpi['closed']):,}")
cols[3].metric("Median resolution (h)", f"{median:.2f}" if valid else "n/a")
cols[4].metric("Over 72 hours", f"{float(kpi['slow']) / valid:.1%}" if valid else "n/a")

name = st.selectbox("Analyst task", list(QUERIES))
sql, chart = QUERIES[name]
result = run(BASE + sql, params)

if result.empty:
    st.warning("No data for this task with these filters.")
elif name.startswith("11"):
    h = result["hours"].astype(float)
    q1, q3 = h.quantile([0.25, 0.75])
    upper = q3 + 1.5 * (q3 - q1)
    st.write(f"Upper limit: {upper:.2f} hours. Outliers: {(h > upper).sum():,} of {len(h):,}.")
elif name.startswith("12"):
    h = result["hours"].astype(float)
    st.write(f"Skewness: {h.skew():.2f}")
    bins = pd.cut(h, range(0, int(h.max()) + 13, 12), right=False)
    counts = bins.value_counts(sort=False)
    counts.index = [int(i.left) for i in counts.index]
    st.bar_chart(counts, x_label="Hours (12-hour bins)", y_label="Requests")
elif name.startswith("13"):
    st.map(result.astype(float))
else:
    if chart == "bar":
        st.bar_chart(result, x=result.columns[0], y=result.columns[1])
    st.dataframe(result, hide_index=True)

with st.expander("SQL used"):
    st.code(BASE + sql, language="sql")
with st.expander("Filtered records (first 100)"):
    st.dataframe(run(BASE + "SELECT * FROM f LIMIT 100", params), hide_index=True)