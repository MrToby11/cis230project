"""Reports: runs Part 3 queries straight from queries.sql and shows each result as a table.

Reading the SQL from queries.sql (rather than copying it here) means the page always shows
exactly the queries submitted for Part 3, and each report can display its own SQL.
"""

import os
import re
from datetime import date, timedelta

from flask import Blueprint, render_template

from db import BASE_DIR, get_db

bp = Blueprint("reports", __name__, url_prefix="/reports")

QUERIES_FILE = os.path.join(BASE_DIR, "queries.sql")

# Which Part 3 queries appear on this page, in order. The others are used on the
# list, detail and form pages (each route's code says which query it follows).
REPORT_NUMBERS = [2, 5, 7, 8, 9, 12, 13, 17]

# queries.sql uses fixed dates so its screenshots are reproducible. Here the fixed
# "past month" range in Q2 is swapped for ? parameters filled with the real dates.
Q2_FIXED_RANGE = "BETWEEN '2026-11-08' AND '2026-12-08'"


def load_queries():
    """Parse queries.sql into {number: {"title", "purpose", "sql"}}."""
    with open(QUERIES_FILE, encoding="utf-8") as f:
        text = f.read()
    parts = re.split(r"(?m)^-- Q(\d+)\. (.*)$", text)[1:]
    queries = {}
    for number, title, body in zip(parts[0::3], parts[1::3], parts[2::3]):
        comments = [l[2:].strip() for l in body.splitlines() if l.startswith("--")]
        purpose = []
        for line in comments:
            if line.startswith("Purpose:"):
                purpose.append(line[len("Purpose:"):].strip())
            elif purpose and not re.match(r"^(Used in app|Concepts):", line) and not line.startswith("="):
                purpose.append(line)
            elif purpose:
                break
        sql = "\n".join(l for l in body.splitlines() if l.strip() and not l.lstrip().startswith("--"))
        queries[int(number)] = {"title": title.strip(), "purpose": " ".join(purpose), "sql": sql.strip()}
    return queries


@bp.route("/")
def index():
    queries = load_queries()
    today = date.today()
    reports = []
    for number in REPORT_NUMBERS:
        q = queries[number]
        sql, params = q["sql"], ()
        if number == 2:
            if Q2_FIXED_RANGE not in sql:
                raise RuntimeError(f"Q2 in queries.sql no longer contains {Q2_FIXED_RANGE!r}; update routes/reports.py")
            sql = sql.replace(Q2_FIXED_RANGE, "BETWEEN ? AND ?")
            params = ((today - timedelta(days=30)).isoformat(), today.isoformat())
        cur = get_db().execute(sql, params)
        reports.append({
            "number": number,
            "title": q["title"],
            "purpose": q["purpose"],
            "sql": sql,
            "columns": [d[0] for d in cur.description],
            "rows": cur.fetchall(),
        })
    return render_template("reports.html", reports=reports)
