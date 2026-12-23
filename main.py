"""
main.py - starts the app: home page, log in, register and the top menu.

Run it:  streamlit run main.py
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user, update_role

st.set_page_config(page_title="COVID-19 Tracker", page_icon="🌍", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)

try:
    admin_password = st.secrets["ADMIN_PASSWORD"]
except Exception:          # no secrets file, or no such key
    admin_password = None

if admin_password and get_user(conn, "admin") is None:
    ok, message = register_user(conn, "admin", admin_password)
    if ok:
        update_role(conn, "admin", "admin")


def home():
    """Shortcuts to each page, with the key figures and charts."""
    df = get_all_records(conn)

    st.title("🌍 COVID-19 Tracker")
    st.caption(f"Welcome back, {st.session_state['username']}. Where to next?")

    tiles = [("pages/1_Data.py", "Data", ":material/table:", "Search and sort countries"),
             ("pages/2_Dashboard.py", "Dashboard", ":material/bar_chart:", "Charts and death rates"),
             ("pages/4_Ask_Ai.py", "Ask AI", ":material/chat:", "Questions about the data")]
    for column, (path, label, icon, text) in zip(st.columns(3), tiles):
        with column.container(border=True):
            st.page_link(path, label=f"**{label}**", icon=icon)
            st.caption(text)

    chart, totals = st.columns([3, 1])
    with totals:
        st.metric("Countries", len(df), border=True)
        st.metric("Total cases", f"{df['cases'].sum() / 1e6:,.1f}M", border=True)
        st.metric("Total deaths", f"{df['deaths'].sum() / 1e6:,.2f}M", border=True)
    with chart.container(border=True):
        cases_tab, deaths_tab = st.tabs(["Most cases", "Most deaths"])
        for tab, value in ((cases_tab, "cases"), (deaths_tab, "deaths")):
            tab.bar_chart(df.nlargest(7, value), x="country", y=value)

    if st.sidebar.button("Log out", icon=":material/logout:", width="stretch"):
        log_out()
        st.rerun()


def login():
    """The log in and register screen."""
    about, form = st.columns([3, 2], gap="large")
    with about:
        st.title("🌍 COVID-19 Tracker")
        st.subheader("Country figures at a glance.")
        st.markdown("- Search and sort every country\n- Explore charts and death rates\n- Ask questions about the data")
    with form.container(border=True):
        login_tab, register_tab = st.tabs(["Log in", "Register"])

        with login_tab:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log in")
            if submitted:
                ok, message = login_user(conn, username, password)
                if ok:
                    user = get_user(conn, username.strip())
                    log_in(user[1], user[3])          # the username and role stored in the database
                    st.rerun()
                else:
                    st.error(message)

        with register_tab:
            with st.form("register_form"):
                new_name = st.text_input("Choose a username")
                new_password = st.text_input("Choose a password (8+ characters)", type="password")
                confirm = st.text_input("Confirm password", type="password")
                registered = st.form_submit_button("Register")
            if registered:
                if new_password != confirm:
                    st.error("The two passwords do not match.")
                else:
                    ok, message = register_user(conn, new_name, new_password)
                    if ok:
                        st.success(message)
                    else:
                        st.error(message)

if st.session_state["logged_in"]:
    pages = [
        st.Page(home, title="Home", icon=":material/home:", default=True),
        st.Page("pages/1_Data.py", title="Data", icon=":material/table:"),
        st.Page("pages/2_Dashboard.py", title="Dashboard", icon=":material/bar_chart:"),
        st.Page("pages/4_Ask_Ai.py", title="Ask AI", icon=":material/chat:"),
    ]
    if st.session_state["role"] == "admin":
        pages.append(st.Page("pages/3_Manage.py", title="Manage", icon=":material/edit:"))
else:
    pages = [st.Page(login, title="Log in")]

st.navigation(pages, position="sidebar").run()
conn.close()