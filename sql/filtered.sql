WITH scoped_employees AS (
    SELECT e.id, e.employee_code, b.code AS branch
    FROM employees AS e JOIN branches AS b ON b.id = e.branch_id
    WHERE (:branch IS NULL OR b.code = :branch)
), facts AS (
    SELECT e.branch, e.employee_code, a.*
    FROM attendance AS a JOIN scoped_employees AS e ON e.id = a.employee_id
    WHERE (:start IS NULL OR a.work_date >= :start)
      AND (:end IS NULL OR a.work_date <= :end)
)
