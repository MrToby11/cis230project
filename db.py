"""Database helper: one SQLite connection per request, foreign keys always on."""

import os
import sqlite3

from flask import abort, g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("COMP230PROJECT_DB", os.path.join(BASE_DIR, "instance", "comp230project.db"))


def get_db():
    if "db" not in g:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        # SQLite doesn't enforce FKs unless this is set on every connection.
        conn.execute("PRAGMA foreign_keys = ON;")
        g.db = conn
    return g.db


def close_db(exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def query(sql, params=(), one=False):
    """Run a SELECT and return all rows (or the first row / None with one=True)."""
    cur = get_db().execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows


def get_or_404(sql, params=()):
    """Run a SELECT for a single record; respond with 404 Not Found if it doesn't exist."""
    row = query(sql, params, one=True)
    if row is None:
        abort(404)
    return row


def execute(sql, params=()):
    """Run one INSERT/UPDATE/DELETE and commit it. Returns the cursor (for lastrowid).

    On failure (e.g. sqlite3.IntegrityError from a FK, UNIQUE or CHECK constraint) the
    change is rolled back and the exception is re-raised for the route to report.
    """
    db = get_db()
    try:
        cur = db.execute(sql, params)
        db.commit()
        return cur
    except sqlite3.Error:
        db.rollback()
        raise


def transaction():
    """Use as `with transaction() as db:` to run several statements that succeed or fail together."""
    return get_db()  # sqlite3 connections commit on success and roll back on an exception in a with-block
