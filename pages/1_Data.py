"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title(":material/table: Data")
st.caption("Search, sort and browse every country.")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# filter buttons
continents = sorted(df["continent"].dropna().unique())
continent = st.pills("Continent", ["All"] + continents, default="All") or "All"
order = st.segmented_control("Order", ["Most cases", "Most deaths", "A to Z"],
                             default="Most cases") or "Most cases"
search_text = st.text_input("Search a country", placeholder="Type a name", icon=":material/search:")

if search_text:
    df = search_records(conn, "country", search_text)
if continent != "All":
    df = df[df["continent"] == continent]

column, ascending = {"Most cases": ("cases", False), "Most deaths": ("deaths", False),
                     "A to Z": ("country", True)}[order]
df = df.sort_values(column, ascending=ascending)

# totals for whatever is showing
c1, c2, c3 = st.columns(3)
c1.metric("Countries", f"{len(df)} of {count_records(conn)}")
c2.metric("Cases", f"{df['cases'].sum():,.0f}")
c3.metric("Deaths", f"{df['deaths'].sum():,.0f}")
conn.close()

if df.empty:
    st.info("No countries match. Try another search or continent.")
    st.stop()

st.dataframe(df, hide_index=True, width="stretch", height=450,
             column_config={c: c.replace("_", " ").title() for c in df.columns})
st.download_button("Download these rows", df.to_csv(index=False), "covid_data.csv",
                   "text/csv", icon=":material/download:")