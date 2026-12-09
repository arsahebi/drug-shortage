"""
18_switch_outcome_association.py
────────────────────────────────────────────────────────────────────────────
Fits exactly the models in switch_outcome_specification.md (recorded and
committed before this script joined text features to switch scores).
The "dx" outcome (failure-mode encounters only) was added AFTER the
primary ER result was seen, at the PI's request, and is labeled post hoc.

Inputs
  outputs/20261209_switch_event_score/inspection_switch_scores.parquet  (17)
  step01 (integer counts for the shares), step00 (DQA grade, keep flag)
Output
  outputs/20261209_switch_outcome/results.csv, RESULTS.md, rows.csv
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

HERE = Path(__file__).resolve().parent
TA = HERE.parent
OUT = HERE / "outputs" / "20261209_switch_outcome"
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


def fit(sub, x, ev):
    y, pre = f"all_post_score_{ev}", f"all_pre_score_{ev}"
    s = sub.dropna(subset=[y, pre, x])
    X = sm.add_constant(s[[x, pre, "year_c"]])
    m = sm.OLS(s[y], X).fit(cov_type="cluster", cov_kwds={"groups": s.fei}, use_t=True)
    k = s.fei.nunique()
    lo, hi = m.conf_int().loc[x]
    return dict(predictor=x, outcome=ev, n=len(s), plants=k, est=m.params[x], lo=lo, hi=hi, p=m.pvalues[x],
                mean_post=s[y].mean(), sd_post=s[y].std())


rows = []
for ev in ("er", "erdx", "dx"):
    for cohort, sub in (("all", d), ("NAI/VAI", d[d.dqa_grade.isin(["NAI", "VAI"])])):
        for x in ("di10", "cm10"):
            rows.append(dict(cohort=cohort, **fit(sub, x, ev)))
    rows.append(dict(cohort="known grade", **fit(d[d.dqa_grade.isin(["NAI", "VAI", "OAI"])], "oai", ev)))
r = pd.DataFrame(rows)
for (cohort, ev), idx in r[r.predictor != "oai"].groupby(["cohort", "outcome"]).groups.items():
    r.loc[idx, "p_holm"] = multipletests(r.loc[idx, "p"], method="holm")[1]
r["role"] = np.where(r.outcome == "dx", "post hoc: drug-related dx", np.where((r.outcome == "er") & (r.cohort == "all") & (r.predictor != "oai"), "primary",
                     np.where(r.predictor == "oai", "comparator",
                              np.where(r.cohort == "NAI/VAI", "secondary", "sensitivity"))))

OUT.mkdir(parents=True, exist_ok=True)
r.to_csv(OUT / "results.csv", index=False)
d.to_csv(OUT / "rows.csv", index=False)
txt = ["# Switch-design patient outcomes vs 483 text (spec: switch_outcome_specification.md)", "",
       f"Sample: {len(d)} inspections, {d.fei.nunique()} plants with >= {MIN_SW} switches each side; "
       f"grades {d.dqa_grade.fillna('none').replace('', 'none').value_counts().to_dict()}", "",
       "Estimate = change in post-inspection score (points; 50 = average maker, lower = more ER events) "
       "per 10 pp higher share, or for OAI vs not.", "",
       r.round(4).to_string(index=False)]
(OUT / "RESULTS.md").write_text("\n".join(txt) + "\n")
print("\n".join(txt))
