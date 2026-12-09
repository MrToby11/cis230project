"""Sessions: list/filter, book, reschedule, delete."""

import sqlite3
from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from db import execute, get_or_404, query
from helpers import SESSION_TYPES, FormData, integrity_message

bp = Blueprint("sessions", __name__, url_prefix="/sessions")


def lessons_for_student(student, include_lesson_id=None):
    """Part 3 Q10: lessons whose subject is at the student's grade level, cheapest first.

    include_lesson_id keeps a session's current lesson in the list when editing, even if
    the student's grade has changed since it was booked.
    """
    return query(
        """
        SELECT l.lesson_id, l.tutor_id, su.subject_name, su.grade_level,
               t.tutor_name, t.hourly_rate
        FROM Lesson l
        JOIN Subject su ON su.subject_id = l.subject_id
        JOIN Tutor   t  ON t.tutor_id    = l.tutor_id
        WHERE su.grade_level = ? OR l.lesson_id = ?
        ORDER BY su.subject_name, t.hourly_rate
        """,
        (student["student_grade"], include_lesson_id or -1),
    )


def find_conflicts(day, start, end, tutor_id, student_id, exclude_session_id=None):
    """Part 3 Q14, for one proposed session: other sessions on the same day that overlap it
    and share its tutor or its student. Two sessions overlap when each starts before the other ends."""
    return query(
        """
        SELECT se.session_id, se.start_time, se.end_time, l.tutor_id, se.student_id,
               t.tutor_name, st.student_name
        FROM Session se
        JOIN Lesson  l  ON l.lesson_id   = se.lesson_id
        JOIN Tutor   t  ON t.tutor_id    = l.tutor_id
        JOIN Student st ON st.student_id = se.student_id
        WHERE se.date = ?
          AND se.start_time < ? AND ? < se.end_time
          AND (l.tutor_id = ? OR se.student_id = ?)
          AND se.session_id <> ?
        """,
        (day, end, start, tutor_id, student_id, exclude_session_id or -1),
    )


def locations():
    """Locations used before, offered as suggestions in the form."""
    return [r[0] for r in query("SELECT DISTINCT location FROM Session ORDER BY location")]


def read_form(student, lessons, exclude_session_id=None):
    """Validate the booking form. Returns (values tuple for the INSERT/UPDATE, list of errors)."""
    f = FormData(request.form)
    lesson_id = f.choice("lesson_id", "Lesson", [l["lesson_id"] for l in lessons])
    session_type = f.choice("session_type", "Session type", SESSION_TYPES)
    location = f.text("location", "Location", max_len=150)
    day = f.date("date", "Date")
    start = f.time("start_time", "Start time")
    end = f.time("end_time", "End time")
    if start and end and end <= start:
        f.errors.append("End time must be after the start time.")
    if not f.errors:
        tutor_id = next(l["tutor_id"] for l in lessons if l["lesson_id"] == lesson_id)
        for c in find_conflicts(day, start, end, tutor_id, student["student_id"], exclude_session_id):
            who = c["tutor_name"] if c["tutor_id"] == tutor_id else c["student_name"]
            f.errors.append(
                f"Double booking: {who} already has session #{c['session_id']} on {day} "
                f"from {c['start_time'][:5]} to {c['end_time'][:5]}."
            )
    values = (lesson_id, student["student_id"], session_type, location, day, start, end)
    return values, f.errors


@bp.route("/")
def list_sessions():
    student_id = request.args.get("student_id", type=int)
    tutor_id = request.args.get("tutor_id", type=int)
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")

    # Build the WHERE clause from fixed pieces only; every value goes in as a ? parameter.
    where, params = [], []
    if student_id:
        where.append("se.student_id = ?")
        params.append(student_id)
    if tutor_id:
        where.append("l.tutor_id = ?")
        params.append(tutor_id)
    for value, condition in ((date_from, "se.date >= ?"), (date_to, "se.date <= ?")):
        if value:
            try:
                params.append(date.fromisoformat(value).isoformat())
                where.append(condition)
            except ValueError:
                flash(f"Ignored the date filter {value!r}: dates look like 2026-12-10.", "error")

    # Part 3 Q3: full session schedule.
    sql = """
        SELECT se.session_id, se.date, se.start_time, se.end_time,
               st.student_id, st.student_name, t.tutor_id, t.tutor_name,
               su.subject_name, su.grade_level, se.session_type, se.location,
               p.payment_id, p.payment_status
        FROM Session se
        JOIN Student st     ON st.student_id = se.student_id
        JOIN Lesson  l      ON l.lesson_id   = se.lesson_id
        JOIN Tutor   t      ON t.tutor_id    = l.tutor_id
        JOIN Subject su     ON su.subject_id = l.subject_id
        LEFT JOIN Payment p ON p.session_id  = se.session_id
    """
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY se.date DESC, se.start_time"

    return render_template(
        "sessions/list.html",
        sessions=query(sql, params),
        students=query("SELECT student_id, student_name FROM Student ORDER BY student_name"),
        tutors=query("SELECT tutor_id, tutor_name FROM Tutor ORDER BY tutor_name"),
        filters={"student_id": student_id, "tutor_id": tutor_id, "date_from": date_from, "date_to": date_to},
    )


@bp.route("/new", methods=["GET", "POST"])
def new():
    student_id = request.values.get("student_id", type=int)
    if not student_id:
        # Step 1: choose the student, so the lesson list can be limited to their grade.
        students = query("SELECT student_id, student_name, student_grade FROM Student ORDER BY student_name")
        return render_template("sessions/choose_student.html", students=students)

    student = get_or_404("SELECT * FROM Student WHERE student_id = ?", (student_id,))
    lessons = lessons_for_student(student)
    if request.method == "POST":
        values, errors = read_form(student, lessons)
        if not errors:
            try:
                execute(
                    """
                    INSERT INTO Session (lesson_id, student_id, session_type, location,
                                         date, start_time, end_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    values,
                )
                flash(f"Booked a session for {student['student_name']} on {values[4]}.", "success")
                return redirect(url_for("students.detail", student_id=student_id))
            except sqlite3.IntegrityError as e:
                errors.append(integrity_message(e))
        for error in errors:
            flash(error, "error")
        return render_template(
            "sessions/form.html", session=None, student=student, lessons=lessons,
            form=request.form, session_types=SESSION_TYPES, locations=locations(), payment=None,
        ), 400
    return render_template(
        "sessions/form.html", session=None, student=student, lessons=lessons,
        form={}, session_types=SESSION_TYPES, locations=locations(), payment=None,
    )


@bp.route("/<int:session_id>/edit", methods=["GET", "POST"])
def edit(session_id):
    session = get_or_404("SELECT * FROM Session WHERE session_id = ?", (session_id,))
    student = get_or_404("SELECT * FROM Student WHERE student_id = ?", (session["student_id"],))
    lessons = lessons_for_student(student, include_lesson_id=session["lesson_id"])
    payment = query("SELECT * FROM Payment WHERE session_id = ?", (session_id,), one=True)
    if request.method == "POST":
        values, errors = read_form(student, lessons, exclude_session_id=session_id)
        if not errors:
            try:
                execute(
                    """
                    UPDATE Session
                    SET lesson_id = ?, student_id = ?, session_type = ?, location = ?,
                        date = ?, start_time = ?, end_time = ?
                    WHERE session_id = ?
                    """,
                    values + (session_id,),
                )
                flash(f"Saved changes to session #{session_id}.", "success")
                return redirect(url_for("students.detail", student_id=student["student_id"]))
            except sqlite3.IntegrityError as e:
                errors.append(integrity_message(e))
        for error in errors:
            flash(error, "error")
        return render_template(
            "sessions/form.html", session=session, student=student, lessons=lessons,
            form=request.form, session_types=SESSION_TYPES, locations=locations(), payment=payment,
        ), 400
    return render_template(
        "sessions/form.html", session=session, student=student, lessons=lessons,
        form=dict(session), session_types=SESSION_TYPES, locations=locations(), payment=payment,
    )


@bp.route("/<int:session_id>/delete", methods=["POST"])
def delete(session_id):
    get_or_404("SELECT session_id FROM Session WHERE session_id = ?", (session_id,))
    try:
        # The foreign key from Payment blocks this if the session has a payment recorded.
        execute("DELETE FROM Session WHERE session_id = ?", (session_id,))
    except sqlite3.IntegrityError:
        flash(
            f"Can't delete session #{session_id}: it has a payment recorded. "
            "Delete the payment first if you really want to remove this session.",
            "error",
        )
        return redirect(url_for(".edit", session_id=session_id))
    flash(f"Deleted session #{session_id}.", "success")
    return redirect(url_for(".list_sessions"))
