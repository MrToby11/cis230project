"""Tutors: list/search, add, view, edit, delete. Lessons (which subjects a tutor offers)
are managed from the tutor's detail page."""

import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, url_for

from db import execute, get_or_404, query, transaction
from helpers import FormData, integrity_message

bp = Blueprint("tutors", __name__, url_prefix="/tutors")


def get_tutor(tutor_id):
    return get_or_404("SELECT * FROM Tutor WHERE tutor_id = ?", (tutor_id,))


def all_subjects():
    return query("SELECT subject_id, subject_name, grade_level FROM Subject ORDER BY subject_name, grade_level")


def count_tutor_sessions(tutor_id):
    return query(
        """
        SELECT COUNT(*) FROM Session se
        JOIN Lesson l ON l.lesson_id = se.lesson_id
        WHERE l.tutor_id = ?
        """,
        (tutor_id,),
        one=True,
    )[0]


def read_form():
    """Validate the submitted tutor form. Returns (values tuple, list of errors)."""
    f = FormData(request.form)
    values = (
        f.sin("SIN_number", "SIN"),
        f.text("tutor_name", "Name", max_len=100),
        f.date("tutor_date_of_birth", "Date of birth", not_future=True),
        f.email("tutor_email", "Email"),
        f.text("tutor_phone_number", "Phone number", max_len=15),
        f.money("hourly_rate", "Hourly rate"),
    )
    return values, f, f.errors


@bp.route("/")
def list_tutors():
    q = request.args.get("q", "").strip()
    # Session counts per tutor follow Part 3 Q1 (LEFT JOINs so tutors with 0 still appear).
    tutors = query(
        """
        SELECT t.tutor_id, t.tutor_name, t.tutor_email, t.tutor_phone_number, t.hourly_rate,
               COUNT(DISTINCT l.lesson_id) AS subject_count,
               COUNT(se.session_id)        AS session_count
        FROM Tutor t
        LEFT JOIN Lesson  l  ON l.tutor_id   = t.tutor_id
        LEFT JOIN Session se ON se.lesson_id = l.lesson_id
        WHERE t.tutor_name LIKE ?
        GROUP BY t.tutor_id
        ORDER BY t.tutor_name
        """,
        (f"%{q}%",),
    )
    return render_template("tutors/list.html", tutors=tutors, q=q)


@bp.route("/new", methods=["GET", "POST"])
def new():
    subjects = all_subjects()
    if request.method == "POST":
        values, f, errors = read_form()
        # Part 1 assumption: every tutor must offer at least one lesson when their account is set up.
        subject = f.choice("subject_id", "First subject", [s["subject_id"] for s in subjects])
        if not errors:
            try:
                # Tutor and their first lesson are saved together, or not at all.
                with transaction() as db:
                    cur = db.execute(
                        """
                        INSERT INTO Tutor (SIN_number, tutor_name, tutor_date_of_birth,
                                           tutor_email, tutor_phone_number, hourly_rate)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        values,
                    )
                    tutor_id = cur.lastrowid
                    db.execute("INSERT INTO Lesson (tutor_id, subject_id) VALUES (?, ?)", (tutor_id, subject))
                flash(f"Added tutor {values[1]}.", "success")
                return redirect(url_for(".detail", tutor_id=tutor_id))
            except sqlite3.IntegrityError as e:
                errors.append(integrity_message(e))
        for error in errors:
            flash(error, "error")
        return render_template("tutors/form.html", tutor=None, form=request.form, subjects=subjects), 400
    return render_template("tutors/form.html", tutor=None, form={}, subjects=subjects)


@bp.route("/<int:tutor_id>")
def detail(tutor_id):
    tutor = get_tutor(tutor_id)
    lessons = query(
        """
        SELECT l.lesson_id, su.subject_id, su.subject_name, su.grade_level,
               COUNT(se.session_id) AS session_count
        FROM Lesson l
        JOIN Subject su      ON su.subject_id = l.subject_id
        LEFT JOIN Session se ON se.lesson_id  = l.lesson_id
        WHERE l.tutor_id = ?
        GROUP BY l.lesson_id
        ORDER BY su.subject_name, su.grade_level
        """,
        (tutor_id,),
    )
    offered = {l["subject_id"] for l in lessons}
    available = [s for s in all_subjects() if s["subject_id"] not in offered]
    session_count = sum(l["session_count"] for l in lessons)
    return render_template(
        "tutors/detail.html", tutor=tutor, lessons=lessons, available=available,
        session_count=session_count,
    )


@bp.route("/<int:tutor_id>/edit", methods=["GET", "POST"])
def edit(tutor_id):
    tutor = get_tutor(tutor_id)
    if request.method == "POST":
        values, f, errors = read_form()
        if not errors:
            try:
                execute(
                    """
                    UPDATE Tutor
                    SET SIN_number = ?, tutor_name = ?, tutor_date_of_birth = ?,
                        tutor_email = ?, tutor_phone_number = ?, hourly_rate = ?
                    WHERE tutor_id = ?
                    """,
                    values + (tutor_id,),
                )
                flash(f"Saved changes to {values[1]}. Payments already recorded keep their amounts.", "success")
                return redirect(url_for(".detail", tutor_id=tutor_id))
            except sqlite3.IntegrityError as e:
                errors.append(integrity_message(e))
        for error in errors:
            flash(error, "error")
        return render_template("tutors/form.html", tutor=tutor, form=request.form, subjects=[]), 400
    return render_template("tutors/form.html", tutor=tutor, form=dict(tutor), subjects=[])


@bp.route("/<int:tutor_id>/delete", methods=["POST"])
def delete(tutor_id):
    tutor = get_tutor(tutor_id)
    n = count_tutor_sessions(tutor_id)
    if n:
        flash(
            f"Can't delete {tutor['tutor_name']}: {n} session{'s have' if n != 1 else ' has'} been booked "
            "with them. Delete those sessions (and their payments) first.",
            "error",
        )
        return redirect(url_for(".detail", tutor_id=tutor_id))
    try:
        # No sessions, so the tutor's lessons can go with them.
        with transaction() as db:
            db.execute("DELETE FROM Lesson WHERE tutor_id = ?", (tutor_id,))
            db.execute("DELETE FROM Tutor WHERE tutor_id = ?", (tutor_id,))
    except sqlite3.IntegrityError as e:
        flash(integrity_message(e), "error")
        return redirect(url_for(".detail", tutor_id=tutor_id))
    flash(f"Deleted tutor {tutor['tutor_name']} and the subjects they offered.", "success")
    return redirect(url_for(".list_tutors"))


@bp.route("/<int:tutor_id>/lessons", methods=["POST"])
def add_lesson(tutor_id):
    tutor = get_tutor(tutor_id)
    f = FormData(request.form)
    subject = f.choice("subject_id", "Subject", [s["subject_id"] for s in all_subjects()])
    if not f.errors:
        try:
            execute("INSERT INTO Lesson (tutor_id, subject_id) VALUES (?, ?)", (tutor_id, subject))
            flash(f"{tutor['tutor_name']} now offers that subject.", "success")
        except sqlite3.IntegrityError as e:
            f.errors.append(integrity_message(e))
    for error in f.errors:
        flash(error, "error")
    return redirect(url_for(".detail", tutor_id=tutor_id))


@bp.route("/<int:tutor_id>/lessons/<int:lesson_id>/delete", methods=["POST"])
def delete_lesson(tutor_id, lesson_id):
    tutor = get_tutor(tutor_id)
    lesson = get_or_404(
        """
        SELECT l.lesson_id, su.subject_name, su.grade_level
        FROM Lesson l JOIN Subject su ON su.subject_id = l.subject_id
        WHERE l.lesson_id = ? AND l.tutor_id = ?
        """,
        (lesson_id, tutor_id),
    )
    subject = f"{lesson['subject_name']} {lesson['grade_level']}"
    remaining = query("SELECT COUNT(*) FROM Lesson WHERE tutor_id = ?", (tutor_id,), one=True)[0]
    if remaining <= 1:
        flash(
            f"Can't remove {subject}: every tutor must offer at least one subject. "
            "Add another subject first, or delete the tutor.",
            "error",
        )
        return redirect(url_for(".detail", tutor_id=tutor_id))
    try:
        # The foreign key from Session blocks this if sessions were booked for this lesson.
        execute("DELETE FROM Lesson WHERE lesson_id = ?", (lesson_id,))
        flash(f"{tutor['tutor_name']} no longer offers {subject}.", "success")
    except sqlite3.IntegrityError:
        n = query("SELECT COUNT(*) FROM Session WHERE lesson_id = ?", (lesson_id,), one=True)[0]
        flash(
            f"Can't remove {subject}: {n} session{'s were' if n != 1 else ' was'} booked for it. "
            "Delete those sessions first.",
            "error",
        )
    return redirect(url_for(".detail", tutor_id=tutor_id))
