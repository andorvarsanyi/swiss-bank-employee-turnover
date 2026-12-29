-- Q08  Did the onboarding pilot keep more new hires?
-- Technique: difference in differences: change in pilot branches minus change in the other branches
WITH g AS (
    SELECT pilot_group, after_pilot_start AS after, sum(is_observed_hire)::INT AS hires, sum(is_early_exit_hire)::INT AS early_leavers,
           100 * sum(is_early_exit_hire) / sum(is_observed_hire) AS rate
    FROM core.fact_staff_month JOIN core.dim_branch USING (branch_id) GROUP BY ALL
),
c AS (
    SELECT pilot_group, max(hires) FILTER (NOT after) AS hires_before, max(hires) FILTER (after) AS hires_after,
           max(rate) FILTER (NOT after) AS rate_before, max(rate) FILTER (after) AS rate_after
    FROM g GROUP BY 1
)
SELECT pilot_group, hires_before, hires_after, round(rate_before, 1) AS rate_before_pct, round(rate_after, 1) AS rate_after_pct,
       round(rate_after - rate_before, 1) AS change_pp,
       round(rate_after - rate_before - min(rate_after - rate_before) FILTER (pilot_group = 'Other branches') OVER (), 1) AS effect_pp
FROM c ORDER BY 1 DESC;
