# Data

**All data is synthetic.** Names, people and amounts are invented; only the Swiss place names are real.

| File in `raw/` | Rows | Content |
|---|---|---|
| `Employee.csv` | 145,583 | monthly HR snapshot: one row per employee and month worked |
| `HireSource.csv` | 1,998 | how each person hired since 2023 was found |
| `Source.csv` | 5 | hiring sources and their cost per hire (assumed) |
| `OnboardingPilot.csv` | 12 | branches that run the new onboarding programme, and since when |
| `BU.csv` | 30 | branches and regions |

`model/` holds the cleaned star schema as Parquet files. `sql/04_export_powerbi.sql` writes them and Power BI reads them.

## Patterns built in on purpose

`scripts/generate_hiring_data.py` adds the hiring source and the pilot to the existing employee file without changing it. It builds in that

* people who leave early are more likely to come from a job portal and less likely to come from a referral; campus hires are mostly young,
* the 12 pilot branches were picked so that they match the others before July 2024 and lose fewer new hires afterwards.

So a pilot effect was planted. Whether an analyst could *prove* it with this many hires is a separate question, and the answer in the notebook is no.

## Definitions used everywhere

| Term | Definition |
|---|---|
| Turnover | leavers per year divided by average headcount |
| Early leaver | new hire who leaves within 60 days of joining |
| Early leaver rate | early leavers divided by hires with at least 60 days of follow-up (hired up to 1 November 2025) |
| Cost per hire who stays | hiring cost of all rated hires divided by those who stay more than 60 days |
| Replacement share | leavers divided by new hires, at most 100% |

## Known limits

* Ages change every January, not on birthdays.
* The columns for primary language and pay type are not used; turnover hardly differs by either.
