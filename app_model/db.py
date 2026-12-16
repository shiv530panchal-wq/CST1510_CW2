"""
db.py - Week 10: how the rest of the project connects to the database.
"""

import sqlite3
from pathlib import Path

DATA_FOLDER = Path(__file__).parent.parent / "DATA"
DB_PATH = DATA_FOLDER / "app.db"


def connect_database(path=DB_PATH):
    """Open the database (created if missing). Fill it from the CSV if it is empty."""
    path.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(path)
    _fill_if_empty(conn)
    return conn


def _fill_if_empty(conn):
    # imported here to avoid circular imports
    from app_model.records import count_records, load_csv
    from app_model.schema import create_user_table
    from app_model.users import migrate_users_file

    create_user_table(conn)

    try:
        has_rows = count_records(conn) > 0
    except sqlite3.OperationalError:   # records table doesn't exist yet
        has_rows = False

    if not has_rows:
        csv_file = DATA_FOLDER / "raw.csv"
        if csv_file.exists():
            load_csv(conn, csv_file)
        users_file = DATA_FOLDER / "users.txt"
        if users_file.exists():
            migrate_users_file(conn, users_file)