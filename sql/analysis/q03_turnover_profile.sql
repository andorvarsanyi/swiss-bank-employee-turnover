-- Q03  Who leaves? Annualised turnover by age group and tenure, with subtotals
-- Technique: GROUPING SETS with grouping() labels
SELECT CASE WHEN grouping(age_group) = 1 THEN 'All ages' ELSE age_group END AS age_group,
       CASE WHEN grouping(tenure_band) = 1 THEN 'All tenures' ELSE tenure_band END AS tenure_band,
       sum(is_leaver)::INT AS leavers, round(count(*) / 12.0, 0)::INT AS person_years,
       round(100 * 12 * sum(is_leaver) / count(*), 1) AS turnover_pct
FROM core.fact_staff_month
GROUP BY GROUPING SETS ((age_group, age_group_sort, tenure_band, tenure_band_sort),
                        (age_group, age_group_sort), (tenure_band, tenure_band_sort), ())
ORDER BY age_group_sort NULLS LAST, tenure_band_sort NULLS LAST;
