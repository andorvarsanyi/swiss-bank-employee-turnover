-- Q04  Which branches have unusual turnover, and which only look unusual?
-- Technique: z-score of each branch against the bank-wide rate (funnel-plot logic)
WITH bank AS (SELECT avg(is_leaver) AS p FROM core.fact_staff_month),
b AS (
    SELECT branch, region, count(*) AS staff_months, sum(is_leaver)::INT AS leavers
    FROM core.fact_staff_month JOIN core.dim_branch USING (branch_id) GROUP BY ALL
)
SELECT branch, region, round(staff_months / 36.0)::INT AS avg_headcount, leavers,
       round(100 * 12 * leavers / staff_months, 1) AS turnover_pct,
       round((leavers - staff_months * p) / sqrt(staff_months * p * (1 - p)), 2) AS z_score,
       CASE WHEN abs(z_score) > 3.09 THEN 'act' WHEN abs(z_score) > 1.96 THEN 'watch' ELSE 'normal' END AS status
FROM b CROSS JOIN bank ORDER BY z_score DESC;
