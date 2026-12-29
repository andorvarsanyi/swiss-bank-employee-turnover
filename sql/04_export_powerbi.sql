-- Export the star schema. The Power BI model imports exactly these files, so both use the same definitions.
COPY core.dim_date   TO 'data/model/dim_date.parquet'   (FORMAT parquet);
COPY core.dim_branch TO 'data/model/dim_branch.parquet' (FORMAT parquet);
COPY core.dim_source TO 'data/model/dim_source.parquet' (FORMAT parquet);
COPY (SELECT * FROM core.fact_staff_month ORDER BY month_start, employee_id)
                     TO 'data/model/fact_staff_month.parquet' (FORMAT parquet);
