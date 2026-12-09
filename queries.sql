-- EduConnect: Part 3 queries (SQLite dialect)
--
-- Run against instance/comp230project.db (built by `python init_db.py`), e.g. in
-- DB Browser for SQLite: Execute SQL tab, paste one query, run it, screenshot the result.
--
-- Only uses SQL covered in Lectures 6-8: SELECT/WHERE (AND, OR, BETWEEN, IN, LIKE, IS NULL),
-- ORDER BY, COUNT/SUM/AVG/MIN/MAX, GROUP BY/HAVING, subqueries (=, IN),
-- inner and outer joins with aliases, and INTERSECT.
--
-- Conventions:
--   * "Today" is taken as 2026-12-08, written as literal dates so results (and screenshots)
--     are reproducible. In the app, these dates are passed in as ? parameters.
--   * Queries for one specific student use an example ID (e.g. student_id = 7).
--     In the app, that literal becomes a ? parameter filled from the page or form.
--   * The student on a payment is found through Session (Payment -> Session -> Student).


-- =====================================================================
-- Q1. Number of sessions booked with each tutor
-- Purpose: shows each tutor's workload, including tutors with no bookings yet
--          (they appear with 0 because of the LEFT JOINs).
-- Used in app: Tutors list page (session count column).
-- Concepts: LEFT JOIN across 3 tables, COUNT, GROUP BY, ORDER BY on two columns.
-- =====================================================================
SELECT t.tutor_id,
       t.tutor_name,
       COUNT(se.session_id) AS total_sessions
FROM Tutor t
LEFT JOIN Lesson  l  ON l.tutor_id   = t.tutor_id
LEFT JOIN Session se ON se.lesson_id = l.lesson_id
GROUP BY t.tutor_id, t.tutor_name
ORDER BY total_sessions DESC, t.tutor_name;


-- =====================================================================
-- Q2. Frequent students: 3 or more sessions in the past month
-- Purpose: identifies the most active students (e.g. for a loyalty discount or a
--          check-in from staff). Change the number in HAVING as needed.
-- Used in app: Reports page.
-- Concepts: JOIN, date range with BETWEEN, GROUP BY, HAVING, COUNT/MIN/MAX.
-- =====================================================================
SELECT st.student_id,
       st.student_name,
       st.student_grade,
       COUNT(se.session_id) AS sessions_past_month,
       MIN(se.date)         AS first_session,
       MAX(se.date)         AS latest_session
FROM Student st
JOIN Session se ON se.student_id = st.student_id
WHERE se.date BETWEEN '2026-11-08' AND '2026-12-08'
GROUP BY st.student_id, st.student_name, st.student_grade
HAVING COUNT(se.session_id) >= 3
ORDER BY sessions_past_month DESC, st.student_name;


-- =====================================================================
-- Q3. Full session schedule with student, tutor, subject and payment status
-- Purpose: the master list of all sessions, readable without looking up IDs.
--          A session with no payment record yet shows NULL for payment_status.
-- Used in app: Sessions list page (and the home page).
-- Concepts: 5-table join (4 inner joins + 1 LEFT JOIN), ORDER BY on two columns.
-- =====================================================================
SELECT se.session_id,
       se.date,
       se.start_time,
       se.end_time,
       st.student_name,
       t.tutor_name,
       su.subject_name,
       su.grade_level,
       se.session_type,
       se.location,
       p.payment_status
FROM Session se
JOIN Student st      ON st.student_id = se.student_id
JOIN Lesson  l       ON l.lesson_id   = se.lesson_id
JOIN Tutor   t       ON t.tutor_id    = l.tutor_id
JOIN Subject su      ON su.subject_id = l.subject_id
LEFT JOIN Payment p  ON p.session_id  = se.session_id
ORDER BY se.date DESC, se.start_time;


-- =====================================================================
-- Q4. Upcoming sessions in the next week
-- Purpose: what's coming up this week, so tutors and staff can prepare.
-- Used in app: Home page "This week" panel.
-- Concepts: 4-table join, date range with BETWEEN.
-- =====================================================================
SELECT se.date,
       se.start_time,
       se.end_time,
       t.tutor_name,
       st.student_name,
       su.subject_name,
       su.grade_level,
       se.session_type,
       se.location
FROM Session se
JOIN Student st ON st.student_id = se.student_id
JOIN Lesson  l  ON l.lesson_id   = se.lesson_id
JOIN Tutor   t  ON t.tutor_id    = l.tutor_id
JOIN Subject su ON su.subject_id = l.subject_id
WHERE se.date BETWEEN '2026-12-08' AND '2026-12-15'
ORDER BY se.date, se.start_time;


-- =====================================================================
-- Q5. Revenue collected per tutor
-- Purpose: how much money each tutor's paid sessions have brought in.
-- Used in app: Reports page.
-- Concepts: 4-table join, WHERE filter, GROUP BY, COUNT/SUM, ORDER BY an aggregate.
-- =====================================================================
SELECT t.tutor_id,
       t.tutor_name,
       COUNT(p.payment_id) AS paid_sessions,
       SUM(p.amount)       AS revenue_collected
FROM Tutor t
JOIN Lesson  l  ON l.tutor_id   = t.tutor_id
JOIN Session se ON se.lesson_id = l.lesson_id
JOIN Payment p  ON p.session_id = se.session_id
WHERE p.payment_status = 'Paid'
GROUP BY t.tutor_id, t.tutor_name
ORDER BY revenue_collected DESC;


-- =====================================================================
-- Q6. Outstanding (Pending) payments with student contact details
-- Purpose: a follow-up list for collecting unpaid balances, oldest first.
-- Used in app: Payments page "Outstanding" view.
-- Concepts: 5-table join, the student reached through Session,
--           WHERE filter, ORDER BY.
-- =====================================================================
SELECT p.payment_id,
       st.student_name,
       st.student_email,
       st.student_phone_number,
       se.date AS session_date,
       t.tutor_name,
       su.subject_name,
       p.amount
FROM Payment p
JOIN Session se ON se.session_id = p.session_id
JOIN Student st ON st.student_id = se.student_id
JOIN Lesson  l  ON l.lesson_id   = se.lesson_id
JOIN Tutor   t  ON t.tutor_id    = l.tutor_id
JOIN Subject su ON su.subject_id = l.subject_id
WHERE p.payment_status = 'Pending'
ORDER BY se.date;


-- =====================================================================
-- Q7. Tutors who charge more than the average hourly rate, and by how much
-- Purpose: identifies the premium-priced tutors compared with the rest.
-- Used in app: Reports page.
-- Concepts: subquery with an aggregate (AVG) in WHERE and in a calculated column.
-- =====================================================================
SELECT tutor_id,
       tutor_name,
       hourly_rate,
       hourly_rate - (SELECT AVG(hourly_rate) FROM Tutor) AS above_average_by
FROM Tutor
WHERE hourly_rate > (SELECT AVG(hourly_rate) FROM Tutor)
ORDER BY hourly_rate DESC;


-- =====================================================================
-- Q8. Sessions booked per subject, most popular first
-- Purpose: shows which subjects are in highest demand (useful for hiring tutors).
-- Used in app: Reports page.
-- Concepts: 3-table join, GROUP BY on several columns, COUNT, ORDER BY an aggregate.
-- =====================================================================
SELECT su.subject_id,
       su.subject_name,
       su.grade_level,
       COUNT(se.session_id) AS sessions_booked
FROM Subject su
JOIN Lesson  l  ON l.subject_id = su.subject_id
JOIN Session se ON se.lesson_id = l.lesson_id
GROUP BY su.subject_id, su.subject_name, su.grade_level
ORDER BY sessions_booked DESC, su.subject_name;


-- =====================================================================
-- Q9. Subjects offered by tutors who teach more than one subject
-- Purpose: lists the versatile tutors and every subject each of them offers.
-- Used in app: Reports page.
-- Concepts: nested subquery with IN, GROUP BY and HAVING inside the subquery, 3-table join.
-- =====================================================================
SELECT t.tutor_name,
       su.subject_name,
       su.grade_level,
       t.hourly_rate
FROM Tutor t
JOIN Lesson  l  ON l.tutor_id    = t.tutor_id
JOIN Subject su ON su.subject_id = l.subject_id
WHERE t.tutor_id IN (SELECT tutor_id
                     FROM Lesson
                     GROUP BY tutor_id
                     HAVING COUNT(*) > 1)
ORDER BY t.tutor_name, su.grade_level;


-- =====================================================================
-- Q10. Lessons a specific student can book (subjects at their grade level)
-- Purpose: when booking a session for a student, only offer tutors who teach a subject
--          at that student's grade, cheapest first.
-- Used in app: Book Session form (the lesson dropdown, filled for the chosen student).
--              In the app, student_id = ? .
-- Concepts: 4-table join including a non-key join condition (grade_level = student_grade),
--           WHERE filter on one student, ORDER BY on two columns.
-- =====================================================================
SELECT l.lesson_id,
       su.subject_name,
       su.grade_level,
       t.tutor_name,
       t.hourly_rate
FROM Student st
JOIN Subject su ON su.grade_level = st.student_grade
JOIN Lesson  l  ON l.subject_id   = su.subject_id
JOIN Tutor   t  ON t.tutor_id     = l.tutor_id
WHERE st.student_id = 1
ORDER BY su.subject_name, t.hourly_rate;


-- =====================================================================
-- Q11. Tutor count and price range for each subject
-- Purpose: for every subject, how many tutors offer it and the cheapest and most
--          expensive hourly rate, so families can compare options. Subjects nobody
--          teaches yet show 0 tutors.
-- Used in app: Subjects list page.
-- Concepts: LEFT JOIN across 3 tables, GROUP BY, COUNT/MIN/MAX.
-- =====================================================================
SELECT su.subject_id,
       su.subject_name,
       su.grade_level,
       COUNT(l.lesson_id) AS tutors_offering,
       MIN(t.hourly_rate) AS lowest_rate,
       MAX(t.hourly_rate) AS highest_rate
FROM Subject su
LEFT JOIN Lesson l ON l.subject_id = su.subject_id
LEFT JOIN Tutor  t ON t.tutor_id   = l.tutor_id
GROUP BY su.subject_id, su.subject_name, su.grade_level
ORDER BY su.subject_name, su.grade_level;


-- =====================================================================
-- Q12. Breakdown of collected payments by payment method
-- Purpose: how students prefer to pay, and how much comes in through each method.
-- Used in app: Reports page.
-- Concepts: WHERE filter, GROUP BY, COUNT/SUM/AVG.
-- =====================================================================
SELECT payment_type,
       COUNT(*)    AS payments,
       SUM(amount) AS total_amount,
       AVG(amount) AS average_amount
FROM Payment
WHERE payment_status = 'Paid'
GROUP BY payment_type
ORDER BY total_amount DESC;


-- =====================================================================
-- Q13. Sessions and revenue at each location
-- Purpose: which locations (Zoom, Google Meet, each library) are used most and how much
--          revenue they bring in, split by online and in person.
-- Used in app: Reports page.
-- Concepts: JOIN, GROUP BY on two columns, COUNT/SUM, ORDER BY on two columns.
-- =====================================================================
SELECT se.session_type,
       se.location,
       COUNT(se.session_id) AS sessions,
       SUM(p.amount)        AS total_billed
FROM Session se
JOIN Payment p ON p.session_id = se.session_id
GROUP BY se.session_type, se.location
ORDER BY se.session_type, sessions DESC;


-- =====================================================================
-- Q14. Scheduling conflicts: overlapping sessions for the same tutor or student
-- Purpose: finds double bookings. Two sessions overlap when each starts before the other ends.
-- Used in app: Book Session form. Before saving, the app runs this check for the new
--              session's tutor, student, date and times, and refuses the booking if it
--              finds a clash.
-- Concepts: joining Session to itself using two aliases (a and b), compound WHERE
--           condition with AND/OR.
-- =====================================================================
SELECT a.session_id AS session_a,
       b.session_id AS session_b,
       a.date,
       a.start_time AS start_a,
       a.end_time   AS end_a,
       b.start_time AS start_b,
       b.end_time   AS end_b,
       la.tutor_id  AS tutor_a,
       lb.tutor_id  AS tutor_b,
       a.student_id AS student_a,
       b.student_id AS student_b
FROM Session a
JOIN Session b  ON b.date = a.date
JOIN Lesson  la ON la.lesson_id = a.lesson_id
JOIN Lesson  lb ON lb.lesson_id = b.lesson_id
WHERE a.session_id < b.session_id
  AND (la.tutor_id = lb.tutor_id OR a.student_id = b.student_id)
  AND a.start_time < b.end_time
  AND b.start_time < a.end_time
ORDER BY a.date, a.start_time;


-- =====================================================================
-- Q15. Sessions with no payment recorded
-- Purpose: sessions that still need a payment entered, with the tutor's rate and the
--          session times needed to work out the charge.
-- Used in app: Record Payment form (the session dropdown; the app works out the amount
--              from the rate and times).
-- Concepts: LEFT JOIN with IS NULL to find unmatched rows, 4-table join.
-- =====================================================================
SELECT se.session_id,
       se.date,
       se.start_time,
       se.end_time,
       st.student_name,
       t.tutor_name,
       t.hourly_rate
FROM Session se
JOIN Student st     ON st.student_id = se.student_id
JOIN Lesson  l      ON l.lesson_id   = se.lesson_id
JOIN Tutor   t      ON t.tutor_id    = l.tutor_id
LEFT JOIN Payment p ON p.session_id  = se.session_id
WHERE p.payment_id IS NULL
ORDER BY se.date;


-- =====================================================================
-- Q16. One student's session history
-- Purpose: a student's full record: what, when, with whom, and whether it's paid.
-- Used in app: Student detail page. In the app, student_id = ? .
-- Concepts: 5-table join with a LEFT JOIN, WHERE filter on one student.
-- =====================================================================
SELECT se.date,
       se.start_time,
       su.subject_name,
       su.grade_level,
       t.tutor_name,
       se.session_type,
       p.amount,
       p.payment_status
FROM Session se
JOIN Lesson  l      ON l.lesson_id   = se.lesson_id
JOIN Tutor   t      ON t.tutor_id    = l.tutor_id
JOIN Subject su     ON su.subject_id = l.subject_id
LEFT JOIN Payment p ON p.session_id  = se.session_id
WHERE se.student_id = 7
ORDER BY se.date, se.start_time;


-- =====================================================================
-- Q17. Students who have had both online and in-person sessions
-- Purpose: shows which students use both formats, e.g. to ask how they compare.
-- Used in app: Reports page.
-- Concepts: INTERSECT of two queries, each a join with a WHERE filter.
-- =====================================================================
SELECT st.student_id, st.student_name
FROM Student st
JOIN Session se ON se.student_id = st.student_id
WHERE se.session_type = 'Online'
INTERSECT
SELECT st.student_id, st.student_name
FROM Student st
JOIN Session se ON se.student_id = st.student_id
WHERE se.session_type = 'In Person'
ORDER BY student_name;
