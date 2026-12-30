# Swiss Bank: Employee Turnover

**Why do new employees leave, which hiring source pays off, and did the onboarding pilot work? An end-to-end HR analysis in SQL (DuckDB), Python and Power BI**

Andor Varsanyi · MSc Banking and Finance · ZHAW School of Management and Law

🌐 [See all my projects on my portfolio website](https://andorvarsanyi.github.io)

**📊 [Open the interactive Power BI dashboard](https://app.powerbi.com/view?r=eyJrIjoiOWQzMTBhNWYtMGVhMC00N2QzLWFkM2ItNThkMGI1MGRhZGM3IiwidCI6ImEyYjcwMWExLWE0OTUtNDM4Zi04MGQ4LWE3ZDZiMWJhNWE3YiJ9)** · **📄 [Read the report as PDF](reports/dashboard/dashboard.pdf)** (all pages, no software needed)

SQL (CTEs, window functions, life table, `GROUPING SETS`) · star-schema modelling and data-quality testing · Power BI (DAX, tooltip page) · Python (pandas, statsmodels) · survival analysis · difference in differences · pytest and GitHub Actions

![Python](https://img.shields.io/badge/Python-statistics-blue) ![DuckDB](https://img.shields.io/badge/DuckDB-SQL-yellow) ![DAX](https://img.shields.io/badge/DAX-94%20measures-118DFF) ![Tests](https://img.shields.io/badge/tests-pytest-brightgreen) ![Data](https://img.shields.io/badge/data-synthetic-lightgrey) [![Power BI dashboard](https://img.shields.io/badge/Power%20BI-Interactive%20dashboard-F2C811?logo=powerbi&logoColor=black)](https://app.powerbi.com/view?r=eyJrIjoiOWQzMTBhNWYtMGVhMC00N2QzLWFkM2ItNThkMGI1MGRhZGM3IiwidCI6ImEyYjcwMWExLWE0OTUtNDM4Zi04MGQ4LWE3ZDZiMWJhNWE3YiJ9)

### Quick access

- 📊 **Interactive dashboard:** [open it online](https://app.powerbi.com/view?r=eyJrIjoiOWQzMTBhNWYtMGVhMC00N2QzLWFkM2ItNThkMGI1MGRhZGM3IiwidCI6ImEyYjcwMWExLWE0OTUtNDM4Zi04MGQ4LWE3ZDZiMWJhNWE3YiJ9)
- 📄 **PDF report:** [`reports/dashboard/dashboard.pdf`](reports/dashboard/dashboard.pdf)
- 💾 **Power BI file:** [`powerbi/SwissBankEmployeeTurnover.pbix`](powerbi/SwissBankEmployeeTurnover.pbix) (data included) · [project files](powerbi/) as readable text
- 🗄 **SQL pipeline:** [`sql/`](sql/): staging → [star schema](sql/02_model.sql) → [data-quality checks](sql/03_data_quality.sql) → Power BI export
- 🔎 **10 analysis queries:** [`sql/analysis/`](sql/analysis/), one business question each ([overview](#how-it-is-built))
- 🐍 **Python notebook:** [`notebooks/employee_turnover.ipynb`](notebooks/employee_turnover.ipynb) *(executed, with all outputs)*
- 📈 **Results:** [`reports/tables/`](reports/tables/) (one CSV per query) · [`reports/figures/`](reports/figures/) (14 charts) · [`reports/results.json`](reports/results.json)
- ✅ **Tests:** [`tests/`](tests/): SQL checked against a small fixture with known answers, against the dashboard numbers and against this README
- 🔁 **Reproduce:** [a few commands](#reproduce), no database server needed

> **The data is synthetic.** The bank, its people and its figures are invented, and some patterns were [built in on purpose](data/README.md). The findings show the method, not a real company.

[![Dashboard overview](reports/dashboard/1_overview.png)](https://app.powerbi.com/view?r=eyJrIjoiOWQzMTBhNWYtMGVhMC00N2QzLWFkM2ItNThkMGI1MGRhZGM3IiwidCI6ImEyYjcwMWExLWE0OTUtNDM4Zi04MGQ4LWE3ZDZiMWJhNWE3YiJ9)

<sub>Click the picture to open the live dashboard.</sub>

## The situation

A retail bank with 30 branches employs 4,336 people, 8.3% more than a year ago. But 57% of all hiring in 2025 only replaced people who had left. Management wants to know where people are lost, which hiring sources are worth their price, and whether a new onboarding programme helps.

## Key findings

| Question | Answer |
|---|---|
| Where does the bank lose people? | **In the first 60 days.** 15.9% of new hires are gone by then (303 of 1,902). They make up 21.5% of all leavers. |
| Is it getting better? | **Yes.** Turnover fell from 13.3% (2023) to 10.6% (2025), and the 60-day loss to 13.1% for people hired in 2025. |
| Which hiring source works best? | **Employee referrals.** Only 6.2% leave within 60 days, against 21.4% from job portals. |
| Which source costs too much? | **Agencies:** CHF 20,232 per hire who stays, against CHF 3,199 for referrals and CHF 2,563 for the career site. |
| Did the onboarding pilot work? | **Promising, not proven.** Early exits fell from 17.5% to 10.4% in the pilot branches, but chance could still explain it. |
| Which branches have a turnover problem? | **Almost none that chance cannot explain** (p = 0.28 across 30 branches). |

![New hires leave early or stay](reports/figures/fig10_new_hire_survival.png)

<sub>The chart shows all 314 early leavers. The 15.9% above uses only hires with a full 60 days of follow-up (303 of 1,902).</sub>

## Did the onboarding pilot work?

Since July 2024, 12 of 30 branches run a new onboarding programme. A before-and-after chart looks like a success: 17.5% to 10.4%. But early exits also fell in the other branches, from 18.1% to 16.7%. Compared with that trend, the estimated effect is **−6.0 percentage points**, with a 95% interval from −12.6 to +0.6. If 12 branches are picked at random, an effect this large appears about one time in ten (p = 0.10).

![Pilot test](reports/figures/fig14_pilot_test.png)

Both groups followed the same pattern before the start (p = 0.59), so the comparison is fair. There is just not enough data yet: about 2.5 times as many hires would be needed to confirm an effect of this size.

**If it is real, it is worth about CHF 140,000 a year** in saved hiring cost: 28 fewer early exits in the other branches (95% range: from 3 more to 59 fewer), at an average of CHF 4,962 per hire. Training and lost work would come on top, the cost of the programme would come off.

## Which hiring source pays off?

![Hiring sources](reports/figures/fig06_hiring_sources.png)

The differences remain when age, gender, contract and hiring year are held constant. Compared with the career site, the odds of an early exit are 0.40 for referrals and 1.59 for job portals. After one year, 86% of referred employees are still there, against 70% from job portals.

## What I would recommend

1. **Extend the onboarding pilot to more, randomly chosen branches** instead of rolling it out everywhere. That answers the question and keeps a comparison group.
2. **Pay more for referrals.** They stay longest and cost little, yet only one hire in six comes this way.
3. **Use agencies only where nothing else works.** They cost most, and their hires leave early more often than average.
4. **Give new hires under 30 extra attention.** Their odds of leaving are 1.74 times as high even at the same time in the bank. After two years 59% are still employed, compared with 72% of those aged 30 to 49. Gender shows no effect (p = 0.31).
5. **Do not publish a ranking of "worst" branches.** The highest and lowest branch differ by 8.3 percentage points; 30 identical branches would differ by about 7.5. Only 2 branches fall outside the 95% range.

## The dashboard

Five pages with icon navigation, synchronised filters and a hover tooltip page.

**Reading the colours:** 🟢 green means better than last year or the comparison group, 🔴 red means worse. The arrow shows the direction of the number, so a falling turnover is ▼ in green. Grey marks changes that are neither good nor bad.

<table>
<tr>
<td width="50%"><img src="reports/dashboard/5_onboarding_pilot.png"><br><sub><b>Onboarding Pilot:</b> the effect against the trend, and how sure we can be</sub></td>
<td width="50%"><img src="reports/dashboard/2_hiring.png"><br><sub><b>Hiring:</b> new hires, cost, and price and quality of each source</sub></td>
</tr>
<tr>
<td><img src="reports/dashboard/3_turnover.png"><br><sub><b>Turnover:</b> reasons, tenure, and a signal that separates unusual branches from chance</sub></td>
<td><img src="reports/dashboard/4_early_leavers.png"><br><sub><b>Early Leavers:</b> who is gone within 60 days, by cohort, region and age</sub></td>
</tr>
</table>

## More charts from SQL and Python

<table>
<tr>
<td width="50%"><img src="reports/figures/fig11_leaving_odds.png"><br><sub>Hazard model on 145,583 person-months: the monthly odds of leaving are 10.0 times as high in the first two months as after five years</sub></td>
<td width="50%"><img src="reports/figures/fig12_branch_funnel.png"><br><sub>Funnel plot: how much branch turnover varies by chance</sub></td>
</tr>
<tr>
<td><img src="reports/figures/fig13_sources_survival.png"><br><sub>Who stays, by hiring source</sub></td>
<td><img src="reports/figures/fig07_onboarding_pilot.png"><br><sub>Difference in differences in one picture</sub></td>
</tr>
<tr>
<td><img src="reports/figures/fig04_life_table.png"><br><sub>Life table: 75.0% are still there after one year</sub></td>
<td><img src="reports/figures/fig02_turnover_profile.png"><br><sub>Turnover by age and time in the bank</sub></td>
</tr>
<tr>
<td><img src="reports/figures/fig03_early_leavers.png"><br><sub>Early leavers by hiring quarter</sub></td>
<td><img src="reports/figures/fig05_replacement.png"><br><sub>How much hiring only replaces leavers</sub></td>
</tr>
<tr>
<td><img src="reports/figures/fig09_age_structure.png"><br><sub>Only 3% are 55 or older: retirement is not the problem</sub></td>
<td><img src="reports/figures/fig01_headcount.png"><br><sub>Hires, leavers and turnover</sub></td>
</tr>
<tr>
<td><img src="reports/figures/fig08_reasons.png"><br><sub>Leaving by choice or not</sub></td>
<td></td>
</tr>
</table>

## How it is built

```mermaid
flowchart LR
    A[5 raw CSV files] --> B[staging<br/>all text]
    B --> C[core<br/>typed star schema]
    C --> D[quality checks<br/>build stops on failure]
    C --> E[10 SQL queries<br/>tables and charts]
    C --> F[Python notebook<br/>statistics]
    C --> G[Parquet export]
    G --> H[Power BI model<br/>94 DAX measures]
```

```mermaid
erDiagram
    DATE ||--o{ STAFF : month
    BRANCH ||--o{ STAFF : branch
    SOURCE ||--o{ STAFF : "hired through"
```

**Staff** holds one row per employee and month, so headcount, hires, leavers and time in the bank all come from one table.

| Decision | Why |
|---|---|
| Turnover uses average headcount | Dividing by the last month only would hide growth |
| Hires with less than 60 days of follow-up are excluded from the early leaver rate | Counting them as "stayed" would make recent months look too good |
| The pilot is compared with the trend in other branches | A before-and-after comparison would credit the pilot with the general improvement |
| Errors are grouped by branch | Colleagues in one branch are not independent; ignoring this makes results look too certain |
| Branch signals use 95% and 99.8% limits | A table of 30 branches always has a "worst" one |
| Power BI reads the SQL output | One definition per number; [tests](tests/test_project.py) compare the dashboard cards with SQL |

<details>
<summary><b>SQL example:</b> a life table in one query</summary>

```sql
WITH m AS (
    SELECT tenure_months AS month_in_bank, count(*) AS at_risk, sum(is_leaver)::INT AS leavers
    FROM core.fact_staff_month WHERE hire_date >= DATE '2023-01-01' AND tenure_months <= 24 GROUP BY 1
)
SELECT month_in_bank, at_risk, leavers, round(100 * leavers / at_risk, 1) AS leaving_this_month_pct,
       round(100 * exp(sum(ln(1 - leavers / at_risk)) OVER (ORDER BY month_in_bank)), 1) AS still_employed_pct
FROM m ORDER BY 1;
```
</details>

<details>
<summary><b>DAX example:</b> is a branch unusual, or just unlucky?</summary>

```dax
Turnover Signal =
VAR _P = CALCULATE ( DIVIDE ( [Leavers], [Staff Months] ), ALL ( Branch ) )
VAR _N = [Staff Months]
VAR _Z = DIVIDE ( [Leavers] - _N * _P, SQRT ( _N * _P * ( 1 - _P ) ) )
RETURN
    IF (
        HASONEVALUE ( Branch[Branch] ),
        SWITCH ( TRUE (), ABS ( _Z ) > 3.09, "Act", ABS ( _Z ) > 1.96, "Watch", "Normal" )
    )
```
</details>

<details>
<summary><b>The 10 SQL queries</b></summary>

| # | Business question | Main techniques |
|---|---|---|
| [q01](sql/analysis/q01_headcount_flow.sql) | Where does headcount growth come from? | opening and closing balances, `arg_min` / `arg_max` |
| [q02](sql/analysis/q02_replacement_need.sql) | How many hires only replace leavers? | conditional sums per region and year |
| [q03](sql/analysis/q03_turnover_profile.sql) | Who leaves? | `GROUPING SETS` with `grouping()` labels |
| [q04](sql/analysis/q04_branch_turnover_control.sql) | Which branches are really unusual? | z-scores against the bank-wide rate |
| [q05](sql/analysis/q05_early_leavers.sql) | How many new hires are gone within 60 days? | cohorts with a follow-up rule |
| [q06](sql/analysis/q06_life_table.sql) | How many of 100 new hires are still there? | life table, running product |
| [q07](sql/analysis/q07_hiring_sources.sql) | Which hiring source gives the best value? | cost per hire against cost per retained hire |
| [q08](sql/analysis/q08_onboarding_pilot.sql) | Did the onboarding pilot keep more people? | difference in differences |
| [q09](sql/analysis/q09_leave_reasons.sql) | Do people leave by choice? | conditional shares |
| [q10](sql/analysis/q10_workforce_age.sql) | Is a wave of retirements coming? | five-year age bands, running share |
</details>

## Open the dashboard

* **Online:** the [interactive dashboard](https://app.powerbi.com/view?r=eyJrIjoiOWQzMTBhNWYtMGVhMC00N2QzLWFkM2ItNThkMGI1MGRhZGM3IiwidCI6ImEyYjcwMWExLWE0OTUtNDM4Zi04MGQ4LWE3ZDZiMWJhNWE3YiJ9).
* **Quickest:** the [PDF](reports/dashboard/dashboard.pdf).
* **In Power BI Desktop (free):** download [`SwissBankEmployeeTurnover.pbix`](powerbi/SwissBankEmployeeTurnover.pbix). The data is included.
* **As source code:** open [`SwissBankEmployeeTurnover.pbip`](powerbi/SwissBankEmployeeTurnover.pbip). Under *Transform data → Edit parameters*, set `DataFolder` to the full path of `data\model` on your computer, then refresh.

## Reproduce

```bash
git clone https://github.com/andorvarsanyi/swiss-bank-employee-turnover.git
cd swiss-bank-employee-turnover
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/build_db.py          # raw CSV -> star schema -> quality checks -> Power BI tables
python scripts/run_analysis.py      # 10 queries -> tables and charts
jupyter nbconvert --to notebook --execute --inplace notebooks/employee_turnover.ipynb
pytest -q                           # model, Power BI and README checks
```

## Limitations

* **Synthetic data.** The differences between hiring sources and the pilot effect were built in, see [`data/README.md`](data/README.md). The cost per hire is an assumption.
* **Associations, not causes.** The hazard model shows who leaves more often, not why. People hired in 2025 have lower odds of an early exit (odds ratio 0.72) and everyone has lower odds of leaving than in 2023 (0.78), but the data does not say what caused it. Being under 30 raises the odds of an early exit (1.49).
* **The pilot branches were not chosen at random.** The same trend before the start helps, but does not rule out other differences.
* **Referred people may differ** in ways the data does not show, for example because colleagues told them what to expect.

## Repository

```
├── data/raw, data/model        synthetic source files, cleaned star schema (Parquet)
├── sql/                        staging, model, quality checks, export, analysis/q01 to q10
├── scripts/                    build_db.py, run_analysis.py, generate_hiring_data.py
├── notebooks/                  employee_turnover.ipynb
├── powerbi/                    .pbix file and the same report as a text project (.pbip)
├── reports/                    dashboard pages, 14 figures, query results, results.json
├── src/workforce/              chart style and helpers
└── tests/                      pytest, run by GitHub Actions on every push
```

## Credits

The sales side of the same invented bank is a separate project: [Swiss Bank: Advisor Performance](https://github.com/andorvarsanyi/swiss-bank-advisor-performance).

**Andor Varsanyi** · Banking and Finance MSc · School of Management and Law, ZHAW Zurich University of Applied Sciences · Code: MIT license
