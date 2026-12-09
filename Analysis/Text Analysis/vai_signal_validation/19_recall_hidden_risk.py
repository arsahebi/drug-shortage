"""
19_recall_hidden_risk.py
────────────────────────────────────────────────────────────────────────────
Fits exactly the models in recall_hidden_risk_specification.md (committed
before this script joined recalls to text features).

Output: outputs/20261209_recall_hidden_risk/{results.csv, reasons.csv, rows.csv, RESULTS.md}
"""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
TA = HERE.parent
ROOT = TA.parent.parent
OUT = HERE / "outputs" / "20261209_recall_hidden_risk"

rc = pd.read_excel(ROOT / "Data" / "22 - FDA - Recall" / "raw" / "Recall Data.xlsx")
rc = rc[rc["Product Type"].astype(str).str.contains("Drug", case=False)].copy()
rc["fei"] = pd.to_numeric(rc["FEI Number"], errors="coerce")
rc["rdate"] = pd.to_datetime(rc["Center Classification Date"], errors="coerce")
rc = rc.dropna(subset=["fei", "rdate"])
ev = rc.groupby(["fei", "Event ID"]).agg(rdate=("rdate", "min"), reason=("Reason for Recall", "first")).reset_index()
LAST = rc.rdate.max()

s01 = pd.read_csv(TA / "step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2.csv", parse_dates=["insp_date"])
feat = s01.assign(di=(s01.data_integrity_flag_llm.astype(str) == "True"),
                  cm=s01.severity_tier.isin(["Critical", "Major"])) \
          .groupby(["fei", "insp_date"])[["di", "cm"]].mean().mul(100).reset_index()
g = pd.read_csv(TA / "step00_redica_inspections.csv", parse_dates=["insp_date"])
g = g[(g.keep == True) & g.dqa_grade.isin(["NAI", "VAI", "OAI"])][["fei", "insp_date", "dqa_grade"]]
d = g.merge(feat, on=["fei", "insp_date"])


def window(r, lo_days, hi_days):
    e = ev[ev.fei == r.fei]
    return e[(e.rdate > r.insp_date + pd.Timedelta(days=lo_days)) & (e.rdate <= r.insp_date + pd.Timedelta(days=hi_days))]


for m in (12, 24):
    days = int(m * 30.44)
    d[f"recall_{m}m"] = d.apply(lambda r: len(window(r, 0, days)) > 0, axis=1).astype(int)
    d[f"followup_{m}m"] = d.insp_date + pd.Timedelta(days=days) <= LAST
d["prior_recall"] = d.apply(lambda r: len(window(r, -730, 0)) > 0, axis=1).astype(float)
d["year_c"] = d.insp_date.dt.year - d.insp_date.dt.year.mean()
d["cm10"], d["di10"] = d.cm / 10, d.di / 10
d["oai"] = (d.dqa_grade == "OAI").astype(float)


def fit(sub, x, y):
    X = sm.add_constant(sub[[x, "prior_recall", "year_c"]])
    m = sm.GLM(sub[y], X, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": sub.fei}, use_t=True)
    lo, hi = np.exp(m.conf_int().loc[x])
    return dict(predictor=x, n=len(sub), plants=sub.fei.nunique(), events=int(sub[y].sum()),
                OR=np.exp(m.params[x]), lo=lo, hi=hi, p=m.pvalues[x])


rows = []
for mth in (24, 12):
    y = f"recall_{mth}m"
    base = d[d[f"followup_{mth}m"]]
    for cohort, sub in (("NAI/VAI", base[base.dqa_grade != "OAI"]), ("all graded", base)):
        for x in ["cm10", "di10"] + (["oai"] if cohort == "all graded" else []):
            rows.append(dict(window=f"{mth}m", cohort=cohort, **fit(sub, x, y)))
r = pd.DataFrame(rows)
for _, idx in r[r.predictor != "oai"].groupby(["window", "cohort"]).groups.items():
    r.loc[idx, "p_holm"] = multipletests(r.loc[idx, "p"], method="holm")[1]
r["role"] = np.select([(r.window == "24m") & (r.cohort == "NAI/VAI"), r.predictor == "oai"],
                      ["primary", "comparator"], "sensitivity/comparison")

# Descriptive reasons after NAI/VAI, by Critical/Major split.
nv = d[(d.dqa_grade != "OAI") & d.followup_24m].copy()
nv["cm_high"] = np.where(nv.cm >= nv.cm.median(), "high Critical/Major", "low Critical/Major")
reas = []
for _, row in nv.iterrows():
    for _, e in window(row, 0, int(24 * 30.44)).iterrows():
        reas.append(dict(group=row.cm_high, reason=str(e.reason).split(":")[0].strip()[:60]))
reas = pd.DataFrame(reas)
tab = reas.groupby(["group", "reason"]).size().rename("events").reset_index() if len(reas) else reas

OUT.mkdir(parents=True, exist_ok=True)
r.to_csv(OUT / "results.csv", index=False); tab.to_csv(OUT / "reasons.csv", index=False)
d.to_csv(OUT / "rows.csv", index=False)
txt = ["# Hidden-risk recall test (spec: recall_hidden_risk_specification.md)", "",
       f"Recall data through {LAST.date()}. Odds ratio per 10 pp, or OAI vs not.", "",
       r.round(4).to_string(index=False), "",
       "Recall-event rate after NAI/VAI by Critical/Major split (24m): " +
       nv.groupby("cm_high").recall_24m.agg(["mean", "size"]).round(3).to_string().replace("\n", "; "), "",
       "Reasons (first FDA category):", tab.to_string(index=False) if len(tab) else "none"]
(OUT / "RESULTS.md").write_text("\n".join(txt) + "\n")
print("\n".join(txt))
