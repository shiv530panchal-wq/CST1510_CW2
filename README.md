# 🌍 COVID-19 Tracker

A Python web app for exploring recorded COVID-19 cases and deaths across 231 countries and territories. It downloads data from a public API, stores it in SQLite and presents it through a Streamlit interface with user accounts.

**[▶ Open the live app](https://covid19-cw2.streamlit.app)** · Data from [disease.sh](https://disease.sh/v3/covid-19/countries) · By Shiv Kalpesh Panchal

## Contents

- [Pages](#pages)
- [Tech stack](#tech-stack)
- [Getting started](#getting-started)
- [How it works](#how-it-works)
- [Database](#database)
- [Project structure](#project-structure)
- [Security](#security)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Limitations and future work](#limitations-and-future-work)

## Pages

### 🏠 Home
Shows the world total for cases or deaths and a chart of the top 5, 10 or 20 countries. Choose any country to see its cases, deaths and continent.

### 🔎 Data
Search by country name, filter by continent and order by most cases, most deaths or A to Z. The totals update with your filters, and you can download the visible rows as a CSV file.

### 📊 Dashboard
Select one or more continents to see total cases, total deaths and the death rate. Charts compare the top countries and the continents, and a table lists the highest death rates.

### 💬 Ask AI
Ask questions about the data in a chat. The AI receives a summary (row count, column names, number statistics, continent counts and the first five rows), not the whole table. It may not be able to answer questions about a specific country.

### 🛠️ Manage
Administrators can add a row, change a value or delete a country. Deleting requires a confirmation tick.

## Tech stack

| Tool | Used for |
|---|---|
| Python | Application code |
| Streamlit | Web interface |
| pandas | Cleaning and analysing data |
| SQLite | Storing users and records |
| requests | Calling the data API |
| bcrypt | Hashing passwords |
| openai library | Connecting to Groq |
| pytest | Automated tests |

## Getting started

### Requirements

Python 3, `pip` and Git.

### Install and run

```bash
git clone https://github.com/shiv530panchal-wq/CST1510_CW2.git
cd CST1510_CW2
python -m pip install -r requirements.txt
python load_data.py
streamlit run main.py
```

Run `python fetch_data.py` before `load_data.py` to download fresh figures. Loading replaces the records table, so any manual edits to records are lost.

### Settings

Create `.streamlit/secrets.toml`:

```toml
AI_API_KEY = "your-groq-key"
ADMIN_PASSWORD = "choose-8-or-more-characters"
```

| Key | Purpose |
|---|---|
| `AI_API_KEY` | Turns on Ask AI ([get a Groq key](https://console.groq.com)) |
| `ADMIN_PASSWORD` | Creates the `admin` account |

Both are optional. Never commit this file. On Streamlit Community Cloud, add the same values under **Settings > Secrets**.

### User roles

| Role | Access |
|---|---|
| Visitor | Log in and register only |
| User | Home, Data, Dashboard and Ask AI |
| Admin | All pages, including Manage |

## How it works

```
disease.sh API → fetch_data.py → DATA/raw.csv → SQLite → Streamlit pages
```

1. **Fetch:** `fetch_data.py` requests the data and keeps five columns.
2. **Clean:** blank continents (cruise ships) become **Other**, and rows missing cases or continent are removed.
3. **Store:** the CSV is loaded into the database. This also happens automatically if the records table is empty.
4. **Display:** the pages read from the database and show tables and charts.

### Main classes

| Class | Responsibility |
|---|---|
| `CovidStats` | Calculates the overall death rate and ranks countries by death rate |
| `User` | Stores a username and role, and checks for admin access |

## Database

The database is `DATA/app.db`.

**`users`**

| Column | Description |
|---|---|
| `id` | Unique number |
| `username` | Unique, ignoring upper and lower case |
| `password_hash` | bcrypt hash |
| `role` | `user` or `admin` |

**`records`**

| Column | Description |
|---|---|
| `country` | Country or territory |
| `continent` | Continent, or Other |
| `cases` | Recorded cases |
| `deaths` | Recorded deaths |
| `population` | Population |

## Project structure

```
├── main.py              # home, log in, register and menu
├── pages/
│   ├── 1_Data.py        # search, filter and download
│   ├── 2_Dashboard.py   # figures and charts
│   ├── 3_Manage.py      # add, edit and delete
│   └── 4_Ask_Ai.py      # AI chat
├── app_model/
│   ├── db.py            # database connection
│   ├── schema.py        # users table
│   ├── users.py         # accounts and the User class
│   ├── records.py       # record operations
│   ├── stats.py         # the CovidStats class
│   ├── session.py       # login state and page protection
│   └── ai.py            # AI requests
├── tests/               # automated tests
├── DATA/                # downloaded data and local database
├── .streamlit/          # theme and local secrets
├── fetch_data.py        # downloads the data
├── load_data.py         # fills the database
└── requirements.txt
```

## Security

- **Passwords** are stored as salted bcrypt hashes, never as plain text.
- **SQL injection** is prevented by passing values through placeholders.
- **Column names** are checked against the real table before use.
- **Login errors** do not reveal whether the username or password was wrong.
- **Page access** requires a login, and Manage also checks for the admin role.

## Testing

```bash
python -m pytest
```

The 11 tests use temporary databases and a fake AI client, so they need no internet connection or API key.

| Test | Checks that |
|---|---|
| `test_register_then_login` | A new user can log in |
| `test_wrong_password_is_refused` | A wrong password fails |
| `test_duplicate_username_is_refused` | Usernames are unique, ignoring case |
| `test_password_is_not_stored_as_plain_text` | The password is not saved as typed |
| `test_add_update_delete` | Records can be changed |
| `test_search_finds_a_known_row` | Search returns the matching row |
| `test_unknown_column_is_blocked` | An unsafe column name is rejected |
| `test_summary_mentions_rows_and_columns` | The AI summary describes the data |
| `test_summary_counts_the_categories` | The summary counts categories |
| `test_ask_ai_sends_the_question_and_returns_the_answer` | The AI request and reply work |
| `test_ask_ai_without_a_key_does_not_crash` | A missing key gives a message |

## Troubleshooting

| Problem | Fix |
|---|---|
| `admin` cannot log in | Check `ADMIN_PASSWORD` has at least 8 characters |
| Ask AI reports no key | Add `AI_API_KEY` to your secrets |
| A page shows an error after install | Run `python -m pip install -U streamlit` |

## Limitations and future work

- Figures are only as current and accurate as the source.
- Changes made on the live app may be lost when it restarts.
- Future ideas: a hosted database, stronger input checks, charts over time and tests for `CovidStats`.

## Acknowledgements

Data from disease.sh.