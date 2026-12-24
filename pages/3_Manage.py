"""
pages/3_Manage.py - Week 11: add, edit and delete rows.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login
from app_model.users import User

st.set_page_config(page_title="Manage", layout="wide")
require_login()
user = User(st.session_state["username"], st.session_state["role"])
if not user.is_admin():
    st.warning("Only an admin can change the data.")
    st.stop()

st.title(":material/edit: Manage")
st.caption("Add, change or remove records.")
conn = connect_database()

df = get_all_records(conn)
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

add_tab, edit_tab, delete_tab = st.tabs([":material/add: Add", ":material/edit: Edit", ":material/delete: Delete"])

with add_tab:
    with st.form("add_form", border=False):
        values = {}
        for column in columns:
            if is_number[column]:
                values[column] = st.number_input(column.title(), min_value=0, step=1)
            else:
                values[column] = st.text_input(column.title())
        if st.form_submit_button("Add row", type="primary", width="stretch"):
            add_record(conn, values)
            st.success("Row added.")

# show "India" in the lists instead of a row number
names = dict(zip(df["row_id"], df["country"]))

if "message" in st.session_state:
    st.toast(st.session_state.pop("message"), icon=":material/check:")

with edit_tab:
    row_id = st.selectbox("Country to change", list(names), format_func=names.get, key="edit_id")
    column = st.selectbox("What to change", columns, format_func=str.title, key="edit_col")
    current = df.loc[df["row_id"] == row_id, column].iloc[0]
    st.caption(f"Current value: {current}")
    if is_number[column]:
        new_value = st.number_input("New value", min_value=0, step=1, key="edit_number")
    else:
        new_value = st.text_input("New value", key="edit_text")
    if st.button("Save change", type="primary"):
        if update_record(conn, int(row_id), column, new_value):
            st.session_state["message"] = "Saved"
            st.rerun()          # reload so the new value shows
        else:
            st.error("That country no longer exists.")

with delete_tab:
    delete_id = st.selectbox("Country to delete", list(names), format_func=names.get, key="delete_id")
    sure = st.checkbox(f"Yes, delete {names[delete_id]} for good")
    if st.button("Delete", disabled=not sure):
        if delete_record(conn, int(delete_id)):
            st.session_state["message"] = "Deleted"
            st.rerun()          # reload so the country leaves the lists
        else:
            st.error("That country no longer exists.")

conn.close()