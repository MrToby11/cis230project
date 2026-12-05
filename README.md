# cis230project

A project for my CIS 230 class to demonstrate our ability to use databases.

**EduConnect** is a prototype database app for a private tutoring service that connects K–12 students with tutors. It's built with Flask and SQLite, using raw SQL with no ORM.

## Running locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python init_db.py          # builds instance/educonnect.db from schema.sql + seed.sql
python app.py              # dev server at http://127.0.0.1:5000
```

To wipe the database and start over, run `python init_db.py --reset`.

## Running on the server

```bash
gunicorn -w 2 -b 0.0.0.0:8000 app:app
```

There's a systemd unit in `deploy/educonnect.service`. Don't use `python app.py` (the debug server) on a public instance.

## Layout

| File | Purpose |
|---|---|
| `app.py` | Flask routes |
| `db.py` | SQLite connection helper (turns on foreign keys for every connection) |
| `schema.sql` | `CREATE TABLE` statements (SQLite dialect) |
| `seed.sql` | Sample data |
| `init_db.py` | Builds or resets the database |
| `templates/`, `static/` | Jinja templates and CSS |
