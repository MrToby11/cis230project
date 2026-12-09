"""Form validation, display filters and small shared helpers."""

import re
from datetime import date, datetime

# Allowed values, matching the CHECK constraints in schema.sql.
SESSION_TYPES = ["Online", "In Person"]
PAYMENT_STATUSES = ["Paid", "Pending"]
PAYMENT_TYPES = ["Cash", "Card", "E-Transfer"]

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
SIN_RE = re.compile(r"^\d{3}-\d{3}-\d{3}$")


class FormData:
    """Reads and checks fields from a submitted form, collecting readable error messages.

    Each method returns the cleaned value (or None) and appends to self.errors if the
    value is missing or invalid, so a route can check every field and report all problems at once.
    """

    def __init__(self, form):
        self.form = form
        self.errors = []

    def _raw(self, name):
        return (self.form.get(name) or "").strip()

    def text(self, name, label, required=True, max_len=None):
        value = self._raw(name)
        if not value:
            if required:
                self.errors.append(f"{label} is required.")
            return None
        if max_len and len(value) > max_len:
            self.errors.append(f"{label} must be at most {max_len} characters.")
        return value

    def email(self, name, label):
        value = self.text(name, label, max_len=100)
        if value and not EMAIL_RE.match(value):
            self.errors.append(f"{label} doesn't look like a valid email address.")
        return value

    def sin(self, name, label):
        value = self.text(name, label)
        if value and not SIN_RE.match(value):
            self.errors.append(f"{label} must be in the format 123-456-789.")
        return value

    def integer(self, name, label, low=None, high=None):
        value = self._raw(name)
        if not value:
            self.errors.append(f"{label} is required.")
            return None
        try:
            number = int(value)
        except ValueError:
            self.errors.append(f"{label} must be a whole number.")
            return None
        if (low is not None and number < low) or (high is not None and number > high):
            self.errors.append(f"{label} must be between {low} and {high}.")
        return number

    def money(self, name, label, required=True):
        value = self._raw(name)
        if not value:
            if required:
                self.errors.append(f"{label} is required.")
            return None
        try:
            amount = round(float(value), 2)
        except ValueError:
            self.errors.append(f"{label} must be a number, like 25.00.")
            return None
        if amount <= 0:
            self.errors.append(f"{label} must be more than 0.")
        return amount

    def date(self, name, label, required=True, not_future=False):
        value = self._raw(name)
        if not value:
            if required:
                self.errors.append(f"{label} is required.")
            return None
        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            self.errors.append(f"{label} must be a date like 2026-12-10.")
            return None
        if not_future and parsed > date.today():
            self.errors.append(f"{label} can't be in the future.")
        return parsed.isoformat()

    def time(self, name, label):
        """Return the time as 'HH:MM:SS' (how times are stored); browsers send 'HH:MM'."""
        value = self._raw(name)
        if not value:
            self.errors.append(f"{label} is required.")
            return None
        for fmt in ("%H:%M", "%H:%M:%S"):
            try:
                return datetime.strptime(value, fmt).strftime("%H:%M:%S")
            except ValueError:
                pass
        self.errors.append(f"{label} must be a time like 15:30.")
        return None

    def choice(self, name, label, options, required=True):
        """Value must be one of options (compared as strings). Returns the matching option."""
        value = self._raw(name)
        if not value:
            if required:
                self.errors.append(f"Please choose a {label.lower()}.")
            return None
        for option in options:
            if str(option) == value:
                return option
        self.errors.append(f"That {label.lower()} isn't a valid choice.")
        return None


# Friendly messages for UNIQUE constraint failures, keyed by SQLite's column list.
UNIQUE_MESSAGES = {
    "Student.student_email": "Another student already uses that email address.",
    "Tutor.tutor_email": "Another tutor already uses that email address.",
    "Tutor.SIN_number": "Another tutor already has that SIN.",
    "Subject.subject_name, Subject.grade_level": "That subject already exists at that grade level.",
    "Lesson.tutor_id, Lesson.subject_id": "This tutor already offers that subject.",
    "Payment.session_id": "That session already has a payment recorded.",
}


def integrity_message(error):
    """Turn a sqlite3.IntegrityError into a message a user can act on."""
    text = str(error)
    if text.startswith("UNIQUE constraint failed: "):
        return UNIQUE_MESSAGES.get(text.split(": ", 1)[1], "That record already exists.")
    if text.startswith("FOREIGN KEY"):
        return "That change would break a link between records, so it was blocked."
    if text.startswith("CHECK constraint failed"):
        return "One of the values isn't allowed (" + text.split(": ", 1)[-1] + ")."
    return "The database refused the change: " + text


def hours_between(start, end):
    """Length in hours between two 'HH:MM:SS' times on the same day."""
    fmt = "%H:%M:%S"
    return (datetime.strptime(end, fmt) - datetime.strptime(start, fmt)).seconds / 3600


def amount_due(hourly_rate, start, end):
    """What a session costs: tutor's hourly rate x session length, rounded to cents."""
    return round(float(hourly_rate) * hours_between(start, end), 2)


# ---- Jinja display filters (registered in app.py) ----

def money(value):
    """25 -> '25.00'. SQLite stores whole-number amounts as integers."""
    return "" if value is None else f"{float(value):.2f}"


def grade_label(value):
    """0 -> 'K', otherwise the grade number."""
    return "" if value is None else ("K" if int(value) == 0 else str(value))


def hm(value):
    """'15:00:00' -> '15:00'."""
    return "" if not value else str(value)[:5]


def cell(value):
    """Display any query result value: floats to 2 decimals, None as a dash."""
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.2f}"
    return value
