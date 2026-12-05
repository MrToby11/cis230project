"""EduConnect prototype: Flask + SQLite (raw SQL, no ORM)."""

import os
import sqlite3

from flask import Flask, render_template

from db import DB_PATH, close_db, query

app = Flask(__name__)
app.teardown_appcontext(close_db)

TABLES = ["Student", "Tutor", "Subject", "Lesson", "Session", "Payment"]


@app.route("/")
def index():
    status = {"db_path": DB_PATH, "ok": False, "error": None, "fk": None, "counts": []}

    if not os.path.exists(DB_PATH):
        status["error"] = "Database file not found. Run `python init_db.py` first."
        return render_template("index.html", status=status, sessions=[])

    try:
        status["fk"] = query("PRAGMA foreign_keys;", one=True)[0] == 1
        # Table names come from the fixed list above, never from user input.
        status["counts"] = [
            (t, query(f"SELECT COUNT(*) FROM {t};", one=True)[0]) for t in TABLES
        ]
        sessions = query(
            """
            SELECT se.session_id, se.date, se.start_time, se.end_time,
                   se.session_type, se.location,
                   st.student_name, t.tutor_name,
                   su.subject_name, su.grade_level,
                   p.payment_status
            FROM Session se
            JOIN Student st ON st.student_id = se.student_id
            JOIN Lesson  l  ON l.lesson_id   = se.lesson_id
            JOIN Tutor   t  ON t.tutor_id    = l.tutor_id
            JOIN Subject su ON su.subject_id = l.subject_id
            LEFT JOIN Payment p ON p.session_id = se.session_id
            ORDER BY se.date, se.start_time;
            """
        )
        status["ok"] = True
    except sqlite3.Error as e:
        status["error"] = f"SQLite error: {e}"
        sessions = []

    return render_template("index.html", status=status, sessions=sessions)


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    # Local development only. On the server, run under Gunicorn.
    app.run(host="127.0.0.1", port=5000, debug=True)
