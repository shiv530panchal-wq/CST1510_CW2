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
    """The user chooses what the chart shows, then looks up any country."""
    df = get_all_records(conn)

    st.title("🌍 COVID-19 Tracker")
    st.caption(f"Welcome back, {st.session_state['username']}.")

    measure = st.segmented_control("Show me", ["cases", "deaths"], default="cases",
                                   format_func=str.title) or "cases"
    how_many = st.segmented_control("Countries to show", [5, 10, 20], default=10,
                                    format_func=lambda n: f"Top {n}") or 10

    total, count = st.columns(2)
    total.metric(f"World {measure}", f"{df[measure].sum():,.0f}")
    count.metric("Countries", len(df))

    st.bar_chart(df.nlargest(how_many, measure), x="country", y=measure,
                 sort=f"-{measure}", color="#2DD4BF")

    country = st.selectbox("Look up a country", sorted(df["country"].unique()),
                           index=None, placeholder="Start typing a name")
    if country:
        row = df[df["country"] == country].iloc[0]
        c1, c2, c3 = st.columns(3)
        c1.metric("Cases", f"{row['cases']:,.0f}")
        c2.metric("Deaths", f"{row['deaths']:,.0f}")
        c3.metric("Continent", row["continent"])

    if st.sidebar.button("Log out", icon=":material/logout:", width="stretch"):
        log_out()
        st.rerun()


def login():
    """A single centred card for logging in or registering."""
    about, middle = st.columns([1.3, 1], gap="large", vertical_alignment="center")
    with about:
        st.title("Track COVID-19 around the world")
        st.markdown(
            "Explore recorded cases and deaths for countries worldwide.\n\n"
            "📊 Compare countries in clear charts\n\n"
            "🔎 Search and filter the data\n\n"
            "💬 Ask AI questions about the figures"
        )
    with middle.container(border=True):
        st.markdown("<h1 style='text-align:center'>🌍</h1>"
                    "<h2 style='text-align:center'>COVID-19 Tracker</h2>",
                    unsafe_allow_html=True)          # fixed text only, never user input

        choice = st.segmented_control("Account", ["Log in", "Register"], default="Log in",
                                      label_visibility="collapsed", width="stretch")

        if choice == "Register":
            with st.form("register_form", border=False):
                new_name = st.text_input("Username", icon=":material/person:")
                new_password = st.text_input("Password (8+ characters)", type="password",
                                             icon=":material/lock:")
                confirm = st.text_input("Confirm password", type="password", icon=":material/lock:")
                registered = st.form_submit_button("Create account", type="primary", width="stretch")
            if registered:
                if new_password != confirm:
                    st.error("The two passwords do not match.")
                else:
                    ok, message = register_user(conn, new_name, new_password)
                    if ok:
                        st.success(message)
                    else:
                        st.error(message)
        else:
            with st.form("login_form", border=False):
                username = st.text_input("Username", icon=":material/person:")
                password = st.text_input("Password", type="password", icon=":material/lock:")
                submitted = st.form_submit_button("Log in", type="primary", width="stretch")
            if submitted:
                ok, message = login_user(conn, username, password)
                if ok:
                    user = get_user(conn, username.strip())
                    log_in(user[1], user[3])          # the username and role stored in the database
                    st.rerun()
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