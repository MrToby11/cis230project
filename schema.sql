-- EduConnect schema (SQLite dialect)
-- Placeholder based on the Part 1 3NF tables; replace with the final Part 2 script once it's agreed.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Payment;
DROP TABLE IF EXISTS Session;
DROP TABLE IF EXISTS Lesson;
DROP TABLE IF EXISTS Subject;
DROP TABLE IF EXISTS Tutor;
DROP TABLE IF EXISTS Student;

CREATE TABLE Student (
    student_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name          TEXT    NOT NULL,
    student_grade         INTEGER NOT NULL CHECK (student_grade BETWEEN 0 AND 12),  -- 0 = Kindergarten
    student_date_of_birth TEXT    NOT NULL,
    student_email         TEXT    NOT NULL UNIQUE,
    student_phone_number  TEXT
);

CREATE TABLE Tutor (
    tutor_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    SIN_number          TEXT    NOT NULL UNIQUE,
    tutor_name          TEXT    NOT NULL,
    tutor_date_of_birth TEXT    NOT NULL,
    tutor_email         TEXT    NOT NULL UNIQUE,
    tutor_phone_number  TEXT,
    hourly_rate         REAL    NOT NULL CHECK (hourly_rate > 0)
);

CREATE TABLE Subject (
    subject_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_name TEXT    NOT NULL,
    grade_level  INTEGER NOT NULL CHECK (grade_level BETWEEN 0 AND 12),
    UNIQUE (subject_name, grade_level)
);

CREATE TABLE Lesson (
    lesson_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    tutor_id   INTEGER NOT NULL REFERENCES Tutor(tutor_id),
    subject_id INTEGER NOT NULL REFERENCES Subject(subject_id),
    UNIQUE (tutor_id, subject_id)
);

CREATE TABLE Session (
    session_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    lesson_id    INTEGER NOT NULL REFERENCES Lesson(lesson_id),
    student_id   INTEGER NOT NULL REFERENCES Student(student_id),
    session_type TEXT    NOT NULL CHECK (session_type IN ('Online', 'In Person')),
    location     TEXT    NOT NULL,
    date         TEXT    NOT NULL,   -- 'YYYY-MM-DD'
    start_time   TEXT    NOT NULL,   -- 'HH:MM'
    end_time     TEXT    NOT NULL,
    CHECK (end_time > start_time)
);

CREATE TABLE Payment (
    payment_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id     INTEGER NOT NULL UNIQUE REFERENCES Session(session_id),  -- 1:1 with Session
    student_id     INTEGER NOT NULL REFERENCES Student(student_id),         -- per Part 1 doc; transitive via Session
    payment_date   TEXT    NOT NULL,
    amount         REAL    NOT NULL CHECK (amount >= 0),
    payment_type   TEXT    NOT NULL,
    payment_status TEXT    NOT NULL CHECK (payment_status IN ('Complete', 'Pending'))
);
