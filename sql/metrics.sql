, groups AS (
    SELECT NULL AS branch, employee_id, scheduled_minutes, worked_minutes,
           absence_minutes, overtime_minutes FROM facts
    UNION ALL
    SELECT branch, employee_id, scheduled_minutes, worked_minutes,
           absence_minutes, overtime_minutes FROM facts
)
SELECT branch, COUNT(*) AS records,
       COUNT(DISTINCT employee_id) AS employees_with_records,
       SUM(scheduled_minutes) / 60.0 AS scheduled_hours,
       SUM(worked_minutes) / 60.0 AS worked_hours,
       SUM(absence_minutes) / 60.0 AS absence_hours,
       SUM(overtime_minutes) / 60.0 AS overtime_hours,
       100.0 * SUM(absence_minutes) / NULLIF(SUM(scheduled_minutes), 0) AS absence_rate
FROM groups
GROUP BY branch
ORDER BY branch;
