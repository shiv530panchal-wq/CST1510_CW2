"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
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

# search and sort
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in", get_columns(conn), format_func=str.title)
search_text = right.text_input("Search", placeholder="Type to search", icon=":material/search:")
if search_text:
    df = search_records(conn, search_column, search_text)

left, right = st.columns([2, 1], vertical_alignment="bottom")
sort_column = left.selectbox("Sort by", df.columns, format_func=str.title)
largest_first = right.toggle("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True, width="stretch", height=500,
             column_config={c: c.replace("_", " ").title() for c in df.columns})
conn.close()