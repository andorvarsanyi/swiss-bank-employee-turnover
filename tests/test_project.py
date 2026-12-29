"""Tests for the SQL model, the agreement between SQL and Power BI, and the numbers in the README."""
import json
import re
import sys
from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_db import build  # noqa: E402

RESULTS = json.loads((ROOT / "reports" / "results.json").read_text(encoding="utf-8"))
README = (ROOT / "README.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def con():
    return build(":memory:")


def one(con, sql):
    return con.execute(sql).fetchone()[0]


def test_quality_checks_pass(con):
    assert one(con, "SELECT count(*) FROM dq.check_results WHERE status = 'FAIL'") == 0


@pytest.mark.parametrize("path", sorted((ROOT / "sql" / "analysis").glob("*.sql")), ids=lambda p: p.stem)
def test_every_query_returns_rows(con, path):
    assert con.execute(path.read_text(encoding="utf-8")).fetchall()


@pytest.fixture(scope="module")
def fixture_model():
    """Four invented employees with known answers, run through the real SQL."""
    db = duckdb.connect()
    db.execute("CREATE SCHEMA staging; CREATE SCHEMA core")
    db.execute("CREATE TABLE staging.hire_source AS SELECT * FROM (VALUES ('1', '3'), ('2', '1'), ('3', '2')) t(EmplID, SourceID)")
    db.execute("""CREATE TABLE staging.employee AS SELECT * FROM (VALUES
        -- stays 60 days: an early leaver
        ('2024-01-01', '1', 'F', '25', 'F', NULL,         '1', '2024-01-01', NULL),
        ('2024-02-01', '1', 'F', '25', 'F', NULL,         '1', '2024-01-01', NULL),
        ('2024-03-01', '1', 'F', '25', 'F', '2024-03-01', '1', '2024-01-01', 'V'),
        -- leaves on day 61: not an early leaver
        ('2024-01-01', '2', 'M', '40', 'P', NULL,         '1', '2024-01-01', NULL),
        ('2024-02-01', '2', 'M', '40', 'P', NULL,         '1', '2024-01-01', NULL),
        ('2024-03-01', '2', 'M', '40', 'P', '2024-03-02', '1', '2024-01-01', 'U'),
        -- hired too late to know
        ('2025-12-01', '3', 'M', '50', 'F', NULL,         '1', '2025-12-10', NULL),
        -- hired long before the data starts
        ('2023-01-01', '4', 'F', '30', 'F', NULL,         '1', '2015-06-01', NULL)
    ) t(date, EmplID, Gender, Age, FP, TermDate, BU, HireDate, TermReason)""")
    model = (ROOT / "sql" / "02_model.sql").read_text(encoding="utf-8")
    db.execute(re.search(r"CREATE TABLE core\.fact_staff_month AS.*?= l\.employee_id;", model, re.S).group(0))
    return db


def test_early_leaver_boundary(fixture_model):
    rows = dict(fixture_model.execute("SELECT employee_id, max(is_early_exit_hire) FROM core.fact_staff_month GROUP BY 1").fetchall())
    assert rows == {1: 1, 2: 0, 3: 0, 4: 0}


def test_unobserved_hires_are_excluded(fixture_model):
    assert one(fixture_model, "SELECT sum(is_observed_hire) FROM core.fact_staff_month") == 2
    assert one(fixture_model, "SELECT sum(is_new_hire) FROM core.fact_staff_month") == 3


def test_age_and_tenure_groups(fixture_model):
    ages = dict(fixture_model.execute("SELECT employee_id, any_value(age_group) FROM core.fact_staff_month GROUP BY 1").fetchall())
    assert ages == {1: "Under 30", 2: "30 to 49", 3: "50 and over", 4: "30 to 49"}
    assert one(fixture_model, "SELECT tenure_band FROM core.fact_staff_month WHERE employee_id = 4") == "5+ years"


def test_hiring_source_and_pilot_period(fixture_model):
    rows = dict(fixture_model.execute("SELECT employee_id, any_value(source_id) FROM core.fact_staff_month GROUP BY 1").fetchall())
    assert rows == {1: 3, 2: 1, 3: 2, 4: 0}
    after = dict(fixture_model.execute("SELECT employee_id, any_value(after_pilot_start) FROM core.fact_staff_month GROUP BY 1").fetchall())
    assert after == {1: False, 2: False, 3: True, 4: False}


Y25 = "month_start >= DATE '2025-01-01'"
RATE = "SELECT 100.0 * sum(is_early_exit_hire) / sum(is_observed_hire) FROM core.fact_staff_month JOIN core.dim_branch USING (branch_id)"
COST = "FROM core.fact_staff_month JOIN core.dim_source USING (source_id) WHERE is_new_hire = 1"
POWER_BI_CARDS = {   # value shown on the dashboard (reports/dashboard) -> the same number in SQL
    "Overview: employees": (4336, "SELECT count(*) FROM core.fact_staff_month WHERE month_start = DATE '2025-12-01' AND is_leaver = 0", 0),
    "Overview: turnover": (10.6, f"SELECT 1200.0 * sum(is_leaver) / count(*) FROM core.fact_staff_month WHERE {Y25}", 1),
    "Overview: gone within 60 days": (13.1, f"{RATE} WHERE {Y25}", 1),
    "Overview: replacement share": (57.4, f"SELECT 100.0 * sum(is_leaver) / sum(is_new_hire) FROM core.fact_staff_month WHERE {Y25}", 1),
    "Hiring: new hires": (784, f"SELECT sum(is_new_hire) FROM core.fact_staff_month WHERE {Y25}", 0),
    "Hiring: net change": (334, f"SELECT sum(is_new_hire - is_leaver) FROM core.fact_staff_month WHERE {Y25}", 0),
    "Hiring: cost in million": (3.90, f"SELECT sum(cost_per_hire) / 1e6 {COST} AND {Y25}", 2),
    "Hiring: cost per hire who stays": (5825, f"SELECT sum(cost_per_hire * is_observed_hire) / (sum(is_observed_hire) - sum(is_early_exit_hire)) {COST} AND {Y25}", 0),
    "Turnover: leavers": (450, f"SELECT sum(is_leaver) FROM core.fact_staff_month WHERE {Y25}", 0),
    "Turnover: voluntary": (76.4, f"SELECT 100.0 * avg((leave_reason = 'Voluntary')::INT) FROM core.fact_staff_month WHERE is_leaver = 1 AND {Y25}", 1),
    "Turnover: under 30": (23.5, f"SELECT 1200.0 * sum(is_leaver) / count(*) FROM core.fact_staff_month WHERE {Y25} AND age < 30", 1),
    "Early leavers: count": (90, f"SELECT sum(is_early_exit_hire) FROM core.fact_staff_month WHERE {Y25}", 0),
    "Early leavers: under 30": (16.8, f"{RATE} WHERE {Y25} AND age < 30", 1),
    "Pilot: rate after the start": (10.4, f"{RATE} WHERE pilot_group = 'Pilot branches' AND after_pilot_start", 1),
    "Pilot: other branches after the start": (16.7, f"{RATE} WHERE pilot_group = 'Other branches' AND after_pilot_start", 1),
    "Pilot: hires so far": (403, "SELECT sum(is_observed_hire) FROM core.fact_staff_month JOIN core.dim_branch USING (branch_id) WHERE pilot_group = 'Pilot branches' AND after_pilot_start", 0),
}


@pytest.mark.parametrize("card", POWER_BI_CARDS)
def test_power_bi_agrees_with_sql(con, card):
    shown, sql, digits = POWER_BI_CARDS[card]
    assert round(float(one(con, sql)), digits) == pytest.approx(shown)


NOT_IN_README = {"early_p_2025", "or_u30_raw", "km_60"}


@pytest.mark.parametrize("key", [k for part in RESULTS.values() for k in part if k not in NOT_IN_README])
def test_readme_numbers(key):
    value = next(part[key] for part in RESULTS.values() if key in part)
    assert value.replace("-", "−") in README or value in README, f"{key} = {value} is missing in the README"


def test_readme_links_exist():
    links = re.findall(r'(?:\]\(|src=")([^)#"]+)', README)
    missing = [x for x in links if not x.startswith("http") and not (ROOT / x).exists()]
    assert not missing
