-- Q09  Do people leave by choice, and does the reason change with time in the bank?
-- Technique: conditional counts, share per tenure band and year
SELECT year(month_start) AS year, tenure_band, count(*) AS leavers,
       round(100 * avg((leave_reason = 'Voluntary')::INT), 0) AS voluntary_pct
FROM core.fact_staff_month WHERE is_leaver = 1
GROUP BY year(month_start), tenure_band, tenure_band_sort ORDER BY year, tenure_band_sort;
