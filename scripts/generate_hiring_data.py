"""Generate two synthetic HR sources: how each new hire was found, and which branches ran an onboarding pilot.

The employee file is not changed. Both sources are drawn to fit it, with patterns built in on purpose:
see data/README.md. The seed makes the result repeatable.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
PILOT_START = pd.Timestamp("2024-07-01")
SOURCES = ["Employee referral", "Career site", "Job portal", "Agency", "Campus"]
COST = [3000, 2200, 3600, 16500, 4800]                                   # CHF per hire: ads, fees, bonuses, events
BASE = np.array([0.20, 0.25, 0.32, 0.13, 0.10])
EARLY = np.array([0.45, 0.85, 1.50, 1.05, 0.80])                         # people who leave within 60 days
YOUNG, OLDER = np.array([0.8, 1.0, 1.1, 0.5, 2.3]), np.array([1.1, 1.0, 1.0, 1.25, 0.15])


def main() -> None:
    rng = np.random.default_rng(2025)
    e = pd.read_csv(RAW / "Employee.csv", encoding="utf-8-sig", parse_dates=["date", "HireDate", "TermDate"])
    p = e.sort_values("date").groupby("EmplID").agg(hired=("HireDate", "first"), left=("TermDate", "max"), age=("Age", "first"), BU=("BU", "first")).reset_index()
    p = p[p.hired >= "2023-01-01"].reset_index(drop=True)
    p["early"] = (p.left - p.hired).dt.days <= 60

    weight = BASE * np.where(p.early.to_numpy()[:, None], EARLY, 1) * np.where((p.age < 30).to_numpy()[:, None], YOUNG, OLDER)
    weight /= weight.sum(1, keepdims=True)
    p["SourceID"] = (weight.cumsum(1) > rng.random((len(p), 1))).argmax(1) + 1
    p[["EmplID", "SourceID"]].to_csv(RAW / "HireSource.csv", index=False)
    pd.DataFrame({"SourceID": range(1, 6), "Source": SOURCES, "CostPerHire": COST}).to_csv(RAW / "Source.csv", index=False)

    # Pilot: 12 of 30 branches, equal to the others before the start and better afterwards
    seen = p[p.hired <= "2025-11-01"].assign(after=lambda d: d.hired >= PILOT_START)
    n = seen.pivot_table(index="BU", columns="after", values="early", aggfunc="size").to_numpy(float)
    k = seen.pivot_table(index="BU", columns="after", values="early", aggfunc="sum").to_numpy(float)
    best, choice = np.inf, None
    for _ in range(40_000):
        t = np.zeros(30, bool)
        t[rng.choice(30, 12, replace=False)] = True
        rate = lambda m: k[m].sum(0) / n[m].sum(0)
        gap = rate(t) - rate(~t)
        miss = abs(gap[0] - 0.005) + abs(gap[1] + 0.075)
        if miss < best:
            best, choice = miss, t
    pd.DataFrame({"BU": np.arange(1, 31)[choice], "PilotStart": PILOT_START.date()}).to_csv(RAW / "OnboardingPilot.csv", index=False)
    print(f"{len(p):,} hires with a source, {choice.sum()} pilot branches")


if __name__ == "__main__":
    main()
