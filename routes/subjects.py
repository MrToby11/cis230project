"""Subjects: list/search, add, edit, delete."""

import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, url_for

from db import execute, get_or_404, query
from helpers import FormData, integrity_message

bp = Blueprint("subjects", __name__, url_prefix="/subjects")


def get_subject(subject_id):
    return get_or_404("SELECT * FROM Subject WHERE subject_id = ?", (subject_id,))


def read_form():
    f = FormData(request.form)
    values = (
        f.text("subject_name", "Subject name", max_len=100),
        f.integer("grade_level", "Grade level", 0, 12),
    )
    return values, f.errors


@bp.route("/")
def list_subjects():
    q = request.args.get("q", "").strip()
    # Part 3 Q11: tutor count and price range for each subject.
    subjects = query(
        """
        SELECT su.subject_id, su.subject_name, su.grade_level,
               COUNT(l.lesson_id) AS tutors_offering,
               MIN(t.hourly_rate) AS lowest_rate,
               MAX(t.hourly_rate) AS highest_rate
        FROM Subject su
        LEFT JOIN Lesson l ON l.subject_id = su.subject_id
        LEFT JOIN Tutor  t ON t.tutor_id   = l.tutor_id
        WHERE su.subject_name LIKE ?
        GROUP BY su.subject_id, su.subject_name, su.grade_level
        ORDER BY su.subject_name, su.grade_level
        """,
        (f"%{q}%",),
    )
    return render_template("subjects/list.html", subjects=subjects, q=q)


@bp.route("/new", methods=["GET", "POST"])
def new():
    if request.method == "POST":
        values, errors = read_form()
        if not errors:
            try:
                execute("INSERT INTO Subject (subject_name, grade_level) VALUES (?, ?)", values)
                flash(f"Added subject {values[0]} {values[1]}.", "success")
                return redirect(url_for(".list_subjects"))
            except sqlite3.IntegrityError as e:
                errors.append(integrity_message(e))
        for error in errors:
            flash(error, "error")
        return render_template("subjects/form.html", subject=None, form=request.form), 400
    return render_template("subjects/form.html", subject=None, form={})


@bp.route("/<int:subject_id>/edit", methods=["GET", "POST"])
def edit(subject_id):
    subject = get_subject(subject_id)
    if request.method == "POST":
        values, errors = read_form()
        if not errors:
            try:
                execute(
                    "UPDATE Subject SET subject_name = ?, grade_level = ? WHERE subject_id = ?",
                    values + (subject_id,),
                )
                flash(f"Saved changes to {values[0]} {values[1]}.", "success")
                return redirect(url_for(".list_subjects"))
            except sqlite3.IntegrityError as e:
                errors.append(integrity_message(e))
        for error in errors:
            flash(error, "error")
        return render_template("subjects/form.html", subject=subject, form=request.form), 400
    return render_template("subjects/form.html", subject=subject, form=dict(subject))


@bp.route("/<int:subject_id>/delete", methods=["POST"])
def delete(subject_id):
    subject = get_subject(subject_id)
    name = f"{subject['subject_name']} {subject['grade_level']}"
    try:
        # The foreign key from Lesson blocks this if any tutor offers the subject.
        execute("DELETE FROM Subject WHERE subject_id = ?", (subject_id,))
    except sqlite3.IntegrityError:
        n = query("SELECT COUNT(*) FROM Lesson WHERE subject_id = ?", (subject_id,), one=True)[0]
        flash(
            f"Can't delete {name}: {n} tutor{'s offer' if n != 1 else ' offers'} it. "
            "Remove it from those tutors' pages first.",
            "error",
        )
        return redirect(url_for(".list_subjects"))
    flash(f"Deleted subject {name}.", "success")
    return redirect(url_for(".list_subjects"))
