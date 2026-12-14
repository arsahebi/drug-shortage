"""
20261214b_mechanism_country_valisure42.py
────────────────────────────────────────────────────────────────────────────
Round 2 of the Valisure 42-drug analysis, following
20261214b_mechanism_country_specification.md (commit 571d7f6, written before
this script ran):
  - unit = plant x drug (repackager labels pooled)
  - three mechanism-matched hypotheses (M1-M3)
  - named India / China vs US comparisons
  - round-1 group-A definitions rerun on the new unit

Linear probability models with drug fixed effects and plant-clustered
standard errors. No API calls. Output: outputs/20261214b_mechanism_country/
"""
from pathlib import Path
import re
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
TA = HERE.parent
ROOT = TA.parents[1]
OUT = HERE / "outputs" / "20261214b_mechanism_country"
VAL = ROOT / "Data" / "08 - Valisure" / "raw" / "DoD Final 42 Drug Scores with ANDA and NDC info (2).xlsx"
PP = ROOT / "Data" / "19 - ProPublica" / "raw" / "ndc_fei.csv"
S00 = TA / "step00_redica_inspections_valisure43.csv"
S01 = TA / "step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2_valisure43.csv"
TEST_DATE = pd.Timestamp("2024-01-01")
CHEM = r"nitrosamin|impurit|benzene|solvent|residual|heavy metal|\blead\b|talc|asbestos|chemical"
PRODUCT_SYSTEMS = {"ProductionSystem", "LaboratoryControlsSystem", "MaterialsSystem", "PackagingLabelingSystem"}
CAT = {"perf": lambda t: t in ("Dissolution", "Dosage"),
       "tox": lambda t: t.startswith("Toxic Elements") or t == "Talc",
       "carc": lambda t: t.startswith("Carcinogens")}
CAT["contam"] = lambda t: CAT["tox"](t) or CAT["carc"](t)
CAT["any"] = lambda t: True


def ndc9(x):
    a, b = x.split("-")[:2]
    return a.zfill(5) + b.zfill(4)


def pts(v):
    try:
        return abs(float(v))
    except (TypeError, ValueError):
        return 0.0


# ── Valisure labels with per-category results ───────────────────────────
rows = []
for drug, d in pd.read_excel(VAL, sheet_name=None, header=None).items():
    hdr = [re.sub(r"\s+", " ", str(c)).strip() for c in d.iloc[1]]
    ci, si, ai = hdr.index("Company"), hdr.index("SCORE"), hdr.index("Application Number")
    tests = {hdr[k]: k for k in range(si + 1, ai)}
    for _, r in d.iloc[2:].iterrows():
        if pd.isna(r[ci]):
            continue
        rec = dict(drug=drug, company=str(r[ci]).strip(), appl=str(r[ai]).strip(),
                   score=pd.to_numeric(r[si], errors="coerce"),
                   ndc9=sorted({ndc9(str(v)) for v in r.iloc[ai + 1:]
                                if pd.notna(v) and re.match(r"^\d{4,5}-\d{3,4}", str(v))}))
        for c, f in CAT.items():
            cols = [k for t, k in tests.items() if f(t)]
            rec[f"has_{c}"] = bool(cols)
            p = sum(pts(r.iloc[k]) for k in cols)
            rec[f"pts_{c}"] = p if cols else np.nan
            rec[f"fail_{c}"] = float(p > 0) if cols else np.nan
        rows.append(rec)
V = pd.DataFrame(rows)

pp = pd.read_csv(PP, dtype=str)
pp["ndc9"] = pp.ndc.map(lambda x: ndc9(x) if isinstance(x, str) and "-" in x else None)
pp["fei"] = pd.to_numeric(pp.fei, errors="coerce")
pp = pp.dropna(subset=["ndc9", "fei"])
pp["fei"] = pp.fei.astype(int)
cmap = {"US": "United States", "IN": "India", "CN": "China"}
country = pp.groupby("fei").country.agg(lambda s: s.mode().iloc[0] if s.notna().any() else None)
country = country.map(lambda c: cmap.get(c, "Other"))
V["lid"] = np.arange(len(V))
lk = V[["lid", "ndc9"]].explode("ndc9").merge(pp[["ndc9", "fei"]].drop_duplicates(), on="ndc9")
plants = lk.groupby("lid").fei.apply(lambda s: sorted(set(s)))
V["plants"] = V.lid.map(plants)
L = V[V.plants.apply(lambda x: isinstance(x, list) and len(x) == 1)].copy()
L["fei"] = L.plants.str[0]

# plant x drug unit
agg = {"company": "nunique", "lid": "size"}
for c in CAT:
    agg.update({f"fail_{c}": "mean", f"pts_{c}": "mean", f"has_{c}": "max"})
U = L.groupby(["fei", "drug"]).agg(agg).rename(columns={"lid": "n_labels", "company": "n_companies"}).reset_index()
for c in CAT:
    U[f"y_{c}"] = np.where(U[f"has_{c}"], (U[f"fail_{c}"] >= .5).astype(float), np.nan)
U["country"] = U.fei.map(country).fillna("Other")

# ── 483 exposures at the last kept inspection before 2024 ───────────────
o = pd.read_csv(S01, parse_dates=["insp_date"])
tf = lambda c: o[c].astype(str).str.lower().eq("true")
o["lab_di"] = o.violation_category.eq("LaboratoryControlsSystem") | tf("data_integrity_flag_llm")
o["mat"] = o.violation_category.eq("MaterialsSystem")
o["chem"] = tf("contamination_flag_llm") & o.obs_text_clean.str.lower().str.contains(CHEM, regex=True)
o["cm"] = o.severity_tier.isin(["Critical", "Major"])
o["prod"] = o.violation_category.isin(PRODUCT_SYSTEMS)
o["pr"], o["di"], o["ct"] = tf("patient_risk_flag_llm"), tf("data_integrity_flag_llm"), tf("contamination_flag_llm")
o["pq"] = o.pr | o.di | o.ct
g = o.groupby(["fei", "insp_date"])
X = pd.DataFrame({"E1": g.lab_di.mean(), "E2": g.mat.mean(), "E3": g.chem.max().astype(float),
                  "S1": g.cm.mean(), "S3": g.pr.mean(), "S4": g.di.mean(), "S5": g.ct.mean(), "S6": g.pq.mean()})
X["S2"] = o[o["prod"]].groupby(["fei", "insp_date"]).cm.mean()
X = X.fillna({"S2": 0}).reset_index()
ins = pd.read_csv(S00, parse_dates=["insp_date"])
ins = ins[ins.keep.astype(str).eq("True")]
X = X.merge(ins[["fei", "insp_date", "dqa_grade"]], on=["fei", "insp_date"])
X["dqa_grade"] = X.dqa_grade.fillna("unknown")
last = X[X.insp_date < TEST_DATE].sort_values("insp_date").groupby("fei").tail(1).set_index("fei")
D = U.join(last, on="fei", how="inner")


def lpm(d, x, y, extra=""):
    d = d.dropna(subset=[x, y])
    d = d[d.groupby("drug")[y].transform("nunique") >= 2]          # drugs with variation
    if len(d) < 10 or d[x].nunique() < 2:
        return dict(b=np.nan, lo=np.nan, hi=np.nan, p=np.nan, n=len(d), plants=d.fei.nunique())
    m = smf.ols(f"{y} ~ {x} + C(drug){extra}", d).fit(cov_type="cluster", cov_kwds={"groups": d.fei})
    term = [t for t in m.params.index if t == x or t.startswith(x + "[")][0]
    lo, hi = m.conf_int().loc[term]
    return dict(b=m.params[term], lo=lo, hi=hi, p=m.pvalues[term], n=len(d), plants=d.fei.nunique())


CTRY = " + C(country, Treatment('United States'))"

# ── M1-M3 ───────────────────────────────────────────────────────────────
M = []
for h, x, ycat, scale in (("M1 lab/DI -> dissolution or dosage", "E1", "perf", 10),
                          ("M2 materials -> toxic elements or talc", "E2", "tox", 10),
                          ("M3 chemical contamination -> carcinogens", "E3", "carc", 1)):
    d = D[D[f"has_{ycat}"]].copy()
    d["x"] = d[x] * 10 if scale == 10 else d[x]          # share 0-1 -> units of 10 pp
    for out, y in (("failed (plant x drug)", f"y_{ycat}"), ("points lost", f"pts_{ycat}")):
        for adj, extra in (("no", ""), ("country", CTRY)):
            r = lpm(d, "x", y, extra)
            M.append(dict(hypothesis=h, outcome=out, country_adjusted=adj, exposed_units=int((d[x] > 0).sum()),
                          units=len(d), base_rate=d[f"y_{ycat}"].mean(), **r))
M = pd.DataFrame(M)
prim = M.outcome.eq("failed (plant x drug)") & M.country_adjusted.eq("no")
M.loc[prim, "p_holm3"] = multipletests(M.loc[prim, "p"].fillna(1), method="holm")[1]

# ── Country ─────────────────────────────────────────────────────────────
CR = []
desc = []
for cat, lab in (("any", "any failure"), ("perf", "dissolution or dosage"), ("contam", "contaminant (carcinogen, toxic element, talc)")):
    d = D[D[f"has_{cat}"]].copy()
    desc.append(d.groupby("country").agg(units=("fei", "size"), plants=("fei", "nunique"),
                                         fail=(f"y_{cat}", "mean"), points=(f"pts_{cat}", "mean")).assign(outcome=lab))
    for comp in ("India", "China", "Other"):
        for version, extra in (("drug only", ""), ("+ FDA class", " + C(dqa_grade)")):
            for out, y in (("failed", f"y_{cat}"), ("points lost", f"pts_{cat}")):
                dd = d[d.country.isin(["United States", comp])].assign(xc=lambda z: (z.country == comp).astype(float))
                r = lpm(dd, "xc", y, extra)
                CR.append(dict(outcome=lab, measure=out, contrast=f"{comp} vs US", version=version, **r))
CR = pd.DataFrame(CR)
DESC = pd.concat(desc).reset_index()

# FDA class itself (for context)
G = []
for out, y in (("failed", "y_any"), ("points lost", "pts_any")):
    dd = D[D.dqa_grade.isin(["NAI", "VAI", "OAI"])].assign(oai=lambda z: (z.dqa_grade == "OAI").astype(float))
    for adj, extra in (("no", ""), ("country", CTRY)):
        G.append(dict(contrast="OAI vs NAI/VAI", measure=out, country_adjusted=adj, **lpm(dd, "oai", y, extra)))
G = pd.DataFrame(G)

# ── Round-1 definitions on the plant x drug unit ────────────────────────
graded = X[X.dqa_grade.isin(["NAI", "VAI", "OAI"])]
oai, vai = graded[graded.dqa_grade == "OAI"], graded[graded.dqa_grade == "VAI"]
R1 = []
for s in ("S1", "S2", "S3", "S4", "S5", "S6"):
    for tname, th in (("T1 OAI median", oai[s].median()), ("T2 OAI 25th pct", oai[s].quantile(.25)),
                      ("T3 VAI top third", vai[s].quantile(2 / 3))):
        v = D[D.dqa_grade == "VAI"].assign(A=lambda z: ((z[s] >= th) & (z[s] > 0)).astype(float))
        r = lpm(v, "A", "y_any")
        rc = lpm(v, "A", "y_any", CTRY)
        R1.append(dict(signal=s, threshold=tname, n_A=int(v.A.sum()), n_B=int((v.A == 0).sum()),
                       plants_A=v[v.A == 1].fei.nunique(), fail_A=v[v.A == 1].y_any.mean(),
                       fail_B=v[v.A == 0].y_any.mean(), diff_pp=100 * r["b"], lo_pp=100 * r["lo"],
                       hi_pp=100 * r["hi"], p=r["p"], diff_pp_country=100 * rc["b"], p_country=rc["p"]))
R1 = pd.DataFrame(R1)
R1["p_holm18"] = multipletests(R1.p.fillna(1), method="holm")[1]

# ── Write ───────────────────────────────────────────────────────────────
OUT.mkdir(parents=True, exist_ok=True)
for name, df in (("mechanism", M), ("country", CR), ("country_descriptive", DESC), ("fda_class", G),
                 ("round1_definitions_plant_drug", R1)):
    df.to_csv(OUT / f"{name}.csv", index=False)
D.to_csv(OUT / "analysis_units.csv", index=False)
flow = pd.Series({"labels in file": len(V), "labels linked to one plant": len(L),
                  "plant x drug units": len(U), "units with a coded 483 before 2024": len(D),
                  "plants": D.fei.nunique(), "labels per unit, mean": round(U.n_labels.mean(), 2),
                  "units with more than one label": int((U.n_labels > 1).sum())})
pct = lambda df, cols: df.assign(**{c: df[c] * 100 for c in cols})
txt = ["# Round 2: mechanism-matched tests and country (Valisure 42 drugs)", "",
       "Plan: 20261214b_mechanism_country_specification.md (commit 571d7f6). Effects are percentage-point",
       "differences in the chance a plant x drug fails (linear probability, drug fixed effects, plant-clustered).",
       "M1/M2: per 10 pp more of the inspection's observations in that category. M3: any vs none.", "",
       "## Sample", "", flow.to_string(), "",
       "## Mechanism-matched hypotheses", "",
       M.assign(**{c: np.where(M.outcome.str.startswith("failed"), M[c] * 100, M[c]) for c in ["b", "lo", "hi"]}).round(3).to_string(index=False), "",
       "## Country, descriptive (plant x drug units)", "", DESC.round(3).to_string(index=False), "",
       "## Country vs US, within drug (effects in pp for 'failed', points for 'points lost')", "",
       CR.assign(b=np.where(CR.measure == "failed", CR.b * 100, CR.b), lo=np.where(CR.measure == "failed", CR.lo * 100, CR.lo),
                 hi=np.where(CR.measure == "failed", CR.hi * 100, CR.hi)).round(3).to_string(index=False), "",
       "## FDA class, within drug", "", G.round(3).to_string(index=False), "",
       "## Round-1 group-A definitions on plant x drug units (A vs B among VAI, pp)", "",
       R1.round(3).to_string(index=False)]
(OUT / "RESULTS.md").write_text("\n".join(txt) + "\n")
print("\n".join(txt))
