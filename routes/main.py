"""Home page, diagnostics page and health check."""

import os
import sqlite3
from datetime import date, timedelta

from flask import Blueprint, render_template

from db import DB_PATH, query

bp = Blueprint("main", __name__)

TABLES = ["Student", "Tutor", "Subject", "Lesson", "Session", "Payment"]


@bp.route("/")
def index():
    today = date.today()
    # Part 3 Q4: upcoming sessions in the next week.
    upcoming = query(
        """
        SELECT se.session_id, se.date, se.start_time, se.end_time,
               t.tutor_name, st.student_name, su.subject_name, su.grade_level,
               se.session_type, se.location
        FROM Session se
        JOIN Student st ON st.student_id = se.student_id
        JOIN Lesson  l  ON l.lesson_id   = se.lesson_id
        JOIN Tutor   t  ON t.tutor_id    = l.tutor_id
        JOIN Subject su ON su.subject_id = l.subject_id
        WHERE se.date BETWEEN ? AND ?
        ORDER BY se.date, se.start_time
        """,
        (today.isoformat(), (today + timedelta(days=7)).isoformat()),
    )
    outstanding = query(
        "SELECT COUNT(*) AS n, SUM(amount) AS total FROM Payment WHERE payment_status = 'Pending'",
        one=True,
    )
    recent = query(
        """
        SELECT se.session_id, se.date, se.start_time, se.end_time,
               st.student_name, t.tutor_name, su.subject_name, su.grade_level
        FROM Session se
        JOIN Student st ON st.student_id = se.student_id
        JOIN Lesson  l  ON l.lesson_id   = se.lesson_id
        JOIN Tutor   t  ON t.tutor_id    = l.tutor_id
        JOIN Subject su ON su.subject_id = l.subject_id
        WHERE se.date < ?
        ORDER BY se.date DESC, se.start_time DESC
        LIMIT 5
        """,
        (today.isoformat(),),
    )
    # Table names come from the fixed list above, never from user input.
    counts = [(t, query(f"SELECT COUNT(*) FROM {t}", one=True)[0]) for t in TABLES]
    return render_template(
        "index.html", today=today, upcoming=upcoming, outstanding=outstanding,
        recent=recent, counts=counts,
    )


@bp.route("/status")
def status():
    """Diagnostics: is the database there, and are foreign keys enforced?"""
    status = {"db_path": DB_PATH, "ok": False, "error": None, "fk": None, "counts": []}
    if not os.path.exists(DB_PATH):
        status["error"] = "Database file not found. Run `python init_db.py` first."
        return render_template("status.html", status=status)
    try:
        status["fk"] = query("PRAGMA foreign_keys;", one=True)[0] == 1
        status["counts"] = [(t, query(f"SELECT COUNT(*) FROM {t};", one=True)[0]) for t in TABLES]
        status["ok"] = True
    except sqlite3.Error as e:
        status["error"] = f"SQLite error: {e}"
    return render_template("status.html", status=status)


@bp.route("/health")
def health():
    return {"status": "ok"}
