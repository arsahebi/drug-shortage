"""
20261214_silent_problem_valisure42.py
────────────────────────────────────────────────────────────────────────────
Runs the plan in 20261214_silent_problem_specification.md (committed
6b73d45 before this script joined any outcome): do products from VAI plants
whose 483 findings look like OAI findings fail Valisure 42-drug testing more
often than products from other VAI plants?

No API calls. Output: outputs/20261214_silent_problem/
"""
from pathlib import Path
import re
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
TA = HERE.parent
ROOT = TA.parents[1]
OUT = HERE / "outputs" / "20261214_silent_problem"
VAL = ROOT / "Data" / "08 - Valisure" / "raw" / "DoD Final 42 Drug Scores with ANDA and NDC info (2).xlsx"
PP = ROOT / "Data" / "19 - ProPublica" / "raw" / "ndc_fei.csv"
S00 = TA / "step00_redica_inspections_valisure43.csv"
S01 = TA / "step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2_valisure43.csv"
TEST_DATE = pd.Timestamp("2024-01-01")
PRODUCT_SYSTEMS = {"ProductionSystem", "LaboratoryControlsSystem", "MaterialsSystem", "PackagingLabelingSystem"}
SIGNALS = {"S1": "Critical/Major share", "S2": "Product-system Critical/Major share",
           "S3": "Patient-risk share", "S4": "Data-integrity share",
           "S5": "Confirmed-contamination share", "S6": "Product-quality composite"}
PERF = ("Dosage", "Dissolution")
CONTAM = ("Carcinogens", "Toxic", "Talc")


# ── Valisure product rows ───────────────────────────────────────────────
def ndc9(x):
    a, b = x.split("-")[:2]
    return a.zfill(5) + b.zfill(4)


rows = []
for drug, d in pd.read_excel(VAL, sheet_name=None, header=None).items():
    hdr = [re.sub(r"\s+", " ", str(c)).strip() for c in d.iloc[1]]
    ci, si, ai = hdr.index("Company"), hdr.index("SCORE"), hdr.index("Application Number")
    tests = list(range(si + 1, ai))
    for _, r in d.iloc[2:].iterrows():
        if pd.isna(r[ci]):
            continue
        failed = [hdr[k] for k in tests if str(r.iloc[k]).strip() not in ("--", "nan", "0", "")]
        ndcs = [str(v).strip() for v in r.iloc[ai + 1:] if pd.notna(v) and re.match(r"^\d{4,5}-\d{3,4}", str(v))]
        rows.append(dict(drug=drug, company=str(r[ci]).strip(), appl=str(r[ai]).strip(),
                         score=pd.to_numeric(r[si], errors="coerce"), failed=";".join(failed),
                         ndc9=sorted({ndc9(n) for n in ndcs})))
V = pd.DataFrame(rows)
V["fail_any"] = (V.score < 100).astype(int)
V["fail_perf"] = V.failed.apply(lambda s: int(any(t.startswith(PERF) for t in s.split(";") if t)))
V["fail_contam"] = V.failed.apply(lambda s: int(any(t.startswith(CONTAM) for t in s.split(";") if t)))
V["nda"] = V.appl.str.upper().str.startswith("NDA")
V["pid"] = np.arange(len(V))

# ── Plant link ──────────────────────────────────────────────────────────
pp = pd.read_csv(PP, dtype=str)
pp["ndc9"] = pp.ndc.map(lambda x: ndc9(x) if isinstance(x, str) and "-" in x else None)
pp["fei"] = pd.to_numeric(pp.fei, errors="coerce")
pp = pp.dropna(subset=["ndc9", "fei"])
pp["fei"] = pp.fei.astype(int)
country = pp.groupby("fei").country.agg(lambda s: s.mode().iloc[0] if s.notna().any() else None).map({"US": "United States", "IN": "India", "CN": "China"})
link = V[["pid", "ndc9"]].explode("ndc9").merge(pp[["ndc9", "fei"]].drop_duplicates(), on="ndc9")
plants = link.groupby("pid").fei.apply(lambda s: sorted(set(s)))
V["plants"] = V.pid.map(plants)
V["n_plants"] = V.plants.apply(lambda x: len(x) if isinstance(x, list) else 0)

# ── Inspection signals (from observation codes) ─────────────────────────
o = pd.read_csv(S01, parse_dates=["insp_date"])
t = lambda c: o[c].astype(str).str.lower().eq("true")
o["cm"] = o.severity_tier.isin(["Critical", "Major"])
o["prod"] = o.violation_category.isin(PRODUCT_SYSTEMS)
o["pr"], o["di"], o["ct"] = t("patient_risk_flag_llm"), t("data_integrity_flag_llm"), t("contamination_flag_llm")
o["pq"] = o.pr | o.di | o.ct
g = o.groupby(["fei", "insp_date"])
X = pd.DataFrame({"S1": g.cm.mean(), "S3": g.pr.mean(), "S4": g.di.mean(), "S5": g.ct.mean(),
                  "S6": g.pq.mean(), "n_obs": g.size()})
X["S2"] = o[o["prod"]].groupby(["fei", "insp_date"]).cm.mean()
X["S2"] = X.S2.fillna(0)
X = X.reset_index()
ins = pd.read_csv(S00, parse_dates=["insp_date"])
ins = ins[ins.keep.astype(str).eq("True") & ins.dqa_grade.isin(["NAI", "VAI", "OAI"])]
X = X.merge(ins[["fei", "insp_date", "dqa_grade"]], on=["fei", "insp_date"])
S = list(SIGNALS)

# thresholds from text of all graded inspections (no outcomes)
oai, vai = X[X.dqa_grade == "OAI"], X[X.dqa_grade == "VAI"]
TH = {s: {"T1 OAI median": oai[s].median(), "T2 OAI 25th pct": oai[s].quantile(.25),
          "T3 VAI top third": vai[s].quantile(2 / 3)} for s in S}

pre = X[X.insp_date < TEST_DATE].sort_values("insp_date")
last = pre.groupby("fei").tail(1).set_index("fei")
recent = pre[pre.insp_date >= TEST_DATE - pd.DateOffset(years=3)]
mean3 = recent.groupby("fei")[S].mean()


def product_plant_rows(single_only, exposure="last"):
    p = V[V.n_plants >= 1].explode("plants").rename(columns={"plants": "fei"})
    if single_only:
        p = p[p.n_plants == 1]
    p = p[p.fei.isin(last.index)].copy()
    p = p.join(last[["dqa_grade", "insp_date"] + S], on="fei")
    if exposure == "mean3":
        p = p.drop(columns=S).join(mean3, on="fei").dropna(subset=S)
    c = p.fei.map(country).fillna("Other")
    p["country"] = np.where(c.isin(["United States", "India", "China"]), c, "Other")
    return p.reset_index(drop=True)


# ── Models ──────────────────────────────────────────────────────────────
def logit(d, var, y, adjust_country):
    d = d[d.groupby("drug")[y].transform("nunique") == 2]
    if d[var].nunique() < 2 or d[y].sum() < 3:
        return dict(OR=np.nan, lo=np.nan, hi=np.nan, p=np.nan, n_model=len(d))
    Xm = pd.get_dummies(d[["drug"]], drop_first=True).astype(float)
    if adjust_country:
        Xm = Xm.join(pd.get_dummies(d.country, prefix="c").drop(columns="c_United States", errors="ignore").astype(float))
    Xm.insert(0, var, d[var].astype(float))
    Xm = sm.add_constant(Xm)
    try:
        m = sm.GLM(d[y], Xm, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": d.fei})
        lo, hi = np.exp(m.conf_int().loc[var])
        return dict(OR=np.exp(m.params[var]), lo=lo, hi=hi, p=m.pvalues[var], n_model=len(d))
    except Exception as e:
        return dict(OR=np.nan, lo=np.nan, hi=np.nan, p=np.nan, n_model=len(d), err=str(e)[:60])


def grouped(p, s, th):
    v = p.copy()
    isA = (v.dqa_grade == "VAI") & (v[s] >= th) & (v[s] > 0)
    v["group"] = np.where(v.dqa_grade == "OAI", "C OAI", np.where(isA, "A silent", np.where(v.dqa_grade == "VAI", "B VAI other", "NAI")))
    return v


def family(p, label, outcomes=("fail_any",)):
    out = []
    for s in S:
        for tname, th in TH[s].items():
            v = grouped(p, s, th)
            for y in outcomes:
                rate = v.groupby("group")[y].agg(["size", "mean"])
                ab = v[v.group.isin(["A silent", "B VAI other"])].assign(A=lambda x: (x.group == "A silent").astype(int))
                ac = v[v.group.isin(["A silent", "C OAI"])].assign(A=lambda x: (x.group == "A silent").astype(int))
                r = dict(sample=label, outcome=y, signal=s, signal_name=SIGNALS[s], threshold=tname, cut=round(th, 3),
                         **{f"n_{k[0]}": int(rate.loc[k, "size"]) if k in rate.index else 0 for k in ["A silent", "B VAI other", "C OAI"]},
                         **{f"fail_{k[0]}": rate.loc[k, "mean"] if k in rate.index else np.nan for k in ["A silent", "B VAI other", "C OAI"]},
                         plants_A=int(v[v.group == "A silent"].fei.nunique()))
                for tag, dd in (("AvsB", ab), ("AvsC", ac)):
                    for adj in (False, True):
                        res = logit(dd, "A", y, adj)
                        k = f"{tag}{'_ctry' if adj else ''}"
                        r.update({f"{k}_OR": res["OR"], f"{k}_lo": res["lo"], f"{k}_hi": res["hi"], f"{k}_p": res["p"]})
                out.append(r)
    return pd.DataFrame(out)


main = product_plant_rows(single_only=True)
allp = product_plant_rows(single_only=False)
m3 = product_plant_rows(single_only=True, exposure="mean3")
nonda = main[~main.nda]

F = family(main, "primary: single-plant products", ("fail_any", "fail_perf", "fail_contam"))
prim = F.outcome.eq("fail_any")
F.loc[prim, "AvsB_p_holm18"] = multipletests(F.loc[prim, "AvsB_p"].fillna(1), method="holm")[1]
SENS = pd.concat([family(allp, "sens: all product x plant pairs"), family(m3, "sens: mean of inspections 2021-2023"),
                  family(nonda, "sens: NDA excluded")])

# Continuous signals among VAI products, per 10 pp
cont = []
for lab, p in (("VAI products", main[main.dqa_grade == "VAI"]), ("all graded products", main)):
    for s in S:
        for adj in (False, True):
            r = logit(p.assign(x=p[s] * 10), "x", "fail_any", adj)
            cont.append(dict(sample=lab, signal=s, signal_name=SIGNALS[s], country_adjusted=adj,
                             OR_per_10pp=r["OR"], lo=r["lo"], hi=r["hi"], p=r["p"], n=r["n_model"]))
CONT = pd.DataFrame(cont)

# Country view
cls = main.groupby("dqa_grade").fail_any.agg(["size", "sum", "mean"])
ctry = main.groupby("country").fail_any.agg(["size", "sum", "mean"])
ctry_cls = main.pivot_table(index="country", columns="dqa_grade", values="fail_any", aggfunc=["size", "mean"])
ctry_type = main.groupby("country")[["fail_perf", "fail_contam"]].mean()
cty_models = []
for c in ("India", "China", "Other"):
    sub = main[main.country.isin(["United States", c])].assign(x=lambda d: (d.country == c).astype(int))
    r = logit(sub, "x", "fail_any", False)
    cty_models.append(dict(contrast=f"{c} vs US", **r))
oai_flag = main.assign(x=(main.dqa_grade == "OAI").astype(int))
for adj in (False, True):
    r = logit(oai_flag, "x", "fail_any", adj)
    cty_models.append(dict(contrast=f"OAI vs NAI/VAI{' (country adj.)' if adj else ''}", **r))
CTY = pd.DataFrame(cty_models)
within = []
for c in ("India", "United States"):
    sub = main[main.country == c]
    for s in S:
        v = grouped(sub, s, TH[s]["T1 OAI median"])
        ab = v[v.group.isin(["A silent", "B VAI other"])].assign(A=lambda x: (x.group == "A silent").astype(int))
        rate = ab.groupby("group").fail_any.agg(["size", "mean"])
        r = logit(ab, "A", "fail_any", False)
        within.append(dict(country=c, signal=s, signal_name=SIGNALS[s],
                           n_A=int(rate["size"].get("A silent", 0)), fail_A=rate["mean"].get("A silent", np.nan),
                           n_B=int(rate["size"].get("B VAI other", 0)), fail_B=rate["mean"].get("B VAI other", np.nan), **r))
WITHIN = pd.DataFrame(within)

# ── Write ───────────────────────────────────────────────────────────────
OUT.mkdir(parents=True, exist_ok=True)
F.to_csv(OUT / "group_definitions_primary.csv", index=False)
SENS.to_csv(OUT / "group_definitions_sensitivity.csv", index=False)
CONT.to_csv(OUT / "continuous_signals.csv", index=False)
CTY.to_csv(OUT / "country_models.csv", index=False)
WITHIN.to_csv(OUT / "within_country.csv", index=False)
main.drop(columns=["ndc9"]).to_csv(OUT / "analysis_rows_primary.csv", index=False)
th = pd.DataFrame(TH).T.round(3)
flow = pd.Series({"Valisure product rows": len(V), "linked to any plant": int((V.n_plants > 0).sum()),
                  "linked to one plant": int((V.n_plants == 1).sum()),
                  "single-plant rows with a graded 483 before 2024 (primary)": len(main),
                  "plants in primary": main.fei.nunique(),
                  "all product x plant pairs with a graded 483": len(allp)})
cols = ["signal", "threshold", "cut", "n_A", "n_B", "n_C", "plants_A", "fail_A", "fail_B", "fail_C",
        "AvsB_OR", "AvsB_lo", "AvsB_hi", "AvsB_p", "AvsB_p_holm18", "AvsB_ctry_OR", "AvsB_ctry_p", "AvsC_OR", "AvsC_p"]
txt = ["# Silent problem test: Valisure 42-drug scores vs 483 text", "",
       "Plan: 20261214_silent_problem_specification.md (commit 6b73d45, before outcomes were joined).", "",
       "## Sample flow", "", flow.to_string(), "",
       "## Thresholds (from text of all graded inspections)", "", th.to_string(), "",
       "## Failure by FDA class (primary sample)", "", cls.round(3).to_string(), "",
       "## Primary family: any failure, A vs B (18 definitions, Holm across 18)", "",
       F[prim][cols].round(3).to_string(index=False), "",
       "## Secondary outcomes (performance, contaminant), A vs B", "",
       F[~prim][["outcome"] + cols[:10] + ["AvsB_OR", "AvsB_p"]].round(3).to_string(index=False), "",
       "## Continuous signals, OR per 10 pp", "", CONT.round(3).to_string(index=False), "",
       "## Country", "", ctry.round(3).to_string(), "", ctry_type.round(3).to_string(), "",
       ctry_cls.round(3).to_string(), "", CTY.round(3).to_string(index=False), "",
       "## A vs B within country (T1 threshold)", "", WITHIN.round(3).to_string(index=False), "",
       "## Sensitivity samples, any failure, A vs B", "",
       SENS[["sample", "signal", "threshold", "n_A", "n_B", "fail_A", "fail_B", "AvsB_OR", "AvsB_p"]].round(3).to_string(index=False)]
(OUT / "RESULTS.md").write_text("\n".join(txt) + "\n")
print("\n".join(txt))
