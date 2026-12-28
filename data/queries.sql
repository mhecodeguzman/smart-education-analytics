-- Average overall score by school
SELECT school_name, ROUND(AVG(overall_average), 2) AS avg_score
FROM student_performance
GROUP BY school_name
ORDER BY avg_score DESC;

-- Count of at-risk students by grade level
SELECT grade_level, COUNT(*) AS at_risk_count
FROM student_performance
WHERE final_status = 'At Risk'
GROUP BY grade_level
ORDER BY grade_level;

-- Attendance summary by school
SELECT school_name,
       ROUND(AVG(attendance_rate), 2) AS avg_attendance,
       MIN(attendance_rate) AS min_attendance,
       MAX(attendance_rate) AS max_attendance
FROM student_performance
GROUP BY school_name;
