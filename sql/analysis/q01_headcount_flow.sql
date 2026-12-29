-- Q01  Where does headcount growth come from?
-- Technique: opening balance, inflow, outflow and closing balance per quarter
WITH m AS (
    SELECT month_start, count(*) AS staff, sum(is_new_hire) AS hires, sum(is_leaver) AS leavers
    FROM core.fact_staff_month GROUP BY 1
)
SELECT d.quarter, arg_min(staff - hires, m.month_start) AS opening, sum(hires)::INT AS hires, sum(leavers)::INT AS leavers,
       arg_max(staff - leavers, m.month_start) AS closing, round(100 * 12 * sum(leavers) / sum(staff), 1) AS turnover_pct
FROM m JOIN core.dim_date d ON d.date = m.month_start GROUP BY 1 ORDER BY 1;
