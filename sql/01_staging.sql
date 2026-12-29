-- Staging: load the raw CSV files unchanged. Every column stays text so nothing is coerced silently.
CREATE OR REPLACE SCHEMA staging;

CREATE TABLE staging.employee    AS SELECT * FROM read_csv('data/raw/Employee.csv',        header = true, all_varchar = true);
CREATE TABLE staging.bu          AS SELECT * FROM read_csv('data/raw/BU.csv',              header = true, all_varchar = true);
CREATE TABLE staging.source      AS SELECT * FROM read_csv('data/raw/Source.csv',          header = true, all_varchar = true);
CREATE TABLE staging.hire_source AS SELECT * FROM read_csv('data/raw/HireSource.csv',      header = true, all_varchar = true);
CREATE TABLE staging.pilot       AS SELECT * FROM read_csv('data/raw/OnboardingPilot.csv', header = true, all_varchar = true);
