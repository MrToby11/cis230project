"""EduConnect prototype: Flask + SQLite (raw SQL, no ORM)."""

import os

from flask import Flask

import helpers
from db import close_db
from routes import main, payments, reports, sessions, students, subjects, tutors

app = Flask(__name__)
# Only used to sign the cookie that carries flash messages. Set SECRET_KEY on the server
# (see deploy/comp230project.service); the fallback is for local development.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-not-secret")
app.teardown_appcontext(close_db)

for module in (main, students, tutors, subjects, sessions, payments, reports):
    app.register_blueprint(module.bp)

app.add_template_filter(helpers.money, "money")
app.add_template_filter(helpers.grade_label, "grade")
app.add_template_filter(helpers.hm, "hm")
app.add_template_filter(helpers.cell, "cell")


if __name__ == "__main__":
    # Local development only. On the server, run under Gunicorn.
    app.run(host="127.0.0.1", port=5000, debug=True)
