-- Core model: a star schema with one row per employee and month.
CREATE OR REPLACE SCHEMA core;

CREATE TABLE core.dim_date (
    date         DATE PRIMARY KEY,
    year         INTEGER NOT NULL,
    quarter      VARCHAR NOT NULL,          -- 2025 Q1
    month_no     INTEGER NOT NULL,
    month        VARCHAR NOT NULL,          -- Jan
    month_start  DATE    NOT NULL,
    month_year   VARCHAR NOT NULL           -- Jan 2025
);
INSERT INTO core.dim_date
SELECT d, year(d), strftime(d, '%Y') || ' Q' || quarter(d), month(d), strftime(d, '%b'),
       date_trunc('month', d)::DATE, strftime(d, '%b %Y')
FROM (SELECT unnest(generate_series(DATE '2023-01-01', DATE '2025-12-31', INTERVAL 1 DAY))::DATE AS d);

CREATE TABLE core.dim_branch (
    branch_id   INTEGER PRIMARY KEY,
    branch      VARCHAR NOT NULL UNIQUE,
    region      VARCHAR NOT NULL,
    region_sort INTEGER NOT NULL,
    pilot_group VARCHAR NOT NULL            -- onboarding pilot since 1 July 2024
);
INSERT INTO core.dim_branch
SELECT b.BU::INTEGER, BranchName, split_part(RegionSeq, '-', 2), split_part(RegionSeq, '-', 1)::INTEGER,
       CASE WHEN p.BU IS NULL THEN 'Other branches' ELSE 'Pilot branches' END
FROM staging.bu b LEFT JOIN staging.pilot p ON p.BU = b.BU;

CREATE TABLE core.dim_source (source_id INTEGER PRIMARY KEY, source VARCHAR NOT NULL, cost_per_hire INTEGER NOT NULL);
INSERT INTO core.dim_source SELECT SourceID::INTEGER, Source, CostPerHire::INTEGER FROM staging.source
UNION ALL SELECT 0, 'Hired before 2023', 0;

-- One row per employee and month worked. A leaver appears a last time in the month of leaving.
CREATE TABLE core.fact_staff_month AS
WITH typed AS (
    SELECT date::DATE AS month_start, EmplID::INTEGER AS employee_id, BU::INTEGER AS branch_id,
           CASE Gender WHEN 'F' THEN 'Female' ELSE 'Male' END AS gender,
           CASE FP WHEN 'F' THEN 'Full-time' ELSE 'Part-time' END AS contract,
           Age::INTEGER AS age, HireDate::DATE AS hire_date, TermDate::DATE AS term_date,
           CASE TermReason WHEN 'V' THEN 'Voluntary' WHEN 'U' THEN 'Involuntary' END AS leave_reason
    FROM staging.employee
),
lifecycle AS (                                   -- the leaving date is only on the last row; bring it to all rows
    SELECT *, max(term_date) OVER (PARTITION BY employee_id) AS final_term_date,
           datediff('month', hire_date, month_start) AS tenure_months
    FROM typed
)
SELECT month_start, l.employee_id, branch_id, coalesce(h.SourceID::INTEGER, 0) AS source_id, gender, contract, age,
       CASE WHEN age < 30 THEN 'Under 30' WHEN age < 50 THEN '30 to 49' ELSE '50 and over' END AS age_group,
       CASE WHEN age < 30 THEN 1 WHEN age < 50 THEN 2 ELSE 3 END AS age_group_sort,
       hire_date, term_date, leave_reason, hire_date >= DATE '2024-07-01' AS after_pilot_start, tenure_months,
       CASE WHEN tenure_months < 2 THEN '0-1 months' WHEN tenure_months < 12 THEN '2-11 months'
            WHEN tenure_months < 24 THEN '1 year' WHEN tenure_months < 60 THEN '2-4 years'
            ELSE '5+ years' END AS tenure_band,
       CASE WHEN tenure_months < 2 THEN 1 WHEN tenure_months < 12 THEN 2 WHEN tenure_months < 24 THEN 3
            WHEN tenure_months < 60 THEN 4 ELSE 5 END AS tenure_band_sort,
       (date_trunc('month', hire_date) = month_start)::INTEGER AS is_new_hire,
       (term_date IS NOT NULL)::INTEGER AS is_leaver,
       -- leaver within 60 days of joining, counted in the month of leaving
       coalesce(term_date - hire_date <= 60, false)::INTEGER AS is_early_leaver,
       -- set on the hiring row only: did this hire leave within 60 days, and could we observe it?
       (date_trunc('month', hire_date) = month_start AND hire_date + 60 <= DATE '2025-12-31')::INTEGER AS is_observed_hire,
       (date_trunc('month', hire_date) = month_start AND hire_date + 60 <= DATE '2025-12-31'
        AND coalesce(final_term_date - hire_date <= 60, false))::INTEGER AS is_early_exit_hire
FROM lifecycle l LEFT JOIN staging.hire_source h ON h.EmplID::INTEGER = l.employee_id;

ALTER TABLE core.fact_staff_month ADD PRIMARY KEY (month_start, employee_id);
