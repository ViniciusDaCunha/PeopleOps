WITH facts AS (
    SELECT b.code AS branch, a.scheduled_minutes, a.worked_minutes,
           a.absence_minutes, a.overtime_minutes
    FROM attendance AS a
    JOIN employees AS e ON e.id = a.employee_id
    JOIN branches AS b ON b.id = e.branch_id
), groups AS (
    SELECT NULL AS branch, scheduled_minutes, worked_minutes, absence_minutes, overtime_minutes
    FROM facts
    UNION ALL
    SELECT * FROM facts
)
SELECT branch, COUNT(*) AS records,
       SUM(scheduled_minutes) / 60.0 AS scheduled_hours,
       SUM(worked_minutes) / 60.0 AS worked_hours,
       SUM(absence_minutes) / 60.0 AS absence_hours,
       SUM(overtime_minutes) / 60.0 AS overtime_hours,
       100.0 * SUM(absence_minutes) / NULLIF(SUM(scheduled_minutes), 0) AS absence_rate
FROM groups
GROUP BY branch
ORDER BY branch;
