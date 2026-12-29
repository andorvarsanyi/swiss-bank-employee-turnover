-- Q05  How many new hires are gone within 60 days?
-- Technique: hiring cohorts; hires with less than 60 days of follow-up are excluded, not counted as "stayed"
SELECT d.quarter AS hired_in, sum(is_new_hire)::INT AS hires, sum(is_observed_hire)::INT AS observed_hires,
       sum(is_early_exit_hire)::INT AS early_leavers,
       round(100 * sum(is_early_exit_hire) / nullif(sum(is_observed_hire), 0), 1) AS early_leaver_rate_pct
FROM core.fact_staff_month s JOIN core.dim_date d ON d.date = s.month_start
GROUP BY 1 ORDER BY 1;
