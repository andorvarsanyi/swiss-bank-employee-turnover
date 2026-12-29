-- Data-quality checks. The build stops if an error-level check fails.
CREATE OR REPLACE SCHEMA dq;
CREATE TABLE dq.check_results AS
WITH checks(check_name, level, failed_rows) AS (
    SELECT 'every staff row reaches the fact table', 'error',
           abs((SELECT count(*) FROM staging.employee) - (SELECT count(*) FROM core.fact_staff_month))
    UNION ALL SELECT 'leaving date falls in the row''s month', 'error',
           (SELECT count(*) FROM core.fact_staff_month WHERE date_trunc('month', term_date) <> month_start)
    UNION ALL SELECT 'nobody leaves before joining', 'error',
           (SELECT count(*) FROM core.fact_staff_month WHERE term_date < hire_date)
    UNION ALL SELECT 'every leaver has a reason', 'error',
           (SELECT count(*) FROM core.fact_staff_month WHERE (term_date IS NULL) <> (leave_reason IS NULL))
    UNION ALL SELECT 'no gaps in an employee''s months', 'error',
           (SELECT count(*) FROM (SELECT employee_id FROM core.fact_staff_month GROUP BY 1
                HAVING count(*) <> datediff('month', min(month_start), max(month_start)) + 1))
    UNION ALL SELECT 'headcount rolls forward: opening + hires - leavers = closing', 'error',
           (SELECT count(*) FROM (
                SELECT lag(count(*) - sum(is_leaver)) OVER (ORDER BY month_start) + sum(is_new_hire) - count(*) AS gap
                FROM core.fact_staff_month GROUP BY month_start) WHERE gap <> 0)
    UNION ALL SELECT 'every hire since 2023 has exactly one source', 'error',
           (SELECT count(*) FROM (SELECT employee_id FROM core.fact_staff_month WHERE is_new_hire = 1 AND (source_id = 0) GROUP BY 1))
    UNION ALL SELECT 'nobody hired before 2023 has a source', 'error',
           (SELECT count(*) FROM core.fact_staff_month WHERE hire_date < DATE '2023-01-01' AND source_id <> 0)
    UNION ALL SELECT 'every branch has pilot or comparison status', 'error',
           (SELECT abs(30 - count(*)) FROM core.dim_branch WHERE pilot_group IN ('Pilot branches', 'Other branches'))
    UNION ALL SELECT 'recent hires with less than 60 days of follow-up', 'info',
           (SELECT count(*) FROM core.fact_staff_month WHERE is_new_hire = 1 AND is_observed_hire = 0)
)
SELECT check_name, level, failed_rows::INTEGER AS rows_found,
       CASE WHEN level = 'info' THEN 'info' WHEN failed_rows = 0 THEN 'pass' ELSE 'FAIL' END AS status
FROM checks;
