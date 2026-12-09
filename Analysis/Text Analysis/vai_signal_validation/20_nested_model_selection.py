"""
20_nested_model_selection.py
────────────────────────────────────────────────────────────────────────────
Honest performance when the algorithm is chosen from the data.

The manuscript shows SVM because it had the highest AUC of four fixed
algorithms on the same held-out folds. Choosing the maximum of four on the
evaluation data inflates it. Here the choice happens only inside each
outer training set: inner facility-grouped 5-fold CV picks LR, RF, SVM or GB
by mean inner AUC; the winner is refit on the outer training plants and
scored on the outer test plants it never saw. The resulting AUC is what a
"pick the best model" procedure delivers, so it can be reported without the
post hoc caveat on the algorithm (the outcome and text-filter choices are
still post hoc). Listed as priority 3 in
Paper/Text Analysis/planning/20261021_discussion_and_current_data_priorities.md.

Task: product-defect rise, product-system text, known grade (86 inspections,
53 plants), rebuilt as in eval/audits/20261209/b_outcome_checks.py.
Also reports the same nested procedure with last year's report count added
as a feature, and the FDA-classification and baseline-only references.
"""
from pathlib import Path
import warnings
from collections import Counter
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
TA = HERE.parent
VAL = TA.parent.parent / "Data" / "08 - Valisure" / "processed"
OUT = HERE / "outputs" / "20261209_nested_selection"
REPS = 100

TEXT = ["severity_critmajor_share", "contamination_llm_share", "data_integrity_llm_share",
        "patient_risk_llm_share", "investigation_llm_share", "repeat_cross_insp_share",
        "scope_facilitywide_share", "cultural_root_cause_share", "vc_laboratorycontrolssystem_share",
        "vc_qualitysystem_share", "n_laboratorycontrolssystem_obs", "n_qualitysystem_obs",
        "joint_labcontrols_qualitysystem", "joint_labcontrols_dataintegrity",
        "joint_contamination_labcontrols", "joint_qualitysystem_production", "multi_domain_insp"]
MODELS = {"LR": make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=2000)),
          "RF": RandomForestClassifier(300, max_depth=4, min_samples_leaf=5, random_state=0, n_jobs=-1),
          "SVM": make_pipeline(StandardScaler(), SVC(C=1, gamma="scale")),
          "GB": GradientBoostingClassifier(n_estimators=100, learning_rate=.05, max_depth=2,
                                           min_samples_leaf=5, random_state=0)}

# Panel: same rules as the pipeline (linked single-site ANDA plant, full window
# inside 2015Q1-2026Q1, >= 1 baseline case, known grade, rise = post > pre).
g = pd.read_csv(TA / "step00_redica_inspections.csv", parse_dates=["insp_date"])
g = g[g.keep == True][["fei", "insp_date", "dqa_grade"]]
linked = set(pd.read_csv(VAL / "propublica_anda_fei_map.csv").query("n_fei_per_anda == 1").fei.astype(int))
q = pd.read_csv(VAL / "propublica_fei_ae_quarterly_single_cases_quality.csv")
q["qi"] = q.period.str[:4].astype(int) * 4 + q.period.str[-1].astype(int)
c = q.groupby(["fei", "qi"]).n_ae_serious.sum()
d = pd.read_csv(TA / "step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2_prodsys.csv",
                parse_dates=["snapshot_date"]).rename(columns={"snapshot_date": "insp_date"}).merge(g, on=["fei", "insp_date"])
d["qi"] = d.insp_date.dt.year * 4 + d.insp_date.dt.quarter
s = lambda r, ks: sum(c.get((r.fei, r.qi + k), 0) for k in ks)
d["pre"] = d.apply(lambda r: s(r, (-4, -3, -2, -1)), axis=1)
d["at"] = d.apply(lambda r: s(r, (0,)), axis=1)
d["post"] = d.apply(lambda r: s(r, (1, 2, 3, 4)), axis=1)
d = d[d.fei.isin(linked) & (d.qi - 4 >= 8061) & (d.qi + 4 <= 8105) & (d.pre + d["at"] >= 1)
      & d.dqa_grade.isin(["NAI", "VAI", "OAI"]) & d[TEXT].notna().all(axis=1)].copy()
d["rise"] = (d.post > d.pre).astype(int)
assert (len(d), d.fei.nunique()) == (86, 53), (len(d), d.fei.nunique())

y, grp = d.rise.to_numpy(), d.fei.to_numpy()
XS = {"text": d[TEXT].to_numpy(float),
      "text+baseline": np.column_stack([d[TEXT].to_numpy(float), np.log1p(d.pre.to_numpy(float))])}


def split(groups, seed, k=5):
    u = np.random.default_rng(seed).permutation(np.unique(groups))
    m = {gg: i % k for i, gg in enumerate(u)}
    return np.array([m[gg] for gg in groups])


def score(m, x):
    return m.predict_proba(x)[:, 1] if hasattr(m, "predict_proba") else m.decision_function(x)


def inner_pick(x, yy, gg, seed):
    f = split(gg, seed); best, bname = -1, None
    for name, mdl in MODELS.items():
        a = []
        for k in range(5):
            te = f == k
            if len(set(yy[te])) < 2 or len(set(yy[~te])) < 2:
                continue
            a.append(roc_auc_score(yy[te], score(clone(mdl).fit(x[~te], yy[~te]), x[te])))
        if a and np.mean(a) > best:
            best, bname = np.mean(a), name
    return bname


rows, picks = [], {k: Counter() for k in XS}
for rep in range(REPS):
    outer = split(grp, 42 + rep)          # same outer partitions as the manuscript benchmark
    for fs, x in XS.items():
        a = []
        for k in range(5):
            te = outer == k
            if len(set(y[te])) < 2 or len(set(y[~te])) < 2:
                continue
            name = inner_pick(x[~te], y[~te], grp[~te], 10_000 + rep * 10 + k)
            picks[fs][name] += 1
            a.append(roc_auc_score(y[te], score(clone(MODELS[name]).fit(x[~te], y[~te]), x[te])))
        rows.append(dict(rep=rep, features=fs, auc=np.mean(a)))
    if rep % 10 == 0:
        print(f"rep {rep}", flush=True)

r = pd.DataFrame(rows)
summ = r.groupby("features").auc.describe(percentiles=[.025, .5, .975])[["2.5%", "50%", "97.5%"]]
OUT.mkdir(parents=True, exist_ok=True)
r.to_csv(OUT / "per_partition.csv", index=False)
txt = ["# Nested algorithm selection, product-defect / product-system (86 inspections, 53 plants)", "",
       "Median AUC over 100 outer partitions [2.5, 97.5]; the algorithm is chosen inside each outer training set.", "",
       summ.round(3).to_string(), "",
       "Algorithm chosen (outer folds): " + "; ".join(f"{k}: {dict(v)}" for k, v in picks.items()), "",
       "References (fixed algorithms, from the Dec 9 audit, independent partitions): SVM text 0.699, "
       "RF text 0.629, LR text 0.615; FDA 3-class 0.46-0.49; last-year report count alone 0.57-0.61."]
(OUT / "RESULTS.md").write_text("\n".join(txt) + "\n")
print("\n".join(txt))
