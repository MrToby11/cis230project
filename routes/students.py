"""Students: list/search, add, view, edit, delete."""

import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, url_for

from db import execute, get_or_404, query
from helpers import FormData, integrity_message

bp = Blueprint("students", __name__, url_prefix="/students")


def get_student(student_id):
    return get_or_404("SELECT * FROM Student WHERE student_id = ?", (student_id,))


def read_form():
    """Validate the submitted student form. Returns (values tuple, list of errors)."""
    f = FormData(request.form)
    values = (
        f.text("student_name", "Name", max_len=100),
        f.integer("student_grade", "Grade", 0, 12),
        f.date("student_date_of_birth", "Date of birth", not_future=True),
        f.email("student_email", "Email"),
        f.text("student_phone_number", "Phone number", max_len=15),
    )
    return values, f.errors


@bp.route("/")
def list_students():
    q = request.args.get("q", "").strip()
    like = f"%{q}%"
    students = query(
        """
        SELECT st.student_id, st.student_name, st.student_grade,
               st.student_email, st.student_phone_number,
               COUNT(se.session_id) AS session_count
        FROM Student st
        LEFT JOIN Session se ON se.student_id = st.student_id
        WHERE st.student_name LIKE ? OR st.student_email LIKE ?
        GROUP BY st.student_id
        ORDER BY st.student_name
        """,
        (like, like),
    )
    return render_template("students/list.html", students=students, q=q)


@bp.route("/new", methods=["GET", "POST"])
def new():
    if request.method == "POST":
        values, errors = read_form()
        if not errors:
            try:
                cur = execute(
                    """
                    INSERT INTO Student (student_name, student_grade, student_date_of_birth,
                                         student_email, student_phone_number)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    values,
                )
                flash(f"Added student {values[0]}.", "success")
                return redirect(url_for(".detail", student_id=cur.lastrowid))
            except sqlite3.IntegrityError as e:
                errors.append(integrity_message(e))
        for error in errors:
            flash(error, "error")
        return render_template("students/form.html", student=None, form=request.form), 400
    return render_template("students/form.html", student=None, form={})


@bp.route("/<int:student_id>")
def detail(student_id):
    student = get_student(student_id)
    # Part 3 Q16: one student's session history.
    sessions = query(
        """
        SELECT se.session_id, se.date, se.start_time, se.end_time,
               su.subject_name, su.grade_level, t.tutor_name,
               se.session_type, se.location,
               p.payment_id, p.amount, p.payment_status
        FROM Session se
        JOIN Lesson  l      ON l.lesson_id   = se.lesson_id
        JOIN Tutor   t      ON t.tutor_id    = l.tutor_id
        JOIN Subject su     ON su.subject_id = l.subject_id
        LEFT JOIN Payment p ON p.session_id  = se.session_id
        WHERE se.student_id = ?
        ORDER BY se.date, se.start_time
        """,
        (student_id,),
    )
    total_paid = sum(s["amount"] for s in sessions if s["payment_status"] == "Paid")
    total_pending = sum(s["amount"] for s in sessions if s["payment_status"] == "Pending")
    return render_template(
        "students/detail.html", student=student, sessions=sessions,
        total_paid=total_paid, total_pending=total_pending,
    )


@bp.route("/<int:student_id>/edit", methods=["GET", "POST"])
def edit(student_id):
    student = get_student(student_id)
    if request.method == "POST":
        values, errors = read_form()
        if not errors:
            try:
                execute(
                    """
                    UPDATE Student
                    SET student_name = ?, student_grade = ?, student_date_of_birth = ?,
                        student_email = ?, student_phone_number = ?
                    WHERE student_id = ?
                    """,
                    values + (student_id,),
                )
                flash(f"Saved changes to {values[0]}.", "success")
                return redirect(url_for(".detail", student_id=student_id))
            except sqlite3.IntegrityError as e:
                errors.append(integrity_message(e))
        for error in errors:
            flash(error, "error")
        return render_template("students/form.html", student=student, form=request.form), 400
    return render_template("students/form.html", student=student, form=dict(student))


@bp.route("/<int:student_id>/delete", methods=["POST"])
def delete(student_id):
    student = get_student(student_id)
    try:
        # The foreign key from Session blocks this if the student has any sessions.
        execute("DELETE FROM Student WHERE student_id = ?", (student_id,))
    except sqlite3.IntegrityError:
        n = query("SELECT COUNT(*) FROM Session WHERE student_id = ?", (student_id,), one=True)[0]
        flash(
            f"Can't delete {student['student_name']}: they have {n} session{'s' if n != 1 else ''} "
            "on record. Delete those sessions (and their payments) first.",
            "error",
        )
        return redirect(url_for(".detail", student_id=student_id))
    flash(f"Deleted student {student['student_name']}.", "success")
    return redirect(url_for(".list_students"))
