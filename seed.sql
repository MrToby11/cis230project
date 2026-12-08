-- EduConnect sample data (SQLite dialect)
-- Taken unchanged from the groupmate's Part 2 script (project.sql); only column lists were added
-- so the inserts keep working if columns are added later. Run after schema.sql.

INSERT INTO Tutor (tutor_id, SIN_number, tutor_name, tutor_date_of_birth, tutor_email, tutor_phone_number, hourly_rate) VALUES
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

INSERT INTO Student (student_id, student_name, student_grade, student_date_of_birth, student_email, student_phone_number) VALUES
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

INSERT INTO Subject (subject_id, subject_name, grade_level) VALUES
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

INSERT INTO Lesson (lesson_id, tutor_id, subject_id) VALUES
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

INSERT INTO Session (session_id, lesson_id, student_id, session_type, location, date, start_time, end_time) VALUES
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

INSERT INTO Payment (payment_id, session_id, student_id, payment_date, amount, payment_type, payment_status) VALUES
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
