"""Run the ten analysis queries: one CSV per query, nine charts, and the key numbers in results.json."""
import sys
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from workforce import style as s                    # noqa: E402
from workforce.results import save_results          # noqa: E402

con = duckdb.connect(str(ROOT / "data" / "bank.duckdb"), read_only=True)
s.apply()
q = {}
(ROOT / "reports" / "tables").mkdir(parents=True, exist_ok=True)
for path in sorted((ROOT / "sql" / "analysis").glob("*.sql")):
    q[path.stem[:3]] = df = con.sql(path.read_text(encoding="utf-8")).df()
    df.to_csv(ROOT / "reports" / "tables" / f"{path.stem}.csv", index=False)

# ---- 1. Headcount bridge per year
h = con.sql("""SELECT year(month_start) AS year, sum(is_new_hire)::INT AS hires, sum(is_leaver)::INT AS leavers,
                      sum(is_early_leaver)::INT AS early, 12.0 * sum(is_leaver) / count(*) AS turnover,
                      count(*) FILTER (month(month_start) = 12 AND is_leaver = 0) AS closing
               FROM core.fact_staff_month GROUP BY 1 ORDER BY 1""").df()
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), width_ratios=[1.6, 1])
ax = axes[0]; x = np.arange(3)
ax.bar(x - .2, h.hires, .38, color=s.BLUE, label="New hires"); ax.bar(x + .2, h.leavers, .38, color=s.RED, label="Leavers")
for i in range(3):
    ax.text(i - .2, h.hires[i] + 10, f"{h.hires[i]}", ha="center"); ax.text(i + .2, h.leavers[i] + 10, f"{h.leavers[i]}", ha="center")
    ax.text(i, -95, f"{h.year[i]}\n{h.closing[i]:,} employees", ha="center", va="top", color=s.MUTED)
ax.set_xticks([]); ax.set_yticks([]); ax.grid(False); ax.legend(loc="upper left", ncol=2); ax.set_ylim(0, 920)
for t in ax.texts[2::3]: t.set_y(-25)
ax = axes[1]
ax.plot(x, h.turnover * 100, color=s.RED, lw=2.5, marker="o", ms=8)
for i in range(3): ax.text(i, h.turnover[i] * 100 + .5, f"{h.turnover[i]:.1%}", ha="center", fontweight="bold")
ax.set_xticks(x, h.year); ax.set_ylim(0, 16); ax.set_xlim(-.4, 2.4); ax.yaxis.set_major_formatter("{x:.0f}%"); ax.set_title("Turnover per year", loc="left", fontsize=11, color=s.MUTED)
s.title(fig, "Headcount grows from both sides: more hires and fewer leavers", "People per year, and leavers as a share of average headcount", top=.78)
s.save(fig, "fig01_headcount")

# ---- 2. Who leaves
t = q["q03"]
ages, ten = ["Under 30", "30 to 49", "50 and over", "All ages"], ["0-1 months", "2-11 months", "1 year", "2-4 years", "5+ years", "All tenures"]
z = t.pivot(index="age_group", columns="tenure_band", values="turnover_pct").loc[ages, ten]
n = t.pivot(index="age_group", columns="tenure_band", values="person_years").loc[ages, ten]
fig, ax = plt.subplots(figsize=(11, 4.4))
cmap = matplotlib.colors.LinearSegmentedColormap.from_list("r", ["#FFFFFF", s.ROSE, s.CRIMSON])
ax.imshow(np.clip(z, 0, 60), cmap=cmap, aspect="auto", vmin=0, vmax=75); ax.grid(False)
for i in range(4):
    for j in range(6):
        few = n.iloc[i, j] < 30
        ax.text(j, i, f"{z.iloc[i, j]:.1f}%" + ("*" if few else ""), ha="center", va="center", fontsize=13, fontweight="bold" if not few else "normal", color="white" if z.iloc[i, j] > 60 else s.INK)
ax.set_xticks(range(6), ten); ax.set_yticks(range(4), ages); ax.xaxis.tick_top()
ax.axhline(2.5, color="white", lw=6); ax.axvline(4.5, color="white", lw=6)
for sp in ax.spines.values(): sp.set_visible(False)
s.title(fig, "The first two months are by far the riskiest, for every age group below 50", "Annualised turnover by age and time in the bank.  * fewer than 30 person-years", top=.74)
s.save(fig, "fig02_turnover_profile")

# ---- 3. Early leavers by cohort with 95% Wilson intervals
e = q["q05"]
k, nn = e.early_leavers.to_numpy(float), e.observed_hires.to_numpy(float); r = k / nn; zz = 1.96
mid = (r + zz**2 / (2 * nn)) / (1 + zz**2 / nn); half = zz * np.sqrt(r * (1 - r) / nn + zz**2 / (4 * nn**2)) / (1 + zz**2 / nn)
fig, ax = plt.subplots(figsize=(11, 4.6))
x = np.arange(12)
ax.vlines(x, (mid - half) * 100, (mid + half) * 100, color=s.ROSE, lw=7)
ax.scatter(x, r * 100, s=70, color=s.RED, zorder=3)
early = con.sql("SELECT year(month_start) y, sum(is_early_exit_hire) k, sum(is_observed_hire) n FROM core.fact_staff_month GROUP BY 1 ORDER BY 1").df()
for i, row in early.iterrows():
    rate = 100 * row.k / row.n
    ax.hlines(rate, i * 4 - .4, i * 4 + 3.4, color=s.INK, lw=1.2, ls=(0, (4, 3))); ax.text(i * 4 + 1.5, 30.6, f"{int(row.y)}: {rate:.1f}%", ha="center", fontweight="bold")
ax.set_xticks(x, e.hired_in); ax.set_ylim(0, 32.5); ax.yaxis.set_major_formatter("{x:.0f}%")
s.title(fig, "One in six new hires is gone within 60 days; the 2025 cohorts do better", "Share of new hires who left within 60 days, by hiring quarter, with 95% intervals. Dashed: yearly average.")
s.save(fig, "fig03_early_leavers")

# ---- 4. Life table
lt = q["q06"]; fig, ax = plt.subplots(figsize=(11, 4.6))
ax.bar(lt.month_in_bank, lt.still_employed_pct, color=[s.CRIMSON if i < 2 else s.BLUE for i in lt.month_in_bank], width=.8)
for i in (0, 1, 11, 23): ax.text(i, lt.still_employed_pct[i] + 1.5, f"{lt.still_employed_pct[i]:.0f}", ha="center", fontweight="bold")
ax.set_xticks([0, 1, 5, 11, 17, 23], ["1", "2", "6", "12", "18", "24"]); ax.set_xlabel("Month in the bank"); ax.set_ylim(0, 108)
s.title(fig, f"Of 100 new hires, {lt.still_employed_pct[1]:.0f} remain after the second month and {lt.still_employed_pct[23]:.0f} after two years", "Life table of everyone hired since 2023: employees remaining at the end of each month")
s.save(fig, "fig04_life_table")

# ---- 5. Growth or replacement
rn = q["q02"].groupby("year")[["hires", "leavers", "net_growth"]].sum(); reg = q["q02"].query("year == 2025").sort_values("replacement_share_pct")
fig, ax = plt.subplots(figsize=(11, 4.4)); y = np.arange(len(reg))
ax.barh(y, reg.replacement_share_pct, color=s.GREY, label="replace people who left"); ax.barh(y, 100 - reg.replacement_share_pct, left=reg.replacement_share_pct, color=s.BLUE, label="add headcount")
for i, r in enumerate(reg.itertuples()): ax.text(1.5, i, f"{r.replacement_share_pct:.0f}%", va="center", color="white", fontweight="bold"); ax.text(98.5, i, f"{r.hires} hires", va="center", ha="right", color="white")
ax.set_yticks(y, reg.region); ax.set_xlim(0, 100); ax.set_xticks([]); ax.grid(False); ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.13))
s.title(fig, "More than half of all hiring in 2025 only replaced leavers", "Share of new hires 2025 by region", top=.78)
s.save(fig, "fig05_replacement")

# ---- 6. Hiring sources
hs = q["q07"].sort_values("cost_per_retained_hire", ascending=False).reset_index(drop=True); y = np.arange(5)
fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True); ax = axes[0]
ax.barh(y, hs.early_leaver_rate_pct, color=[s.CRIMSON if v == hs.early_leaver_rate_pct.max() else s.GREEN if v == hs.early_leaver_rate_pct.min() else s.GREY for v in hs.early_leaver_rate_pct], height=.62)
for i, v in enumerate(hs.early_leaver_rate_pct): ax.text(v + .4, i, f"{v:.1f}%", va="center", fontweight="bold")
ax.set_yticks(y, [f"{r.source}\n{r.hires} hires" for r in hs.itertuples()]); ax.set_xticks([]); ax.grid(False); ax.set_xlim(0, 25); ax.set_title("Gone within 60 days", loc="left", fontsize=11, color=s.MUTED)
ax = axes[1]
ax.barh(y, hs.cost_per_hire, color=s.NAVY, height=.62, label="price of the hire"); ax.barh(y, hs.cost_per_retained_hire - hs.cost_per_hire, left=hs.cost_per_hire, color=s.ROSE, height=.62, label="extra cost of early leavers")
for i, v in enumerate(hs.cost_per_retained_hire): ax.text(v + 250, i, f"{v:,.0f}", va="center", fontweight="bold")
ax.set_xticks([]); ax.grid(False); ax.set_xlim(0, 24500); ax.legend(loc="upper right"); ax.set_title("CHF per hire who stays more than 60 days", loc="left", fontsize=11, color=s.MUTED)
s.title(fig, "Referrals stay, job portal hires leave, and agencies cost the most", "All 1,998 people hired 2023 to 2025, by source", top=.8)
s.save(fig, "fig06_hiring_sources")

# ---- 7. Onboarding pilot
pi = q["q08"].set_index("pilot_group"); fig, ax = plt.subplots(figsize=(11, 4.8))
for g, col, off in (("Other branches", s.GREY, 1), ("Pilot branches", s.GREEN, -1)):
    v = pi.loc[g, ["rate_before_pct", "rate_after_pct"]].astype(float); ax.plot([0, 1], v, color=col, lw=3.5, marker="o", ms=10)
    ax.text(1.04, v.iloc[1], f"{g}\n{v.iloc[1]:.1f}%", va="center", fontweight="bold", color=col if col != s.GREY else s.MUTED); ax.text(-.04, v.iloc[0] + off * .45, f"{v.iloc[0]:.1f}%", va="center", ha="right", color=col if col != s.GREY else s.MUTED)
pv, ov = pi.loc["Pilot branches"], pi.loc["Other branches"]; without = pv.rate_before_pct + ov.change_pp
ax.plot([0, 1], [pv.rate_before_pct, without], color=s.GREEN, lw=1.5, ls=(0, (3, 3))); ax.annotate("", (.985, pv.rate_after_pct + .35), (.985, without - .1), arrowprops={"arrowstyle": "<->", "color": s.INK})
ax.text(1.04, (without + pv.rate_after_pct) / 2 + .1, f"{pv.effect_pp:+.1f} points\nagainst the trend".replace("-", "−"), va="center", fontsize=13, fontweight="bold")
ax.set_xlim(-.2, 1.35); ax.set_ylim(6, 21); ax.set_xticks([0, 1], ["Hired before July 2024", "Hired since July 2024"]); ax.set_yticks([]); ax.grid(False)
s.title(fig, "Early exits fell faster in the pilot branches", "Share of new hires who leave within 60 days. Dashed: where the pilot branches would be if they had followed the others. The notebook tests this.")
s.save(fig, "fig07_onboarding_pilot")

# ---- 8. Reasons
lr = q["q09"].groupby("tenure_band", sort=False).apply(lambda d: np.average(d.voluntary_pct, weights=d.leavers), include_groups=False).reindex(ten[:5])
fig, ax = plt.subplots(figsize=(11, 4)); x = np.arange(5)
ax.bar(x, lr, color=s.NAVY, width=.62, label="Voluntary"); ax.bar(x, 100 - lr, bottom=lr, color=s.LIGHT, width=.62, label="Involuntary")
for i, v in enumerate(lr): ax.text(i, v - 4, f"{v:.0f}%", ha="center", va="top", color="white", fontweight="bold")
ax.set_xticks(x, ten[:5]); ax.set_yticks([]); ax.grid(False); ax.set_ylim(0, 114); ax.legend(loc="upper left", ncol=2)
s.title(fig, "Most people leave by choice; dismissals are more common early on", "Leavers 2023 to 2025 by time in the bank and reason")
s.save(fig, "fig08_reasons")

# ---- 9. Age structure
ag = q["q10"]; fig, ax = plt.subplots(figsize=(11, 5)); y = np.arange(len(ag))
ax.barh(y, -ag.women, color=s.BLUE, height=.8, label="Women"); ax.barh(y, ag.men, color=s.NAVY, height=.8, label="Men")
for i, r in enumerate(ag.itertuples()): ax.text(-r.women - 6, i, r.women, va="center", ha="right", fontsize=9.5); ax.text(r.men + 6, i, r.men, va="center", fontsize=9.5)
ax.set_yticks(y, [f"{r.age_from} to {r.age_to}" for r in ag.itertuples()]); ax.set_xticks([]); ax.grid(False); ax.legend(loc="upper right", ncol=2)
old = float(ag[ag.age_from == 55].this_age_or_older_pct.iloc[0])
s.title(fig, f"Retirement is not the problem: only {old:.0f}% of employees are 55 or older", "Employees in December 2025 by age and gender")
s.save(fig, "fig09_age_structure")

# ---- key numbers
src = q["q07"].set_index("source")
save_results("sql", {
    "headcount_2025": f"{h.closing[2]:,}", "headcount_growth_2025": f"{100 * (h.closing[2] / h.closing[1] - 1):.1f}%",
    "turnover_2023": f"{h.turnover[0]:.1%}", "turnover_2025": f"{h.turnover[2]:.1%}",
    "early_leavers": f"{int(k.sum())}", "observed_hires": f"{int(nn.sum()):,}", "early_rate": f"{k.sum() / nn.sum():.1%}",
    "early_rate_2025": f"{early.k[2] / early.n[2]:.1%}", "early_share_of_leavers": f"{h.early.sum() / h.leavers.sum():.1%}",
    "replacement_2025": f"{100 * rn.leavers[2025] / rn.hires[2025]:.0f}%",
    "referral_rate": f"{src.early_leaver_rate_pct['Employee referral']:.1f}%", "portal_rate": f"{src.early_leaver_rate_pct['Job portal']:.1f}%",
    "agency_cost": f"{src.cost_per_retained_hire['Agency']:,.0f}", "referral_cost": f"{src.cost_per_retained_hire['Employee referral']:,.0f}",
    "career_cost": f"{src.cost_per_retained_hire['Career site']:,.0f}",
    "pilot_before": f"{pv.rate_before_pct:.1f}%", "pilot_after": f"{pv.rate_after_pct:.1f}%", "other_before": f"{ov.rate_before_pct:.1f}%", "other_after": f"{ov.rate_after_pct:.1f}%",
    "retiring": f"{old:.0f}%",
})
print(f"{len(q)} queries, 9 charts")
