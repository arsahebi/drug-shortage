"""
04_build_findings_profile.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PURPOSE
  Builds facility_findings_profile.html, a facility view that adds what the
  FDA classification leaves out, in the three layers discussed with John
  Gray (meeting 2026-12-10) for a possible ProPublica Rx Inspector add-on:

  Layer 1  What inspectors found. Per inspection, the LLM-coded 483 fields
           in plain language, with each count traceable to the observations.
           Only fields that held up in held-out human agreement (>= 78%,
           round 2) are shown: manufacturing system, Critical/Major split,
           data integrity, confirmed contamination, contamination-control
           risk, investigation failure, patient risk. Four-tier severity,
           scope and root cause (52-68%) and the near-constant remediation
           and LLM repeat flags are NOT shown. Repeats use the rule-based
           cross-inspection citation match instead.
           Each inspection's Critical/Major share is placed within its FDA
           class: "higher than X% of VAI inspections in this corpus".
  Layer 2  Not built. A facility index needs validation first (see
           Analysis/Text Analysis/facility_index/ for the escalation test).
  Layer 3  Products. Generic products linked to the facility by ProPublica's
           ndc_fei.csv, named from the FDA NDC directory. Where available, the
           switch-design prototype: ER visits after patients switch to the
           maker's product, relative to other makers of the same product
           (our rebuild; Nima's score is meant to replace it).

  Not a quality score. No number here ranks facilities overall.

INPUTS
  Analysis/Text Analysis/step01_..._claudesonnet5_v2.csv   observations
  Analysis/Text Analysis/step02_..._claudesonnet5_v2.csv   cross-inspection repeats
  Analysis/Text Analysis/step00_redica_inspections.csv     exact-date DQA class
  fei_node_summary.csv, fei_events_timeline.csv             (from 01)
  Data/19 - ProPublica/raw/ndc_fei.csv                      ProPublica mapping (CC BY-NC 4.0)
  Data/03 - FDA - NDC/product.csv                           product names
  Analysis/Text Analysis/vai_signal_validation/outputs/20261209_switch_event_score/labeler_product_scores.csv

OUTPUT
  facility_findings_profile.html  (self-contained, no server, no external libraries)

LICENSING NOTE
  The page embeds short Redica-derived evidence quotes. Keep it internal;
  a public version needs FDA-released 483 text instead.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).parents[3]
OUT = Path(__file__).parent
TA = BASE / "Analysis" / "Text Analysis"
S01 = TA / "step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2.csv"
S02 = TA / "step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2.csv"
S00 = TA / "step00_redica_inspections.csv"
PP = BASE / "Data" / "19 - ProPublica" / "raw" / "ndc_fei.csv"
NDC = BASE / "Data" / "03 - FDA - NDC" / "product.csv"
SW = TA / "vai_signal_validation" / "outputs" / "20261209_switch_event_score" / "labeler_product_scores.csv"
HTML_OUT = OUT / "facility_findings_profile.html"
MIN_SW = 300

SYSTEM_LABEL = {
    "FacilitiesEquipmentSystem": "Facilities & equipment",
    "LaboratoryControlsSystem": "Laboratory controls",
    "QualitySystem": "Quality system",
    "ProductionSystem": "Production",
    "MaterialsSystem": "Materials",
    "PackagingLabelingSystem": "Packaging & labeling",
    "Other": "Other",
}


def flag(s):
    return s.astype(str).str.lower() == "true"


# ── Observations ─────────────────────────────────────────────────────────
print("Loading observations...")
o = pd.read_csv(S01, parse_dates=["insp_date"])
o = o[o.extraction_status.fillna("ok").astype(str).str.lower().isin(["ok", "success", "scored", "nan"])
      | o.severity_tier.notna()].copy()
o["fei"] = o.fei.astype(int)
o["cm"] = o.severity_tier.isin(["Critical", "Major"])
for c in ["data_integrity_flag_llm", "contamination_flag_llm", "contamination_risk_flag_llm",
          "investigation_flag_llm", "patient_risk_flag_llm"]:
    o[c] = flag(o[c])

insp = (o.groupby(["fei", "insp_date"])
          .agg(n_obs=("obs_num", "size"), n_cm=("cm", "sum"),
               n_di=("data_integrity_flag_llm", "sum"), n_contam=("contamination_flag_llm", "sum"),
               n_contam_risk=("contamination_risk_flag_llm", "sum"),
               n_invest=("investigation_flag_llm", "sum"), n_patient=("patient_risk_flag_llm", "sum"))
          .reset_index())
insp["cm_share"] = insp.n_cm / insp.n_obs

s02 = pd.read_csv(S02, parse_dates=["snapshot_date"]).rename(columns={"snapshot_date": "insp_date"})
insp = insp.merge(s02[["fei", "insp_date", "n_repeat_cross_insp"]], on=["fei", "insp_date"], how="left")

g = pd.read_csv(S00, parse_dates=["insp_date"])
g = g[g.keep == True][["fei", "insp_date", "dqa_grade"]]
insp = insp.merge(g, on=["fei", "insp_date"], how="left")
insp["dqa_grade"] = insp.dqa_grade.where(insp.dqa_grade.isin(["NAI", "VAI", "OAI"]))

# Percentile of Critical/Major share within the same FDA class (mid-rank, so
# ties count half). Reference set: kept inspections with a known class.
ref = insp.dropna(subset=["dqa_grade"])
dist = {k: sorted(v.cm_share.tolist()) for k, v in ref.groupby("dqa_grade")}


def pct_within(x, cls):
    v = np.array(dist.get(cls, []))
    if len(v) == 0:
        return None
    return round(100 * ((v < x).sum() + 0.5 * (v == x).sum()) / len(v))


insp["pct_in_class"] = [pct_within(x, c) if isinstance(c, str) else None
                        for x, c in zip(insp.cm_share, insp.dqa_grade)]
oai_median = float(np.median(dist["OAI"])) if "OAI" in dist else None

# ── Facility metadata and regulatory events ─────────────────────────────
nodes = pd.read_csv(OUT / "fei_node_summary.csv")
nodes["fei"] = nodes.fei.astype(int)
ev = pd.read_csv(OUT / "fei_events_timeline.csv", parse_dates=["event_date"])
ev["fei"] = ev.fei.astype(int)

# ── Products: ProPublica mapping + FDA NDC names ─────────────────────────
pp = pd.read_csv(PP, dtype=str)
pp["fei"] = pd.to_numeric(pp.fei, errors="coerce")
pp = pp.dropna(subset=["fei"])
pp["fei"] = pp.fei.astype(int)
ndc = pd.read_csv(NDC, dtype=str, usecols=["PRODUCTNDC", "NONPROPRIETARYNAME", "DOSAGEFORMNAME", "LABELERNAME"],
                  encoding="latin-1")
pp = pp.merge(ndc.rename(columns={"PRODUCTNDC": "ndc"}), on="ndc", how="left")
pp["ingredient"] = pp.NONPROPRIETARYNAME.fillna("(not in current NDC directory)").str.strip().str.title()

sw = pd.read_csv(SW)
sw = sw[sw.fei.notna() & (sw.n_switches >= MIN_SW) & sw.pctmore_er_L3q.notna()].copy()
sw["fei"] = sw.fei.astype(int)

# ── Assemble per-facility JSON ───────────────────────────────────────────
text_feis = sorted(insp.fei.unique())
facilities = []
for fei in text_feis:
    nd = nodes[nodes.fei == fei]
    name = nd.firm_name.iloc[0] if len(nd) else (pp[pp.fei == fei].registrant.iloc[0] if (pp.fei == fei).any() else "Unknown")
    country = nd.country.iloc[0] if len(nd) else ""
    e = ev[ev.fei == fei]
    counts = {
        "inspections": int((e.event_type == "Inspection").sum()),
        "oai": int(((e.event_type == "Inspection") & (e.event_subtype == "OAI")).sum()),
        "warning_letters": int((e.event_type == "Warning Letter").sum()),
        "recalls": int((e.event_type == "Recall").sum()),
        "import_refusals": int((e.event_type == "Import Refusal").sum()),
    }
    last = e[e.event_type == "Inspection"].sort_values("event_date").tail(1)
    latest_class = f"{last.event_subtype.iloc[0]} ({last.event_date.dt.date.iloc[0]})" if len(last) else "none on file"

    ins_rows = []
    for _, r in insp[insp.fei == fei].sort_values("insp_date", ascending=False).iterrows():
        obs = o[(o.fei == fei) & (o.insp_date == r.insp_date)].sort_values("obs_num")
        systems = obs.violation_category.map(SYSTEM_LABEL).fillna("Other").value_counts()
        ins_rows.append({
            "date": str(r.insp_date.date()),
            "cls": r.dqa_grade if isinstance(r.dqa_grade, str) else None,
            "n_obs": int(r.n_obs), "n_cm": int(r.n_cm), "cm_share": round(float(r.cm_share), 3),
            "n_di": int(r.n_di), "n_contam": int(r.n_contam), "n_contam_risk": int(r.n_contam_risk),
            "n_invest": int(r.n_invest), "n_patient": int(r.n_patient),
            "n_repeat": None if pd.isna(r.n_repeat_cross_insp) else int(r.n_repeat_cross_insp),
            "pct": None if r.pct_in_class is None or pd.isna(r.pct_in_class) else int(r.pct_in_class),
            "systems": [[k, int(v)] for k, v in systems.items()],
            "obs": [{
                "n": int(x.obs_num), "sys": SYSTEM_LABEL.get(x.violation_category, "Other"),
                "cm": bool(x.cm), "di": bool(x.data_integrity_flag_llm), "contam": bool(x.contamination_flag_llm),
                "crisk": bool(x.contamination_risk_flag_llm), "inv": bool(x.investigation_flag_llm),
                "pat": bool(x.patient_risk_flag_llm),
                "quote": "" if pd.isna(x.evidence_quote) else str(x.evidence_quote)[:300],
            } for x in obs.itertuples()],
        })

    p = pp[pp.fei == fei]
    prods = (p.groupby("ingredient")
               .agg(n_ndc=("ndc", "nunique"), labelers=("LABELERNAME", lambda s: sorted(set(s.dropna()))[:3]),
                    method=("linkage_method", lambda s: "/".join(sorted(set(s.dropna())))),
                    api_only=("api_mfr", lambda s: bool((s.astype(str).str.upper() == "TRUE").any())))
               .reset_index().sort_values("n_ndc", ascending=False))
    swf = sw[sw.fei == fei].sort_values("n_switches", ascending=False)
    facilities.append({
        "fei": int(fei), "name": str(name), "country": str(country), "counts": counts,
        "latest_class": latest_class, "inspections": ins_rows,
        "products": [{"ing": r.ingredient, "n_ndc": int(r.n_ndc), "labelers": r.labelers,
                      "method": r.method, "api_only": bool(r.api_only)} for r in prods.itertuples()],
        "n_ndc": int(p.ndc.nunique()),
        "switch": [{"product": f"{r.ingredient.title()} {r.strength} {r.form}", "labeler": str(r.manufacturer_labeler_code),
                    "n_sw": int(r.n_switches), "excess": round(float(r.pctmore_er_L3q), 1)} for r in swf.itertuples()],
    })

meta = {
    "n_fac": len(facilities), "n_insp": int(len(insp)), "n_obs": int(len(o)),
    "n_ref": {k: len(v) for k, v in dist.items()},
    "dist": {k: [round(x, 3) for x in v] for k, v in dist.items()},
    "oai_median": oai_median,
    "n_pp": int(sum(1 for f in facilities if f["n_ndc"])),
    "n_sw": int(sum(1 for f in facilities if f["switch"])),
    "min_sw": MIN_SW,
}
print(f"  {meta['n_fac']} facilities, {meta['n_insp']} inspections, {meta['n_obs']} observations; "
      f"ProPublica products for {meta['n_pp']}, switch results for {meta['n_sw']}")

TEMPLATE = (OUT / "findings_profile_template.html").read_text()
html = TEMPLATE.replace("/*__DATA__*/", "const FAC = " + json.dumps(facilities, separators=(",", ":"))
                        + ";\nconst META = " + json.dumps(meta, separators=(",", ":")) + ";")
HTML_OUT.write_text(html)
print(f"Wrote {HTML_OUT.name} ({HTML_OUT.stat().st_size / 1e6:.1f} MB)")
