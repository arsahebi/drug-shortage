"""
Independent audit, part B (2026-12-09): FAERS outcome labels, the headline
AUCs, and the within-VAI data-integrity model.

From scratch: labels are rebuilt from the quarterly case files and the step02
features; models use our own fold assignment and seeds (1000+r), not the
pipeline's partitions. Three robustness checks the pipeline did not run:
  1. baseline-only model: how well does last year's report count alone predict
     a "rise"? A post>pre label rewards low baselines (regression to the mean).
  2. text + baseline vs baseline: does text add anything beyond that?
  3. facility-block permutation: shuffle text rows between facilities and
     refit, to see how often chance alone reaches the observed AUC.
"""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[5]
TA = ROOT / "Analysis" / "Text Analysis"
VAL = ROOT / "Data" / "08 - Valisure" / "processed"
HERE = Path(__file__).parent
out = []

TEXT = ["severity_critmajor_share", "contamination_llm_share", "data_integrity_llm_share",
        "patient_risk_llm_share", "investigation_llm_share", "repeat_cross_insp_share",
        "scope_facilitywide_share", "cultural_root_cause_share", "vc_laboratorycontrolssystem_share",
        "vc_qualitysystem_share", "n_laboratorycontrolssystem_obs", "n_qualitysystem_obs",
        "joint_labcontrols_qualitysystem", "joint_labcontrols_dataintegrity",
        "joint_contamination_labcontrols", "joint_qualitysystem_production", "multi_domain_insp"]
MODELS = {"LR": make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=2000)),
          "RF": RandomForestClassifier(300, max_depth=4, min_samples_leaf=5, random_state=0, n_jobs=-1),
          "SVM": make_pipeline(StandardScaler(), SVC(C=1, gamma="scale"))}


def log(s):
    out.append(s); print(s)


# ── Build panels ─────────────────────────────────────────────────────────
grades = pd.read_csv(TA / "step00_redica_inspections.csv", parse_dates=["insp_date"])
grades = grades[grades.keep == True][["fei", "insp_date", "dqa_grade"]]
linked = set(pd.read_csv(VAL / "propublica_anda_fei_map.csv").query("n_fei_per_anda == 1").fei.astype(int))


def counts(tag):
    q = pd.read_csv(VAL / f"propublica_fei_ae_quarterly_single_cases{tag}.csv")
    q["qi"] = q.period.str[:4].astype(int) * 4 + q.period.str[-1].astype(int)
    return q.groupby(["fei", "qi"]).n_ae_serious.sum()


def panel(features_file, tag):
    f = pd.read_csv(TA / features_file, parse_dates=["snapshot_date"]).rename(columns={"snapshot_date": "insp_date"})
    f = f.merge(grades, on=["fei", "insp_date"])
    c = counts(tag)
    f["qi"] = f.insp_date.dt.year * 4 + f.insp_date.dt.quarter
    get = lambda r, ks: sum(c.get((r.fei, r.qi + k), 0) for k in ks)
    f["pre"] = f.apply(lambda r: get(r, (-4, -3, -2, -1)), axis=1)
    f["at"] = f.apply(lambda r: get(r, (0,)), axis=1)
    f["post"] = f.apply(lambda r: get(r, (1, 2, 3, 4)), axis=1)
    ok = (f.fei.isin(linked) & (f.qi - 4 >= 2015 * 4 + 1) & (f.qi + 4 <= 2026 * 4 + 1)
          & (f.pre + f["at"] >= 1))
    f = f[ok].copy()
    f["rise"] = (f.post > f.pre).astype(int)
    f["year"] = f.insp_date.dt.year
    return f


P = {"serious_all": panel("step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2.csv", ""),
     "defect_all": panel("step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2.csv", "_quality"),
     "defect_product": panel("step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2_prodsys.csv", "_quality")}
for k in P:
    P[k] = P[k][P[k].dqa_grade.isin(["NAI", "VAI", "OAI"]) & P[k][TEXT].notna().all(axis=1)]
paper_n = {"serious_all": "129", "defect_all": "102", "defect_product": "86/53"}
for k, d in P.items():
    log(f"[{'OK ' if (str(len(d)) == paper_n[k] or f'{len(d)}/{d.fei.nunique()}' == paper_n[k]) else 'DIFF'}] "
        f"{k}: n={len(d)} plants={d.fei.nunique()} rises={d.rise.sum()} (paper {paper_n[k]})")
P["defect_all_paired"] = P["defect_all"].merge(P["defect_product"][["fei", "insp_date"]], on=["fei", "insp_date"])


# ── Our own grouped CV ───────────────────────────────────────────────────
def folds(groups, rep):
    u = np.random.default_rng(1000 + rep).permutation(np.unique(groups))
    m = {g: i % 5 for i, g in enumerate(u)}
    return np.array([m[g] for g in groups])


def cv_auc(x, y, groups, model, reps=100):
    res = []
    for r in range(reps):
        f = folds(groups, r); a = []
        for k in range(5):
            te = f == k
            if len(set(y[te])) < 2 or len(set(y[~te])) < 2:
                continue
            m = clone(model).fit(x[~te], y[~te])
            s = m.predict_proba(x[te])[:, 1] if hasattr(m, "predict_proba") else m.decision_function(x[te])
            a.append(roc_auc_score(y[te], s))
        res.append(np.mean(a))
    return np.median(res), np.percentile(res, 2.5), np.percentile(res, 97.5)


def X(d, kind):
    fda = pd.get_dummies(d.dqa_grade).reindex(columns=["NAI", "VAI", "OAI"], fill_value=0).to_numpy(float)
    base = np.log1p(d[["pre"]].to_numpy(float))
    return {"text": d[TEXT].to_numpy(float), "FDA": fda, "baseline": base,
            "text+baseline": np.column_stack([d[TEXT].to_numpy(float), base])}[kind]


log("\nAUC, our partitions (median [2.5, 97.5] over 100):")
res = {}
for task in ["serious_all", "defect_all", "defect_product", "defect_all_paired"]:
    d = P[task]; y = d.rise.to_numpy(); g = d.fei.to_numpy()
    for mname in ["LR", "RF", "SVM"]:
        for kind in ["text", "FDA", "baseline", "text+baseline"]:
            if kind in ("baseline", "text+baseline") and task not in ("defect_product",):
                continue
            med, lo, hi = cv_auc(X(d, kind), y, g, MODELS[mname])
            res[(task, mname, kind)] = med
            log(f"  {task:18s} {mname:3s} {kind:14s} {med:.3f} [{lo:.3f}, {hi:.3f}]")
log("  paper: defect_product SVM text 0.702 / FDA 0.492; RF text 0.628 / FDA 0.469; paired all-system SVM 0.502")

# Facility-block permutation for the headline cell (SVM, defect_product, text).
d = P["defect_product"]; y = d.rise.to_numpy(); g = d.fei.to_numpy(); x = X(d, "text")
obs = res[("defect_product", "SVM", "text")]
rng = np.random.default_rng(7); null = []
feis = np.unique(g)
for i in range(200):
    # Reassign each facility's block of text rows to another facility's rows (cycle within equal block sizes).
    perm = np.arange(len(d))
    for size in np.unique(pd.Series(g).value_counts()):
        blocks = [np.where(g == f)[0] for f in feis if (g == f).sum() == size]
        order = rng.permutation(len(blocks))
        for b, o in zip(blocks, order):
            perm[b] = blocks[o]
    null.append(cv_auc(x[perm], y, g, MODELS["SVM"], reps=10)[0])
p = (1 + sum(n >= obs for n in null)) / (1 + len(null))
log(f"\nfacility-block permutation, SVM defect_product text: observed {obs:.3f}, "
    f"null median {np.median(null):.3f}, 95th pct {np.percentile(null, 95):.3f}, p={p:.3f}")

# Regression to the mean: is the FDA label tied to the baseline?
d = P["defect_product"]
log("\nbaseline report count by grade (defect_product): " +
    d.groupby("dqa_grade").pre.median().to_string().replace("\n", "; "))
log("rise rate by grade: " + d.groupby("dqa_grade").rise.mean().round(2).to_string().replace("\n", "; "))

# ── Within-VAI data-integrity burden, serious reports ────────────────────
s01 = pd.read_csv(TA / "step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2.csv", parse_dates=["insp_date"])
di = (s01.assign(x=s01.data_integrity_flag_llm.astype(str) == "True").groupby(["fei", "insp_date"]).x.mean() * 100).rename("di")
v = P["serious_all"].merge(di.reset_index(), on=["fei", "insp_date"])
v = v[v.dqa_grade == "VAI"]
bl = np.log1p(v.pre)
xx = pd.DataFrame({"const": 1., "di10": v["di"] / 10, "baseline": (bl - bl.mean()) / bl.std(),
                   "year": v.year - v.year.mean()})
fit = sm.GLM(v.post, xx, family=sm.families.Poisson()).fit(
    cov_type="cluster", cov_kwds={"groups": v.fei, "use_correction": True}, use_t=True)
lo, hi = np.exp(fit.conf_int().loc["di10"])
log(f"\nwithin-VAI serious, DI per 10 pp: n={len(v)} plants={v.fei.nunique()} "
    f"ratio {np.exp(fit.params['di10']):.4f} [{lo:.4f}, {hi:.4f}] p={fit.pvalues['di10']:.4f} "
    f"(paper 100/67, 1.0328 [1.0067, 1.0597], p=.0143)")

(HERE / "b_outcome_checks.txt").write_text("\n".join(out) + "\n")
