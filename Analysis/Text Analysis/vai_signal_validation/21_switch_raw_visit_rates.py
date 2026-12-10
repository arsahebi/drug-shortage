"""
21_switch_raw_visit_rates.py
────────────────────────────────────────────────────────────────────────────
Simpler version of 18, without the NEMA-style score. Requested 2026-12-10
by the PI so the paper does not lean on Nima's score as the outcome:
relate the 483 text signals directly to visit counts.

Outcome = visits in the 90 days after patients switch to the plant's
products, in the four quarters after the inspection, per 1,000 switches.
  er   ER visits
  dx   drug-related (failure-mode diagnosis) encounters; the files have no
       inpatient or hospital-day counts, so this is the closest available
       "visits for drug-quality reasons" measure
No peer (leave-maker-out) expectation is used. The plant's own rate in
the four quarters BEFORE the inspection is the control, which absorbs a
stable product mix (a metformin plant and a vancomycin plant have very
different baseline ER rates).

Analyses (post hoc relative to switch_outcome_specification.md; same
sample and predictors as 18 so results are comparable):
  1. Spearman correlation of each predictor with the post rate, and with
     the change (post rate - pre rate).
  2. Poisson regression: post visits ~ predictor + log(pre rate + 0.5/1000)
     + centered year, offset log(post switches), SE clustered by plant.
     Rate ratio per 10 pp (or OAI vs not).
  3. Same model as negative binomial (dispersion estimated), which
     weights inspections more evenly than Poisson; Poisson leans on the
     plants with the most switches.

Inputs: outputs/20261209_switch_event_score/inspection_switch_scores.parquet
        step01 (shares), step00 (DQA grade)
Output: outputs/20261210_switch_raw_rates/{results.csv, rows.csv, RESULTS.md}
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
TA = HERE.parent
OUT = HERE / "outputs" / "20261210_switch_raw_rates"
MIN_SW = 300

sc = pd.read_parquet(HERE / "outputs" / "20261209_switch_event_score" / "inspection_switch_scores.parquet")
sc["insp_date"] = pd.to_datetime(sc.insp_date)
s01 = pd.read_csv(TA / "step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2.csv", parse_dates=["insp_date"])
feat = s01.assign(di=(s01.data_integrity_flag_llm.astype(str) == "True"),
                  cm=s01.severity_tier.isin(["Critical", "Major"])) \
          .groupby(["fei", "insp_date"])[["di", "cm"]].mean().mul(100).reset_index()
g = pd.read_csv(TA / "step00_redica_inspections.csv", parse_dates=["insp_date"])
g = g[g.keep == True][["fei", "insp_date", "dqa_grade"]]

d = sc.merge(g, on=["fei", "insp_date"]).merge(feat, on=["fei", "insp_date"])
d = d[(d.all_pre_n_sw >= MIN_SW) & (d.all_post_n_sw >= MIN_SW)].copy()
d["year_c"] = d.insp_date.dt.year - d.insp_date.dt.year.mean()
d["di10"], d["cm10"] = d.di / 10, d.cm / 10
d["oai"] = (d.dqa_grade == "OAI").astype(float)
for ev in ("er", "dx"):
    for side in ("pre", "post"):
        d[f"{side}_rate_{ev}"] = 1000 * d[f"all_{side}_O_{ev}"] / d[f"all_{side}_n_sw"]
    d[f"chg_rate_{ev}"] = d[f"post_rate_{ev}"] - d[f"pre_rate_{ev}"]


def poisson(sub, x, ev):
    s = sub.dropna(subset=[x])
    X = sm.add_constant(pd.DataFrame({x: s[x], "log_pre": np.log(s[f"pre_rate_{ev}"] + 0.5), "year_c": s.year_c}))
    m = sm.GLM(s[f"all_post_O_{ev}"], X, family=sm.families.Poisson(),
               offset=np.log(s.all_post_n_sw)).fit(cov_type="cluster", cov_kwds={"groups": s.fei}, use_t=True)
    lo, hi = np.exp(m.conf_int().loc[x])
    nb = sm.NegativeBinomial(s[f"all_post_O_{ev}"], X, exposure=s.all_post_n_sw).fit(
        disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": s.fei})
    return dict(RR=np.exp(m.params[x]), lo=lo, hi=hi, p=m.pvalues[x],
                RR_nb=np.exp(nb.params[x]), p_nb=nb.pvalues[x])


rows = []
for ev in ("er", "dx"):
    for cohort, sub in (("all", d), ("NAI/VAI", d[d.dqa_grade.isin(["NAI", "VAI"])]),
                        ("known grade", d[d.dqa_grade.isin(["NAI", "VAI", "OAI"])])):
        for x in (["oai"] if cohort == "known grade" else ["cm10", "di10"]):
            s = sub.dropna(subset=[x])
            r1 = spearmanr(s[x], s[f"post_rate_{ev}"])
            r2 = spearmanr(s[x], s[f"chg_rate_{ev}"])
            rows.append(dict(outcome=ev, cohort=cohort, predictor=x, n=len(s), plants=s.fei.nunique(),
                             rho_post=r1.statistic, p_rho_post=r1.pvalue,
                             rho_change=r2.statistic, p_rho_change=r2.pvalue, **poisson(sub, x, ev)))
r = pd.DataFrame(rows)

OUT.mkdir(parents=True, exist_ok=True)
r.to_csv(OUT / "results.csv", index=False)
d.to_csv(OUT / "rows.csv", index=False)
desc = d[[f"{s}_rate_{e}" for e in ("er", "dx") for s in ("pre", "post")]].describe().round(1)
txt = ["# Text signals vs raw visit rates after switching (no score; post hoc simplification of 18)", "",
       f"Sample: {len(d)} inspections, {d.fei.nunique()} plants, >= {MIN_SW} switches each side.", "",
       "Rates = visits in 90 days after switching to the plant's products, per 1,000 switches:", "",
       desc.to_string(), "",
       "rho_post: Spearman with post-inspection rate. rho_change: with post minus pre rate.",
       "RR: Poisson rate ratio per 10 pp (or OAI vs not), adjusted for log pre rate and year, "
       "offset log switches, plant-clustered.", "",
       r.round(3).to_string(index=False)]
(OUT / "RESULTS.md").write_text("\n".join(txt) + "\n")
print("\n".join(txt))
