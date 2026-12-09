CREATE DATABASE IF NOT EXISTS EduConnect;
USE Educonnect;
     CREATE TABLE Tutor (
    tutor_id INT PRIMARY KEY,
    SIN_number CHAR(11) NOT NULL UNIQUE,
    tutor_name VARCHAR(100) NOT NULL,
    tutor_date_of_birth DATE NOT NULL,
    tutor_email VARCHAR(100) NOT NULL UNIQUE,
    tutor_phone_number VARCHAR(15) NOT NULL,
    hourly_rate DECIMAL(6,2) NOT NULL,
    CHECK (hourly_rate > 0)
);

CREATE TABLE Student (
    student_id INT PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    student_grade INT NOT NULL,
    student_date_of_birth DATE NOT NULL,
    student_email VARCHAR(100) NOT NULL UNIQUE,
    student_phone_number VARCHAR(15) NOT NULL,
    CHECK (student_grade BETWEEN 0 AND 12)
);

CREATE TABLE Subject (
    subject_id INT PRIMARY KEY,
    subject_name VARCHAR(100) NOT NULL,
    grade_level INT NOT NULL,
    CHECK (grade_level BETWEEN 0 AND 12)
);

		CREATE TABLE Lesson (
    lesson_id INT PRIMARY KEY,
    tutor_id INT NOT NULL,
    subject_id INT NOT NULL,
    FOREIGN KEY (tutor_id) REFERENCES Tutor(tutor_id),
    FOREIGN KEY (subject_id) REFERENCES Subject(subject_id)
);

CREATE TABLE Session (
    session_id INT PRIMARY KEY,
    lesson_id INT NOT NULL,
    student_id INT NOT NULL,
    session_type VARCHAR(20) NOT NULL,
    location VARCHAR(150) NOT NULL,
    date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    FOREIGN KEY (lesson_id) REFERENCES Lesson(lesson_id),
    FOREIGN KEY (student_id) REFERENCES Student(student_id),
    CHECK (session_type IN ('Online', 'In Person')),
    CHECK (end_time > start_time)
);

CREATE TABLE Payment (
    payment_id INT PRIMARY KEY,
    session_id INT NOT NULL UNIQUE,
    student_id INT NOT NULL,
    payment_date DATE,
    amount DECIMAL(8,2) NOT NULL,
    payment_type VARCHAR(20),
    payment_status VARCHAR(20) NOT NULL,
    FOREIGN KEY (session_id) REFERENCES Session(session_id),
    FOREIGN KEY (student_id) REFERENCES Student(student_id),
    CHECK (amount > 0),
    CHECK (payment_type IN ('Cash', 'Card', 'E-Transfer')),
    CHECK (payment_status IN ('Paid', 'Pending'))
);

INSERT INTO Tutor VALUES
(1, '000-000-001', 'Connor Smith', '1995-04-12', 'connor@example.com', '604-555-0101', 25.00),
(2, '000-000-002', 'Emma Wilson', '1998-06-15', 'emma@example.com', '604-555-0102', 30.00),
(3, '000-000-003', 'James Brown', '1994-03-20', 'james@example.com', '604-555-0103', 35.00),
(4, '000-000-004', 'Olivia Taylor', '1997-08-10', 'olivia@example.com', '604-555-0104', 28.00),
(5, '000-000-005', 'Daniel Lee', '1996-01-25', 'daniel@example.com', '604-555-0105', 40.00),
(6, '000-000-006', 'Sophia Martin', '1999-09-18', 'sophia@example.com', '604-555-0106', 22.00),
(7, '000-000-007', 'Lucas Clark', '1993-11-05', 'lucas@example.com', '604-555-0107', 45.00),
(8, '000-000-008', 'Mia Anderson', '1998-07-14', 'mia@example.com', '604-555-0108', 32.00),
(9, '000-000-009', 'Noah Singh', '1995-12-22', 'noah@example.com', '604-555-0109', 27.00),
(10, '000-000-010', 'Ava Thomas', '2000-02-16', 'ava@example.com', '604-555-0110', 24.00);


SELECT * FROM Tutor;

INSERT INTO Student VALUES
(1, 'Charles Miller', 11, '2010-03-15', 'charles@example.com', '604-555-0121'),
(2, 'Emily Davis', 10, '2011-05-20', 'emily@example.com', '604-555-0122'),
(3, 'Ryan Wilson', 12, '2009-07-12', 'ryan@example.com', '604-555-0123'),
(4, 'Sarah Brown', 8, '2013-09-18', 'sarah@example.com', '604-555-0124'),
(5, 'Arjun Singh', 9, '2012-02-25', 'arjun@example.com', '604-555-0125'),
(6, 'Isabella Lee', 7, '2014-04-10', 'isabella@example.com', '604-555-0126'),
(7, 'Ethan Clark', 11, '2010-06-22', 'ethan@example.com', '604-555-0127'),
(8, 'Grace Martin', 10, '2011-08-14', 'grace@example.com', '604-555-0128'),
(9, 'Oliver Taylor', 6, '2015-01-19', 'oliver@example.com', '604-555-0129'),
(10, 'Amelia Thomas', 12, '2009-11-08', 'amelia@example.com', '604-555-0130');
SELECT * FROM Student;

INSERT INTO Subject VALUES
(1, 'Mathematics', 11),
(2, 'English', 10),
(3, 'Physics', 12),
(4, 'Science', 8),
(5, 'Mathematics', 9),
(6, 'English', 7),
(7, 'Chemistry', 11),
(8, 'Science', 10),
(9, 'Mathematics', 6),
(10, 'Biology', 12);
SELECT * FROM Subject;


INSERT INTO Lesson VALUES
(1, 1, 1),
(2, 2, 2),
(3, 3, 3),
(4, 4, 4),
(5, 5, 5),
(6, 6, 6),
(7, 7, 7),
(8, 8, 8),
(9, 9, 9),
(10, 10, 10),
(11, 1, 5),
(12, 2, 6),
(13, 3, 4),
(14, 7, 8),
(15, 9, 1);
SELECT * FROM Lesson;

INSERT INTO Session VALUES
(1, 1, 1, 'Online', 'Zoom', '2026-12-01', '09:00:00', '10:00:00'),
(2, 2, 2, 'In Person', 'Abbotsford Library', '2026-12-01', '15:00:00', '16:00:00'),
(3, 3, 3, 'Online', 'Google Meet', '2026-12-01', '16:00:00', '17:00:00'),
(4, 4, 4, 'In Person', 'Chilliwack Library', '2026-12-02', '15:00:00', '16:00:00'),
(5, 5, 5, 'Online', 'Zoom', '2026-12-02', '16:00:00', '17:00:00'),
(6, 6, 6, 'Online', 'Google Meet', '2026-12-02', '17:00:00', '18:00:00'),
(7, 7, 7, 'In Person', 'Surrey Library', '2026-12-03', '15:00:00', '16:30:00'),
(8, 8, 8, 'Online', 'Zoom', '2026-12-03', '16:00:00', '17:00:00'),
(9, 9, 9, 'In Person', 'Abbotsford Library', '2026-12-03', '17:00:00', '18:00:00'),
(10, 10, 10, 'Online', 'Zoom', '2026-12-04', '15:00:00', '16:00:00'),
(11, 11, 5, 'Online', 'Google Meet', '2026-12-04', '16:00:00', '17:00:00'),
(12, 12, 6, 'In Person', 'Surrey Library', '2026-12-04', '17:00:00', '18:00:00'),
(13, 13, 4, 'Online', 'Zoom', '2026-12-05', '10:00:00', '11:00:00'),
(14, 14, 2, 'Online', 'Google Meet', '2026-12-05', '11:00:00', '12:00:00'),
(15, 15, 7, 'In Person', 'Chilliwack Library', '2026-12-05', '13:00:00', '14:00:00'),
(16, 1, 7, 'Online', 'Zoom', '2026-12-06', '10:00:00', '12:00:00'),
(17, 2, 8, 'In Person', 'Abbotsford Library', '2026-12-06', '13:00:00', '14:30:00'),
(18, 3, 10, 'Online', 'Google Meet', '2026-12-06', '15:00:00', '16:00:00'),
(19, 7, 1, 'Online', 'Zoom', '2026-12-07', '16:00:00', '17:00:00'),
(20, 10, 3, 'In Person', 'Surrey Library', '2026-12-07', '17:00:00', '19:00:00');
SELECT * FROM Session;

INSERT INTO Payment VALUES
(1, 1, 1, '2026-12-01', 25.00, 'Card', 'Paid'),
(2, 2, 2, '2026-12-01', 30.00, 'Cash', 'Paid'),
(3, 3, 3, '2026-12-01', 35.00, 'E-Transfer', 'Paid'),
(4, 4, 4, '2026-12-02', 28.00, 'Cash', 'Paid'),
(5, 5, 5, '2026-12-02', 40.00, 'Card', 'Paid'),
(6, 6, 6, '2026-12-02', 22.00, 'E-Transfer', 'Paid'),
(7, 7, 7, '2026-12-03', 67.50, 'Card', 'Paid'),
(8, 8, 8, '2026-12-03', 32.00, 'Card', 'Paid'),
(9, 9, 9, '2026-12-03', 27.00, 'Cash', 'Paid'),
(10, 10, 10, '2026-12-04', 24.00, 'E-Transfer', 'Paid'),
(11, 11, 5, '2026-12-04', 25.00, 'Card', 'Paid'),
(12, 12, 6, '2026-12-04', 30.00, 'Cash', 'Paid'),
(13, 13, 4, '2026-12-05', 35.00, 'E-Transfer', 'Paid'),
(14, 14, 2, '2026-12-05', 45.00, 'Card', 'Paid'),
(15, 15, 7, '2026-12-05', 27.00, 'Cash', 'Paid'),
(16, 16, 7, '2026-12-06', 50.00, 'Card', 'Paid'),
(17, 17, 8, '2026-12-06', 45.00, 'Cash', 'Paid'),
(18, 18, 10, NULL, 35.00, NULL, 'Pending'),
(19, 19, 1, NULL, 45.00, NULL, 'Pending'),
(20, 20, 3, NULL, 48.00, NULL, 'Pending');

SELECT * FROM Payment;

SELECT COUNT(*) FROM Tutor;
SELECT COUNT(*) FROM Student;
SELECT COUNT(*) FROM Subject;
SELECT COUNT(*) FROM Lesson;
SELECT COUNT(*) FROM Session;
SELECT COUNT(*) FROM Payment;

SELECT 'Tutor' AS Table_Name, COUNT(*) AS Total_Records FROM Tutor
UNION ALL
SELECT 'Student', COUNT(*) FROM Student
UNION ALL
SELECT 'Subject', COUNT(*) FROM Subject
UNION ALL
SELECT 'Lesson', COUNT(*) FROM Lesson
UNION ALL
SELECT 'Session', COUNT(*) FROM Session
UNION ALL
SELECT 'Payment', COUNT(*) FROM Payment;

SELECT Tutor.tutor_name, Lesson.lesson_id,
       Subject.subject_name, Subject.grade_level
FROM Lesson
JOIN Tutor ON Lesson.tutor_id = Tutor.tutor_id
JOIN Subject ON Lesson.subject_id = Subject.subject_id;

SELECT Student.student_name,
       Session.session_id,
       Session.session_type,
       Session.date,
       Session.start_time,
       Session.end_time
FROM Session
JOIN Student ON Session.student_id = Student.student_id;

SELECT Payment.payment_id,
       Student.student_name,
       Session.session_id,
       Payment.amount,
       Payment.payment_type,
       Payment.payment_status
FROM Payment
JOIN Student ON Payment.student_id = Student.student_id
JOIN Session ON Payment.session_id = Session.session_id;

SELECT Payment.payment_id,
       Payment.session_id,
       Payment.student_id,
       Session.student_id
FROM Payment
JOIN Session ON Payment.session_id = Session.session_id
WHERE Payment.student_id <> Session.student_id;

SELECT Tutor.tutor_id, Tutor.tutor_name
FROM Tutor
LEFT JOIN Lesson ON Tutor.tutor_id = Lesson.tutor_id
WHERE Lesson.lesson_id IS NULL;

SELECT Session.session_id
FROM Session
LEFT JOIN Payment ON Session.session_id = Payment.session_id
WHERE Payment.payment_id IS NULL;
    
