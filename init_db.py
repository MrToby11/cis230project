"""Build (or rebuild) the SQLite database from schema.sql and seed.sql.

Usage:
    python init_db.py            # create the DB; refuses to overwrite an existing one
    python init_db.py --reset    # drop everything and rebuild from scratch
"""

import os
import sqlite3
import sys

from db import DB_PATH

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def run_script(conn, filename):
    with open(os.path.join(BASE_DIR, filename), encoding="utf-8") as f:
        conn.executescript(f.read())


def main():
    reset = "--reset" in sys.argv
    if os.path.exists(DB_PATH) and not reset:
        print(f"{DB_PATH} already exists. Use --reset to rebuild it.")
        sys.exit(1)

    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        run_script(conn, "schema.sql")
        run_script(conn, "seed.sql")
        conn.commit()
    finally:
        conn.close()
    print(f"Database ready at {DB_PATH}")


if __name__ == "__main__":
    main()
