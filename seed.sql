-- Minimal test data taken from the Part 1 normalization example.
-- Swap this out for the Part 2 sample data (10+ rows per table) when it's ready.

INSERT INTO Tutor (tutor_id, SIN_number, tutor_name, tutor_date_of_birth, tutor_email, tutor_phone_number, hourly_rate)
VALUES (1, '123-456-789', 'Connor Vooys', '2002-06-02', 'connor@yahoo.ca', '604-604-6044', 25.00);

INSERT INTO Subject (subject_id, subject_name, grade_level)
VALUES (1, 'Physics', 11);

INSERT INTO Student (student_id, student_name, student_grade, student_date_of_birth, student_email, student_phone_number)
VALUES (1, 'Charles Chan', 11, '2010-06-24', 'charles@gmail.com', '778-604-9844'),
       (2, 'Charlie Tran', 10, '2011-11-02', 'charlie@gmail.com', '604-324-2994');

INSERT INTO Lesson (lesson_id, tutor_id, subject_id)
VALUES (1, 1, 1);

INSERT INTO Session (session_id, lesson_id, student_id, session_type, location, date, start_time, end_time)
VALUES (1, 1, 1, 'Online',    'Zoom',           '2026-12-01', '15:00', '16:30'),
       (2, 1, 1, 'Online',    'Zoom',           '2026-12-07', '15:00', '16:30'),
       (3, 1, 2, 'In Person', 'Sardis Library', '2026-12-10', '19:00', '20:00');

INSERT INTO Payment (payment_id, session_id, student_id, payment_date, amount, payment_type, payment_status)
VALUES (1, 1, 1, '2026-12-01', 37.50, 'E-transfer', 'Complete'),
       (2, 2, 1, '2026-12-07', 37.50, 'E-transfer', 'Complete'),
       (3, 3, 2, '2026-12-10', 25.00, 'E-transfer', 'Pending');
