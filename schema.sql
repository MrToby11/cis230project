-- EduConnect schema (SQLite dialect)
-- Converted from the groupmate's Part 2 script (project.sql, MySQL dialect).
-- Changes from project.sql:
--   * CREATE DATABASE / USE removed (in SQLite the database is the file).
--   * INT PRIMARY KEY -> INTEGER PRIMARY KEY AUTOINCREMENT. Only the exact spelling
--     "INTEGER PRIMARY KEY" auto-assigns IDs in SQLite; with INT, an insert without
--     an ID stores NULL as the key.
--   * DROP TABLE IF EXISTS (children first) so the script can be re-run.
--   * Added UNIQUE (tutor_id, subject_id) on Lesson and UNIQUE (subject_name, grade_level) on Subject.
--   * Dropped Payment.student_id: it was a transitive dependency (payment -> session -> student).
--     A payment's student is found through its Session. No session_status column (group decision).
-- SQLite accepts the VARCHAR/DECIMAL/DATE/TIME type names but does not enforce lengths.
-- Dates are stored as 'YYYY-MM-DD' text and times as 'HH:MM:SS' text.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Payment;
DROP TABLE IF EXISTS Session;
DROP TABLE IF EXISTS Lesson;
DROP TABLE IF EXISTS Subject;
DROP TABLE IF EXISTS Student;
DROP TABLE IF EXISTS Tutor;

CREATE TABLE Tutor (
    tutor_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    SIN_number          CHAR(11)     NOT NULL UNIQUE,
    tutor_name          VARCHAR(100) NOT NULL,
    tutor_date_of_birth DATE         NOT NULL,
    tutor_email         VARCHAR(100) NOT NULL UNIQUE,
    tutor_phone_number  VARCHAR(15)  NOT NULL,
    hourly_rate         DECIMAL(6,2) NOT NULL,
    CHECK (hourly_rate > 0)
);

CREATE TABLE Student (
    student_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name          VARCHAR(100) NOT NULL,
    student_grade         INT          NOT NULL,   -- 0 = Kindergarten
    student_date_of_birth DATE         NOT NULL,
    student_email         VARCHAR(100) NOT NULL UNIQUE,
    student_phone_number  VARCHAR(15)  NOT NULL,
    CHECK (student_grade BETWEEN 0 AND 12)
);

CREATE TABLE Subject (
    subject_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_name VARCHAR(100) NOT NULL,
    grade_level  INT          NOT NULL,
    CHECK (grade_level BETWEEN 0 AND 12),
    UNIQUE (subject_name, grade_level)
);

-- A lesson is "tutor offers subject".
CREATE TABLE Lesson (
    lesson_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    tutor_id   INT NOT NULL,
    subject_id INT NOT NULL,
    FOREIGN KEY (tutor_id)   REFERENCES Tutor(tutor_id),
    FOREIGN KEY (subject_id) REFERENCES Subject(subject_id),
    UNIQUE (tutor_id, subject_id)
);

CREATE TABLE Session (
    session_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    lesson_id    INT          NOT NULL,
    student_id   INT          NOT NULL,
    session_type VARCHAR(20)  NOT NULL,
    location     VARCHAR(150) NOT NULL,
    date         DATE         NOT NULL,   -- 'YYYY-MM-DD'
    start_time   TIME         NOT NULL,   -- 'HH:MM:SS'
    end_time     TIME         NOT NULL,   -- 'HH:MM:SS'
    FOREIGN KEY (lesson_id)  REFERENCES Lesson(lesson_id),
    FOREIGN KEY (student_id) REFERENCES Student(student_id),
    CHECK (session_type IN ('Online', 'In Person')),
    CHECK (end_time > start_time)
);

CREATE TABLE Payment (
    payment_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id     INT          NOT NULL UNIQUE,   -- 1:1 with Session
    payment_date   DATE,                           -- NULL while Pending
    amount         DECIMAL(8,2) NOT NULL,
    payment_type   VARCHAR(20),                    -- NULL while Pending
    payment_status VARCHAR(20)  NOT NULL,
    FOREIGN KEY (session_id) REFERENCES Session(session_id),
    CHECK (amount > 0),
    CHECK (payment_type IN ('Cash', 'Card', 'E-Transfer')),
    CHECK (payment_status IN ('Paid', 'Pending'))
);
