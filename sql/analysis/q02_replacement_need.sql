-- Q02  How many hires only replace people who left?
-- Technique: conditional sums per region and year, share of hiring that adds no headcount
SELECT region, year(month_start) AS year, sum(is_new_hire)::INT AS hires, sum(is_leaver)::INT AS leavers,
       sum(is_new_hire - is_leaver)::INT AS net_growth,
       round(100 * least(sum(is_leaver) / sum(is_new_hire), 1), 0) AS replacement_share_pct,
       round(100 * 12 * sum(is_leaver) / count(*), 1) AS turnover_pct
FROM core.fact_staff_month JOIN core.dim_branch USING (branch_id)
GROUP BY region, region_sort, year(month_start) ORDER BY region_sort, year;
