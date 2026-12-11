"""
20261211_escalation_test.py
────────────────────────────────────────────────────────────────────────────
Layer-2 escalation test from escalation_test_specification.md (drafted
2026-12-10, before any text was joined to an outcome), run on the Redica
December 2026 corpus (Valisure 43-molecule set, 203 facilities).

Question: among DQA drug inspections FDA classified NAI or VAI, does the
483 text predict escalation within 36 months beyond what the class and the
facility's history already say?

Unit     : inspection in step00_redica_inspections_valisure43.csv with keep,
           DQA grade NAI or VAI, 2015 or later, coded 483, and the full
           36-month window observed (window end <= last date in the FDA
           inspection export).
Outcome  : next DQA inspection (>30 days later) within 36 months classified
           OAI, or a warning letter within 36 months.
Deviations from the spec, fixed before looking at results:
  - 66-40 import alerts are not included: no dated import-alert source is on
    disk (Redica's Data Availability sheet has counts only).
  - Warning letters = Redica "Warning Letter" documents (FDA, this workbook)
    plus the letters parsed in Data/21. Both cover these facilities only.
  - Computation fix made after the first run (2026-12-11), before any
    result was used: out-of-fold predictions are converted to within-fold
    percentile ranks before pooling. With 5-6 events per fold, raw
    probabilities from different folds carry different intercepts, and
    pooling them dropped even single-feature AUCs to ~0.5 (per-fold AUCs
    were 0.62-0.65). Mean per-fold AUC is reported alongside.
  - With ~25 events the tree model and the temporal holdout are reported but
    are expected to be noisy.
Baseline : VAI (vs NAI), number of observations, prior OAI or warning letter
           in the previous 5 years, years since the previous DQA inspection
           (capped at 10, plus a no-prior flag), country group (US, India,
           China, other), centered inspection year.
Text     : baseline + Critical/Major share, data-integrity, confirmed
           contamination, contamination-control risk, investigation failure,
           patient risk shares, cross-inspection repeat count, and the five
           non-quality-system manufacturing-system shares.
Models   : L2 logistic regression, C picked by inner facility-grouped CV
           (nested); random forest as a sensitivity check.
Evaluation:
  - Facility-grouped 5-fold CV, 20 repeats. AUC and precision in the top 10%
    of predicted risk, text minus baseline; 95% interval from a facility
    bootstrap of the repeat-averaged out-of-fold predictions.
  - Temporal holdout: fit on inspections before 2021, test on 2021 onward.
    PRIMARY CLAIM: text beats baseline on this holdout.
  - Sensitivity: 24-month window; inspections followed by another inspection.

No API calls. Output: facility_index/outputs/20261211_escalation_valisure43/
"""
from pathlib import Path
import re
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold, StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from scipy.stats import rankdata

warnings.filterwarnings("ignore")

HERE = Path(__file__).resolve().parent
TA = HERE.parent
BASE = TA.parents[1]
OUT = HERE / "outputs" / "20261211_escalation_valisure43"
S00 = TA / "step00_redica_inspections_valisure43.csv"
S02 = TA / "step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2_valisure43.csv"
INSP_RAW = BASE / "Data" / "14 - FDA - Inspection" / "raw" / "Inspections Details.xlsx"
REDICA = BASE / "Data" / "07 - Redica" / "raw" / "Valisure43_Sites_AllTabs_RedicaDec26.xlsx"
WL21 = BASE / "Data" / "21 - FDA - Warning Letter" / "processed" / "warning_letter_records.csv"

REPEATS, FOLDS, NBOOT, SEED = 20, 5, 1000, 20261211
TOP = 0.10

BASE_X = ["vai", "n_obs_total", "prior_esc5", "yrs_since_last", "no_prior", "c_india", "c_china",
          "c_other", "year_c"]
TEXT_X = ["severity_critmajor_share", "data_integrity_llm_share", "contamination_llm_share",
          "contamination_risk_llm_share", "investigation_llm_share", "patient_risk_llm_share",
          "n_repeat_cross_insp", "vc_productionsystem_share", "vc_materialssystem_share",
          "vc_facilitiesequipmentsystem_share", "vc_laboratorycontrolssystem_share",
          "vc_packaginglabelingsystem_share"]

# ── Data ────────────────────────────────────────────────────────────────
g = pd.read_csv(S00, parse_dates=["insp_date"])
g = g[g.keep.astype(str) == "True"]
s02 = pd.read_csv(S02, parse_dates=["snapshot_date"]).rename(columns={"snapshot_date": "insp_date"})
d = g[["fei", "insp_date", "dqa_grade"]].merge(s02, on=["fei", "insp_date"])
feis = set(d.fei)

print("Loading FDA inspection export (slow)...")
I = pd.read_excel(INSP_RAW)
INSP_END = pd.to_datetime(I["Inspection End Date"]).max()
I["fei"] = pd.to_numeric(I["FEI Number"], errors="coerce")
I = I[I.fei.isin(feis)].copy()
I["fei"] = I.fei.astype(int)
I["date"] = pd.to_datetime(I["Inspection End Date"])
I["cls"] = I.Classification.str.extract(r"\((NAI|VAI|OAI)\)", expand=False)
country = I.groupby("fei")["Country/Area"].agg(lambda s: s.mode().iloc[0])
I = I[I["Project Area"].eq("Drug Quality Assurance")]

# Warning letters: Redica WL documents + Data/21 parsed letters
obs = pd.read_excel(REDICA, sheet_name="483 Observations + WL")
sites = pd.read_excel(REDICA, sheet_name="Site List")
sites["sid"] = sites["Site Redica Id"].astype(str).str.extract(r"(RSI\d+)", expand=False)
obs["sid"] = obs["Site Redica Id"].astype(str).str.extract(r"(RSI\d+)", expand=False)
wl = obs[obs["Document Type"].astype(str).str.contains("warning", case=False)]
wl = wl.merge(sites[["sid", "FEI"]], on="sid")[["FEI", "Date Issued"]].drop_duplicates()
wl.columns = ["fei", "date"]
w21 = pd.read_csv(WL21)
w21 = pd.concat([w21[["search_fei", "wl_date"]].set_axis(["fei", "date"], axis=1),
                 w21[["primary_fei", "wl_date"]].set_axis(["fei", "date"], axis=1)])
WL = pd.concat([wl, w21])
WL["fei"] = pd.to_numeric(WL.fei, errors="coerce")
WL["date"] = pd.to_datetime(WL.date, errors="coerce")
WL = WL.dropna().drop_duplicates()
WL["fei"] = WL.fei.astype(int)
print(f"  FDA DQA inspections at corpus facilities: {len(I)}; warning letters: {len(WL)} "
      f"at {WL.fei.nunique()} facilities; export ends {INSP_END.date()}")


def outcome(fei, t0, m):
    t1 = t0 + pd.DateOffset(months=m)
    nx = I[(I.fei == fei) & (I.date > t0 + pd.Timedelta(days=30))]
    win = nx[nx.date <= t1]
    w = WL[(WL.fei == fei) & (WL.date > t0) & (WL.date <= t1)]
    return dict(complete=t1 <= INSP_END, reinsp=len(win) > 0,
                oai=bool((win.cls == "OAI").any()), wl=len(w) > 0)


def history(fei, t0):
    prev = I[(I.fei == fei) & (I.date < t0 - pd.Timedelta(days=30))]
    lo = t0 - pd.DateOffset(years=5)
    prior = bool(((prev.date >= lo) & (prev.cls == "OAI")).any()) or \
        bool(((WL.fei == fei) & (WL.date < t0) & (WL.date >= lo)).any())
    yrs = (t0 - prev.date.max()).days / 365.25 if len(prev) else np.nan
    return dict(prior_esc5=float(prior), yrs_since_last=min(yrs, 10) if len(prev) else 10.0,
                no_prior=float(not len(prev)))


d = d[d.dqa_grade.isin(["NAI", "VAI"]) & (d.insp_date.dt.year >= 2015)].copy()
for m in (36, 24):
    o = pd.DataFrame([outcome(f, t, m) for f, t in zip(d.fei, d.insp_date)], index=d.index)
    d[f"complete{m}"], d[f"reinsp{m}"] = o.complete, o.reinsp
    d[f"oai{m}"], d[f"wl{m}"] = o.oai, o.wl
    d[f"esc{m}"] = (o.oai | o.wl).astype(int)
d = d.join(pd.DataFrame([history(f, t) for f, t in zip(d.fei, d.insp_date)], index=d.index))
cg = d.fei.map(country).fillna("Other")
d["c_india"], d["c_china"] = (cg == "India").astype(float), (cg == "China").astype(float)
d["c_other"] = (~cg.isin(["United States", "India", "China"])).astype(float)
d["vai"] = (d.dqa_grade == "VAI").astype(float)
d["year"] = d.insp_date.dt.year
d["year_c"] = d.year - d.year.mean()
d[TEXT_X] = d[TEXT_X].fillna(0)


# ── Models ──────────────────────────────────────────────────────────────
def logit(X, y, groups, rng):
    """L2 logistic with C picked by inner facility-grouped CV."""
    best, best_auc = 1.0, -1
    k = min(4, len(np.unique(groups)))
    for C in (0.01, 0.03, 0.1, 0.3, 1.0):
        p = np.full(len(y), np.nan)
        for tr, te in GroupKFold(k).split(X, y, groups):
            if y[tr].sum() == 0:
                continue
            m = make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=2000)).fit(X[tr], y[tr])
            p[te] = m.predict_proba(X[te])[:, 1]
        ok = ~np.isnan(p)
        if len(np.unique(y[ok])) == 2:
            a = roc_auc_score(y[ok], p[ok])
            if a > best_auc:
                best, best_auc = C, a
    return make_pipeline(StandardScaler(), LogisticRegression(C=best, max_iter=2000)).fit(X, y)


def forest(X, y, groups, rng):
    return RandomForestClassifier(n_estimators=500, min_samples_leaf=5, class_weight="balanced_subsample",
                                  random_state=int(rng.integers(1e9))).fit(X, y)


def prec_top(y, p, q=TOP):
    k = max(1, int(round(q * len(y))))
    return y[np.argsort(-p)[:k]].mean()


def grouped_oof(df, ycol, cols, fit):
    X, y, grp = df[cols].to_numpy(float), df[ycol].to_numpy(int), df.fei.to_numpy()
    rng = np.random.default_rng(SEED)
    P = np.zeros((REPEATS, len(y)))
    fold_auc = []
    for r in range(REPEATS):
        cv = StratifiedGroupKFold(FOLDS, shuffle=True, random_state=SEED + r)
        for tr, te in cv.split(X, y, grp):
            p = fit(X[tr], y[tr], grp[tr], rng).predict_proba(X[te])[:, 1]
            P[r, te] = rankdata(p) / len(te)          # within-fold percentile
            fold_auc.append(roc_auc_score(y[te], p) if len(np.unique(y[te])) == 2 else np.nan)
    return P, np.array(fold_auc)


def boot_delta(y, pb, pt, grp):
    rng = np.random.default_rng(SEED)
    u = np.unique(grp)
    idx = {f: np.where(grp == f)[0] for f in u}
    da, dp = [], []
    for _ in range(NBOOT):
        s = np.concatenate([idx[f] for f in rng.choice(u, len(u))])
        if len(np.unique(y[s])) < 2:
            continue
        da.append(roc_auc_score(y[s], pt[s]) - roc_auc_score(y[s], pb[s]))
        dp.append(prec_top(y[s], pt[s]) - prec_top(y[s], pb[s]))
    return np.percentile(da, [2.5, 97.5]), np.percentile(dp, [2.5, 97.5])


def evaluate(df, ycol, label, fit, mname):
    y, grp = df[ycol].to_numpy(int), df.fei.to_numpy()
    Pb, fb = grouped_oof(df, ycol, BASE_X, fit)
    Pt, ft = grouped_oof(df, ycol, BASE_X + TEXT_X, fit)
    ab = np.array([roc_auc_score(y, p) for p in Pb])
    at = np.array([roc_auc_score(y, p) for p in Pt])
    pb, pt = Pb.mean(0), Pt.mean(0)
    ci_a, ci_p = boot_delta(y, pb, pt, grp)
    return dict(analysis=label, model=mname, eval="grouped CV", n=len(y), facilities=len(np.unique(grp)),
                events=int(y.sum()), auc_base=ab.mean(), auc_text=at.mean(), d_auc=(at - ab).mean(),
                d_auc_lo=ci_a[0], d_auc_hi=ci_a[1], top10_base=prec_top(y, pb), top10_text=prec_top(y, pt),
                d_top10=prec_top(y, pt) - prec_top(y, pb), d_top10_lo=ci_p[0], d_top10_hi=ci_p[1],
                share_text_better=(at > ab).mean(), fold_auc_base=np.nanmean(fb),
                fold_auc_text=np.nanmean(ft))


def temporal(df, ycol, label, fit, mname, cut=2021):
    tr, te = df[df.year < cut], df[df.year >= cut]
    rng = np.random.default_rng(SEED)
    res = dict(analysis=label, model=mname, eval=f"train <{cut}, test {cut}+", n=len(te),
               facilities=te.fei.nunique(), events=int(te[ycol].sum()), n_train=len(tr),
               events_train=int(tr[ycol].sum()))
    if te[ycol].nunique() < 2 or tr[ycol].sum() < 2:
        return res
    y = te[ycol].to_numpy(int)
    pb = fit(tr[BASE_X].to_numpy(float), tr[ycol].to_numpy(int), tr.fei.to_numpy(), rng).predict_proba(
        te[BASE_X].to_numpy(float))[:, 1]
    pt = fit(tr[BASE_X + TEXT_X].to_numpy(float), tr[ycol].to_numpy(int), tr.fei.to_numpy(), rng).predict_proba(
        te[BASE_X + TEXT_X].to_numpy(float))[:, 1]
    ci_a, ci_p = boot_delta(y, pb, pt, te.fei.to_numpy())
    res.update(auc_base=roc_auc_score(y, pb), auc_text=roc_auc_score(y, pt),
               d_auc=roc_auc_score(y, pt) - roc_auc_score(y, pb), d_auc_lo=ci_a[0], d_auc_hi=ci_a[1],
               top10_base=prec_top(y, pb), top10_text=prec_top(y, pt),
               d_top10=prec_top(y, pt) - prec_top(y, pb), d_top10_lo=ci_p[0], d_top10_hi=ci_p[1])
    return res


main = d[d.complete36].copy()
s24 = d[d.complete24].copy()
re36 = main[main.reinsp36].copy()
print(f"\nPrimary sample: {len(main)} inspections at {main.fei.nunique()} facilities, "
      f"{main.esc36.sum()} escalations (OAI {main.oai36.sum()}, WL {main.wl36.sum()})")

rows = [temporal(main, "esc36", "primary 36m", logit, "logistic"),
        evaluate(main, "esc36", "primary 36m", logit, "logistic"),
        temporal(main, "esc36", "primary 36m", forest, "forest"),
        evaluate(main, "esc36", "primary 36m", forest, "forest"),
        evaluate(s24, "esc24", "24m window", logit, "logistic"),
        evaluate(re36, "esc36", "36m, re-inspected only", logit, "logistic"),
        evaluate(main.assign(o=main.oai36.astype(int)), "o", "36m, next OAI only", logit, "logistic")]
R = pd.DataFrame(rows)

# Descriptive: single-feature AUCs and escalation by Critical/Major tercile
y = main.esc36.to_numpy()
uni = pd.DataFrame([dict(feature=c, auc=roc_auc_score(y, main[c]),
                         mean_esc=main.loc[main.esc36 == 1, c].mean(),
                         mean_no=main.loc[main.esc36 == 0, c].mean()) for c in BASE_X + TEXT_X
                    if main[c].nunique() > 1])
main["cm_tercile"] = pd.qcut(main.severity_critmajor_share.rank(method="first"), 3, labels=["low", "mid", "high"])
terc = main.groupby(["dqa_grade", "cm_tercile"], observed=True).esc36.agg(["size", "sum", "mean"])

OUT.mkdir(parents=True, exist_ok=True)
R.to_csv(OUT / "results.csv", index=False)
uni.to_csv(OUT / "single_feature_auc.csv", index=False)
main.to_csv(OUT / "rows_36m.csv", index=False)
txt = ["# Escalation test, Valisure 43 Redica corpus (run 2026-12-11)", "",
       f"Primary sample: {len(main)} NAI/VAI DQA inspections (2015+) at {main.fei.nunique()} facilities with "
       f"36 months of follow-up (FDA export ends {INSP_END.date()}).",
       f"Escalations: {int(main.esc36.sum())} ({main.esc36.mean():.1%}); next-inspection OAI "
       f"{int(main.oai36.sum())}, warning letter {int(main.wl36.sum())}.",
       f"By class: {main.groupby('dqa_grade').esc36.agg(['size', 'sum']).to_dict('index')}", "",
       "## Model comparison (text = baseline + text features)", "",
       R.round(3).to_string(index=False), "",
       "## Single-feature AUC (36m sample, no model)", "", uni.round(3).to_string(index=False), "",
       "## Escalation by class and Critical/Major share tercile", "", terc.round(3).to_string(), ""]
(OUT / "RESULTS.md").write_text("\n".join(txt))
print("\n".join(txt))
