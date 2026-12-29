-- Q10  Is a wave of retirements coming?
-- Technique: latest snapshot per employee, five-year age bands, running share from the oldest band down
WITH bands AS (
    SELECT 5 * (age // 5) AS age_from, count(*) FILTER (gender = 'Female') AS women, count(*) FILTER (gender = 'Male') AS men, count(*) AS employees
    FROM core.fact_staff_month WHERE month_start = DATE '2025-12-01' AND is_leaver = 0 GROUP BY 1
)
SELECT age_from, age_from + 4 AS age_to, women, men, employees,
       round(100 * sum(employees) OVER (ORDER BY age_from DESC) / sum(employees) OVER (), 1) AS this_age_or_older_pct
FROM bands ORDER BY age_from;
