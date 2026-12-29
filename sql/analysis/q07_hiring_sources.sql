-- Q07  Which hiring source gives the best value?
-- Technique: cost per hire against cost per hire who is still there after 60 days
SELECT source, cost_per_hire, sum(is_new_hire)::INT AS hires, sum(is_observed_hire)::INT AS observed_hires,
       round(100 * sum(is_early_exit_hire) / sum(is_observed_hire), 1) AS early_leaver_rate_pct,
       round(cost_per_hire / (1 - sum(is_early_exit_hire) / sum(is_observed_hire))) AS cost_per_retained_hire,
       round(sum(is_early_exit_hire) * cost_per_hire / 1e3) AS lost_cost_k
FROM core.fact_staff_month JOIN core.dim_source USING (source_id)
WHERE is_new_hire = 1 GROUP BY source, cost_per_hire ORDER BY early_leaver_rate_pct;
