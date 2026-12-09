"""Payments: list/filter, record, edit (e.g. mark as paid), delete."""

import sqlite3
from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from db import execute, get_or_404, query
from helpers import PAYMENT_STATUSES, PAYMENT_TYPES, FormData, amount_due, integrity_message

bp = Blueprint("payments", __name__, url_prefix="/payments")


def unpaid_sessions():
    """Part 3 Q15: sessions with no payment recorded, plus what each one costs."""
    rows = query(
        """
        SELECT se.session_id, se.date, se.start_time, se.end_time,
               st.student_name, t.tutor_name, t.hourly_rate
        FROM Session se
        JOIN Student st     ON st.student_id = se.student_id
        JOIN Lesson  l      ON l.lesson_id   = se.lesson_id
        JOIN Tutor   t      ON t.tutor_id    = l.tutor_id
        LEFT JOIN Payment p ON p.session_id  = se.session_id
        WHERE p.payment_id IS NULL
        ORDER BY se.date
        """
    )
    return [
        dict(r, amount_due=amount_due(r["hourly_rate"], r["start_time"], r["end_time"]))
        for r in rows
    ]


def read_payment_fields(f, amount_required=True):
    """Amount, status, and (only when Paid) date and method. Returns a dict."""
    amount = f.money("amount", "Amount", required=amount_required)
    status = f.choice("payment_status", "Status", PAYMENT_STATUSES)
    if status == "Paid":
        payment_date = f.date("payment_date", "Payment date")
        payment_type = f.choice("payment_type", "Payment method", PAYMENT_TYPES)
    else:
        # A pending payment hasn't been made yet, so it has no date or method.
        payment_date = payment_type = None
    return {"amount": amount, "status": status, "date": payment_date, "type": payment_type}


@bp.route("/")
def list_payments():
    status = request.args.get("status", "")
    if status not in PAYMENT_STATUSES:
        status = ""
    # The student is found through Session (Payment -> Session -> Student). With the Pending
    # filter this is Part 3 Q6: outstanding payments with contact details, oldest first.
    payments = query(
        """
        SELECT p.payment_id, p.payment_date, p.amount, p.payment_type, p.payment_status,
               se.session_id, se.date AS session_date,
               st.student_id, st.student_name, st.student_email, st.student_phone_number,
               t.tutor_name, su.subject_name, su.grade_level
        FROM Payment p
        JOIN Session se ON se.session_id = p.session_id
        JOIN Student st ON st.student_id = se.student_id
        JOIN Lesson  l  ON l.lesson_id   = se.lesson_id
        JOIN Tutor   t  ON t.tutor_id    = l.tutor_id
        JOIN Subject su ON su.subject_id = l.subject_id
        WHERE ? = '' OR p.payment_status = ?
        ORDER BY se.date
        """,
        (status, status),
    )
    total = sum(p["amount"] for p in payments)
    return render_template(
        "payments/list.html", payments=payments, status=status, total=total,
        unpaid_count=len(unpaid_sessions()),
    )


@bp.route("/new", methods=["GET", "POST"])
def new():
    sessions = unpaid_sessions()
    if request.method == "POST":
        f = FormData(request.form)
        session_id = f.choice("session_id", "Session", [s["session_id"] for s in sessions])
        fields = read_payment_fields(f, amount_required=False)
        if session_id and fields["amount"] is None and not f.errors:
            # Left blank: charge the tutor's rate x the session length.
            fields["amount"] = next(s["amount_due"] for s in sessions if s["session_id"] == session_id)
        if not f.errors:
            try:
                execute(
                    """
                    INSERT INTO Payment (session_id, payment_date, amount, payment_type, payment_status)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (session_id, fields["date"], fields["amount"], fields["type"], fields["status"]),
                )
                flash(f"Recorded a {fields['status'].lower()} payment of ${fields['amount']:.2f} "
                      f"for session #{session_id}.", "success")
                return redirect(url_for(".list_payments"))
            except sqlite3.IntegrityError as e:
                f.errors.append(integrity_message(e))
        for error in f.errors:
            flash(error, "error")
        return render_template(
            "payments/form.html", payment=None, sessions=sessions, form=request.form,
            statuses=PAYMENT_STATUSES, types=PAYMENT_TYPES,
        ), 400

    # Coming from a "Record payment" link: preselect the session and fill in its amount.
    form = {"payment_status": "Paid", "payment_date": date.today().isoformat()}
    chosen = request.args.get("session_id", type=int)
    for s in sessions:
        if s["session_id"] == chosen:
            form.update(session_id=chosen, amount=f"{s['amount_due']:.2f}")
    return render_template(
        "payments/form.html", payment=None, sessions=sessions, form=form,
        statuses=PAYMENT_STATUSES, types=PAYMENT_TYPES,
    )


def get_payment(payment_id):
    return get_or_404(
        """
        SELECT p.*, se.date AS session_date, se.start_time, se.end_time,
               st.student_id, st.student_name, t.tutor_name, t.hourly_rate
        FROM Payment p
        JOIN Session se ON se.session_id = p.session_id
        JOIN Student st ON st.student_id = se.student_id
        JOIN Lesson  l  ON l.lesson_id   = se.lesson_id
        JOIN Tutor   t  ON t.tutor_id    = l.tutor_id
        WHERE p.payment_id = ?
        """,
        (payment_id,),
    )


@bp.route("/<int:payment_id>/edit", methods=["GET", "POST"])
def edit(payment_id):
    payment = get_payment(payment_id)
    due = amount_due(payment["hourly_rate"], payment["start_time"], payment["end_time"])
    if request.method == "POST":
        f = FormData(request.form)
        fields = read_payment_fields(f)
        if not f.errors:
            try:
                execute(
                    """
                    UPDATE Payment
                    SET payment_date = ?, amount = ?, payment_type = ?, payment_status = ?
                    WHERE payment_id = ?
                    """,
                    (fields["date"], fields["amount"], fields["type"], fields["status"], payment_id),
                )
                flash(f"Saved payment #{payment_id} ({fields['status']}).", "success")
                return redirect(url_for(".list_payments"))
            except sqlite3.IntegrityError as e:
                f.errors.append(integrity_message(e))
        for error in f.errors:
            flash(error, "error")
        return render_template(
            "payments/form.html", payment=payment, due=due, form=request.form,
            statuses=PAYMENT_STATUSES, types=PAYMENT_TYPES,
        ), 400
    form = dict(payment)
    form["amount"] = f"{payment['amount']:.2f}"
    if not form["payment_date"]:
        form["payment_date"] = date.today().isoformat()  # ready for marking as paid
    return render_template(
        "payments/form.html", payment=payment, due=due, form=form,
        statuses=PAYMENT_STATUSES, types=PAYMENT_TYPES,
    )


@bp.route("/<int:payment_id>/delete", methods=["POST"])
def delete(payment_id):
    payment = get_payment(payment_id)
    execute("DELETE FROM Payment WHERE payment_id = ?", (payment_id,))
    flash(f"Deleted payment #{payment_id} for session #{payment['session_id']}. "
          "The session now shows as having no payment.", "success")
    return redirect(url_for(".list_payments"))
