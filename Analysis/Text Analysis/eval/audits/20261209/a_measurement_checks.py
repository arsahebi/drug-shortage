"""
Independent audit, part A (2026-12-09): corpus, grades, extraction file,
aggregation, within-grade facts and human agreement.

Written from scratch: no imports from the pipeline scripts. Each check
recomputes a manuscript number from the earliest available file and prints
the manuscript value beside it. The LLM extraction itself is not re-run;
checks start from its saved output (step01).
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[5]
TA = ROOT / "Analysis" / "Text Analysis"
RED = ROOT / "Data" / "07 - Redica" / "Raw"
LAB = TA / "eval" / "labels_from_abdel"
out = []


def say(check, ours, paper, note=""):
    ok = "OK " if str(ours) == str(paper) else "DIFF"
    line = f"[{ok}] {check}: ours={ours} paper={paper} {note}"
    out.append(line)
    print(line)


# ── 1. Corpus from the raw Redica workbook ──────────────────────────────
obs_raw = pd.read_excel(RED / "Valisure14_FDA_483_Observations_WL_Deficiencies_OSU.xlsx", sheet_name=1)
site = pd.read_excel(RED / "Valisure14_Site_List.xlsx")
o = obs_raw[obs_raw["Document Type"] == "483"].merge(site[["Site Redica Id", "FEI"]], on="Site Redica Id", how="left")
o["date"] = pd.to_datetime(o["Date Issued"]).dt.normalize()
o["Observation/Deficiency Number"] = o["Observation/Deficiency Number"].astype(str).str.extract(r"(\d+)")[0].astype(int)
d = o[o.duplicated(["FEI", "date", "Observation/Deficiency Number"], keep=False)]
same_txt = d.groupby(["FEI", "date", "Observation/Deficiency Number"])["Observation/Deficiency Text"].nunique().eq(1).mean()
out.append(f"[NOTE] 16 duplicate raw rows: share of duplicate keys with identical text = {same_txt:.2f}"); print(out[-1])
print(f"raw 483 rows {len(o)}; without FEI {o.FEI.isna().sum()}; "
      f"duplicate (FEI,date,obs#) {o.duplicated(['FEI','date','Observation/Deficiency Number']).sum()}; "
      f"blank text {o['Observation/Deficiency Text'].isna().sum()}")
s00 = pd.read_csv(TA / "step00_redica_483_observations.csv", parse_dates=["insp_date"])
o2 = o.dropna(subset=["FEI", "Observation/Deficiency Text"]).drop_duplicates(["FEI", "date", "Observation/Deficiency Number"])
say("observations (raw, 483 only, FEI+text, dedup)", len(o2), 1067)
say("inspections", o2.groupby(["FEI", "date"]).ngroups, 246)
say("facilities", o2.FEI.nunique(), 98)
say("date range", f"{o2.date.min().date()}..{o2.date.max().date()}", "2018-01-16..2026-04-21")
k_raw = set(zip(o2.FEI.astype("int64"), o2.date, o2["Observation/Deficiency Number"].astype(int)))
k00 = set(zip(s00.fei.astype("int64"), s00.insp_date, s00.obs_num.astype(int)))
say("step00 keys == raw keys", k_raw == k00, True, f"(raw-only {len(k_raw-k00)}, step00-only {len(k00-k_raw)})")

# ── 2. DQA grades from the red-flag events file ─────────────────────────
ev = pd.read_excel(RED / "Valisure14_Sites_Red_Flag_Events.xlsx")
ev["val"] = ev["Risk Event Attribute Value"].astype(str)
ev["grade"] = ev["val"].str.extract(r'"(NAI|VAI|OAI): Drug Quality Assurance"')[0]
ev = ev.dropna(subset=["grade"]).merge(site[["Site Redica Id", "FEI"]], on="Site Redica Id")
ev["edate"] = pd.to_datetime(ev["Event Date"]).dt.normalize()
insp = o2.groupby(["FEI", "date"]).size().rename("n").reset_index()


def grade_at(tol):
    m = insp.merge(ev[["FEI", "edate", "grade"]], on="FEI", how="left")
    m = m[(m.edate - m.date).abs() <= pd.Timedelta(days=tol)]
    g = m.groupby(["FEI", "date"]).grade.agg(lambda s: s.iloc[0] if s.nunique() == 1 else "CONFLICT")
    return insp.set_index(["FEI", "date"]).join(g).grade


g0 = grade_at(0)
s00i = pd.read_csv(TA / "step00_redica_inspections.csv", parse_dates=["insp_date"])
kept = s00i[s00i.keep == True]
say("kept drug-quality inspections (step00 keep)", len(kept), 213)
gk = g0.reindex(list(zip(kept.fei.astype("int64"), kept.insp_date)))
say("kept with exact-date DQA grade", int(gk.notna().sum()), 160)
say("grade split NAI/VAI/OAI", "/".join(str((gk == x).sum()) for x in ["NAI", "VAI", "OAI"]), "11/125/24")
same = (gk.fillna("none").values == kept.dqa_grade.fillna("none").astype(str).replace("nan", "none").values).mean()
say("our grade == step00 dqa_grade", f"{same:.3f}", "1.000")
for tol in (7, 30):
    gt = grade_at(tol).reindex(list(zip(kept.fei.astype("int64"), kept.insp_date)))
    print(f"    tolerance ±{tol}d: graded {gt.notna().sum()} (exact {gk.notna().sum()}), "
          f"newly graded {(gt.notna() & gk.isna()).sum()}, conflicts {(gt == 'CONFLICT').sum()}")

# ── 3. Extraction file integrity ────────────────────────────────────────
s01 = pd.read_csv(TA / "step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2.csv", parse_dates=["insp_date"])
k01 = set(zip(s01.fei.astype("int64"), s01.insp_date, s01.obs_num.astype(int)))
say("step01 rows / unique keys", f"{len(s01)}/{len(k01)}", "1067/1067")
say("step01 keys == step00 keys", k01 == k00, True)
say("step01 all scored, one model", f"{s01.extraction_status.unique().tolist()} {s01.model_name.unique().tolist()}", "['ok'] ['claude-sonnet-5']", "(check names by eye)")
both = (s01.contamination_flag_llm.astype(str) == "True") & (s01.contamination_risk_flag_llm.astype(str) == "True")
say("contamination confirmed & risk both true", int(both.sum()), 0)
m = s01.merge(s00, on=["fei", "insp_date", "obs_num"])
norm = lambda s: s.astype(str).str.replace(r"\s+", " ", regex=True).str.strip().str.lower()
say("step01 text == step00 text (whitespace-normalised)", f"{(norm(m.obs_text_clean) == norm(m.obs_text)).mean():.3f}", "1.000")
say("data-integrity positives", int((s01.data_integrity_flag_llm.astype(str) == "True").sum()), 208)
say("DI in lab controls", int(((s01.data_integrity_flag_llm.astype(str) == "True") & (s01.violation_category == "LaboratoryControlsSystem")).sum()), 109)

# ── 4. Aggregation to inspection level ──────────────────────────────────
s02 = pd.read_csv(TA / "step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2.csv", parse_dates=["snapshot_date"])
PROD = {"ProductionSystem", "LaboratoryControlsSystem", "MaterialsSystem", "PackagingLabelingSystem"}


def agg(d):
    t = lambda c: (d[c].astype(str) == "True")
    return pd.DataFrame({
        "n_obs_total": d.groupby(["fei", "insp_date"]).size(),
        "severity_critmajor_share": d.assign(x=d.severity_tier.isin(["Critical", "Major"])).groupby(["fei", "insp_date"]).x.mean(),
        "data_integrity_llm_share": d.assign(x=t("data_integrity_flag_llm")).groupby(["fei", "insp_date"]).x.mean(),
        "repeat_llm_share": d.assign(x=t("repeat_flag_llm")).groupby(["fei", "insp_date"]).x.mean(),
        "vc_laboratorycontrolssystem_share": d.assign(x=d.violation_category == "LaboratoryControlsSystem").groupby(["fei", "insp_date"]).x.mean(),
    })


for name, f, sub in [("all-system", s02, s01),
                     ("product-system", pd.read_csv(TA / "step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2_prodsys.csv", parse_dates=["snapshot_date"]),
                      s01[s01.violation_category.isin(PROD)])]:
    a = agg(sub)
    a.index.names = ["fei", "snapshot_date"]
    j = f.set_index(["fei", "snapshot_date"])[a.columns].join(a, rsuffix="_ours", how="left")
    say(f"{name} step02 rows", len(f), 213 if name == "all-system" else 180)
    worst = max((j[c] - j[c + "_ours"]).abs().max() for c in a.columns)
    say(f"{name} max |step02 - ours| over 5 features", f"{worst:.2e}" if worst > 1e-4 else "0", "0")

# ── 5. Within-grade facts ───────────────────────────────────────────────
gmap = g0.rename("g").reset_index().rename(columns={"FEI": "fei", "date": "snapshot_date"})
w = s02.merge(gmap, on=["fei", "snapshot_date"], how="left")
oai_med = w.loc[w.g == "OAI", "severity_critmajor_share"].median()
v = w[w.g == "VAI"]
say("VAI >= OAI median Critical/Major share", f"{(v.severity_critmajor_share >= oai_med).sum()}/{len(v)}", "49/125")
say("VAI with any DI finding", int((v.data_integrity_llm_share > 0).sum()), 61)
say("graded facilities", w.dropna(subset=["g"]).fei.nunique(), 87)

# ── 6. Human agreement (round 2) ────────────────────────────────────────
FIELDS = {"violation_category": "human_violation_category", "severity_tier": "human_severity_tier",
          "scope": "human_scope", "root_cause_type": "human_root_cause_type",
          "remediation_signal": "human_remediation_signal", "repeat_flag_llm": "human_repeat_flag",
          "patient_risk_flag_llm": "human_patient_risk_flag", "contamination_flag_llm": "human_contamination_flag",
          "contamination_risk_flag_llm": "human_contamination_risk_flag",
          "investigation_flag_llm": "human_investigation_flag", "data_integrity_flag_llm": "human_data_integrity_flag"}


def n_(x):
    s = "" if pd.isna(x) else str(x).strip()
    return "none" if s.lower() in ("", "nan", "none") else s.lower()


h2 = pd.read_excel(LAB / "20261014_round2_labels_abdel.xlsx", sheet_name="Labeling")
key = pd.read_csv(TA / "eval" / "validation_data" / "DO_NOT_SHARE_round2_key.csv")
h2 = h2.merge(key[["row_id", "source", "round1_row_id"]], on="row_id")
h2["insp_date"] = pd.to_datetime(h2.insp_date)
hm = h2.merge(s01, on=["fei", "insp_date", "obs_num"], how="left")
say("round-2 rows matched to step01", f"{hm.violation_category.notna().sum()}/70", "70/70")
new = hm[hm.source == "new"]
rows = []
for mc, hc in FIELDS.items():
    a = new[mc].map(n_) == new[hc].map(n_)
    rows.append((mc, a.sum(), len(a), (new[hc].map(n_) != "none").sum() if "remed" in mc else
                 (new[hc].map(n_) == "true").sum()))
agree = sum(r[1] for r in rows); tot = sum(r[2] for r in rows)
say("held-out pooled agreement (50 new x 11)", f"{agree}/{tot} = {agree/tot:.3f}", "437/550 = 0.795")
cm = new.severity_tier.isin(["Critical", "Major"]) == new.human_severity_tier.isin(["Critical", "Major"])
say("severity Critical/Major vs rest", f"{cm.mean():.3f}", "0.820")
for r in rows:
    print(f"    {r[0]:30s} {r[1]}/{r[2]}  human positives/non-blank={r[3]}")
drop = {"remediation_signal", "repeat_flag_llm"}
a2 = sum(r[1] for r in rows if r[0] not in drop); t2 = sum(r[2] for r in rows if r[0] not in drop)
out.append(f"[NOTE] pooled without near-constant fields (remediation, repeat): {a2}/{t2} = {a2/t2:.3f}")
print(out[-1])

h1 = pd.read_excel(LAB / "20260902_round1_labels_abdel.xlsx", sheet_name="Labeling")
rep = hm[hm.source == "repeat"].merge(h1, left_on="round1_row_id", right_on="row_id", suffixes=("", "_r1"))
ra = sum((rep[hc].map(n_) == rep[hc + "_r1"].map(n_)).sum() for hc in FIELDS.values())
say("test-retest (20 repeats x 11)", f"{ra}/{len(rep)*11} = {ra/(len(rep)*11):.3f}", "190/220 = 0.864")

(Path(__file__).parent / "a_measurement_checks.txt").write_text("\n".join(out) + "\n")
