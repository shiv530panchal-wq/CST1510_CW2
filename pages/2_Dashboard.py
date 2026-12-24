"""
pages/2_Dashboard.py - totals and charts, filtered by continent.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.stats import CovidStats

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("There is no data yet.")
    st.stop()

# filters
continents = sorted(df["continent"].dropna().unique())
chosen = st.pills("Continents", continents, selection_mode="multi", default=continents)
measure = st.radio("Show", ["cases", "deaths"], horizontal=True, format_func=str.title)
df = df[df["continent"].isin(chosen)]

if df.empty:
    st.warning("Pick at least one continent.")
    st.stop()

stats = CovidStats(df)

# headline numbers
c1, c2, c3, c4 = st.columns(4)
c1.metric("Countries", len(df))
c2.metric("Total cases", f"{df['cases'].sum():,.0f}")
c3.metric("Total deaths", f"{df['deaths'].sum():,.0f}")
c4.metric("Death rate", f"{stats.death_rate()}%")

# charts: the user chooses the view and how many countries
how_many = st.segmented_control("Countries to show", [5, 10, 20], default=10,
                                format_func=lambda n: f"Top {n}") or 10
top_tab, continent_tab = st.tabs(["Top countries", "By continent"])
with top_tab:
    st.bar_chart(df.nlargest(how_many, measure), x="country", y=measure,
                 horizontal=True, sort=f"-{measure}", color="#2DD4BF")
with continent_tab:
    totals = df.groupby("continent", as_index=False)[measure].sum()
    st.bar_chart(totals, x="continent", y=measure,
                 horizontal=True, sort=f"-{measure}", color="#2DD4BF")

st.subheader("Highest death rates")
st.dataframe(stats.worst_death_rates(how_many), hide_index=True, width="stretch",
             column_config={"country": "Country", "death_rate": "Death rate (%)"})