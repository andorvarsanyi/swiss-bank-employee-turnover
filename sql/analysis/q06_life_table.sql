-- Q06  How many of 100 new hires are still there after each month?
-- Technique: life table; the running product of monthly survival is written as exp(sum(ln(1 - p)))
WITH m AS (
    SELECT tenure_months AS month_in_bank, count(*) AS at_risk, sum(is_leaver)::INT AS leavers
    FROM core.fact_staff_month WHERE hire_date >= DATE '2023-01-01' AND tenure_months <= 24 GROUP BY 1
)
SELECT month_in_bank, at_risk, leavers, round(100 * leavers / at_risk, 1) AS leaving_this_month_pct,
       round(100 * exp(sum(ln(1 - leavers / at_risk)) OVER (ORDER BY month_in_bank)), 1) AS still_employed_pct
FROM m ORDER BY 1;
