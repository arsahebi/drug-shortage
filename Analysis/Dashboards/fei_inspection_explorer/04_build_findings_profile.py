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

  Context (added 2026-12-10, after the first review):
    - Full FDA inspection history from the dashboard export, all program
      areas, with posted CFR citations. Most inspections have no 483 text in
      our corpus; they are shown anyway.
    - Drug recalls where the facility is the recalling firm (all products,
      not only the 14 study APIs), from the FDA recall export.
    - A per-facility timeline, and per inspection "what happened next".
    - A corpus view: do VAI inspections with OAI-level findings show more
      bad outcomes later (OAI, warning letter, recall) than other VAIs?
      Descriptive only; the paper is frozen and does not use this.

  Not a quality score. No number here ranks facilities overall.

INPUTS
  Analysis/Text Analysis/step01_..._claudesonnet5_v2.csv   observations
  Analysis/Text Analysis/step02_..._claudesonnet5_v2.csv   cross-inspection repeats
  Analysis/Text Analysis/step00_redica_inspections.csv     exact-date DQA class
  fei_node_summary.csv, fei_events_timeline.csv             (from 01)
  Data/19 - ProPublica/raw/ndc_fei.csv                      ProPublica mapping (CC BY-NC 4.0)
  Data/03 - FDA - NDC/product.csv                           product names
  Analysis/Text Analysis/vai_signal_validation/outputs/20261209_switch_event_score/labeler_product_scores.csv
  Data/14 - FDA - Inspection/raw/Inspections Details.xlsx            full inspection history
  Data/14 - FDA - Inspection/raw/Inspections Citations Details.xlsx  posted CFR citations
  Data/22 - FDA - Recall/raw/Recall Data.xlsx                         drug recalls (recalling-firm FEI)

OUTPUT
  facility_findings_profile.html  (self-contained, no server, no external libraries)
  vai_followup_outcomes.csv       one row per graded text inspection with its follow-up outcomes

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
INSP_RAW = BASE / "Data" / "14 - FDA - Inspection" / "raw" / "Inspections Details.xlsx"
CIT_RAW = BASE / "Data" / "14 - FDA - Inspection" / "raw" / "Inspections Citations Details.xlsx"
REC_RAW = BASE / "Data" / "22 - FDA - Recall" / "raw" / "Recall Data.xlsx"
HTML_OUT = OUT / "facility_findings_profile.html"
FOLLOW_OUT = OUT / "vai_followup_outcomes.csv"
MIN_SW = 300
WINDOWS = (24, 36)        # months of follow-up for "what happened next"
MATCH_DAYS = 14           # 483 date vs FDA inspection end date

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

# ── Full FDA inspection history, citations, recalls ──────────────────────
text_feis = sorted(insp.fei.unique())
print("Loading FDA inspection, citation and recall exports (slow)...")
I = pd.read_excel(INSP_RAW)
INSP_END = pd.to_datetime(I["Inspection End Date"]).max()
I["fei"] = pd.to_numeric(I["FEI Number"], errors="coerce")
I = I[I.fei.isin(text_feis)].copy()
I["fei"] = I.fei.astype(int)
I["date"] = pd.to_datetime(I["Inspection End Date"])
I["cls"] = I.Classification.str.extract(r"\((NAI|VAI|OAI)\)", expand=False)
I["dqa"] = I["Project Area"].eq("Drug Quality Assurance")
I = I.rename(columns={"Inspection ID": "iid", "Project Area": "area", "Product Type": "ptype"})

C = pd.read_excel(CIT_RAW)
C["fei"] = pd.to_numeric(C["FEI Number"], errors="coerce")
C = C[C.fei.isin(text_feis)]
cites = C.groupby("Inspection ID").apply(
    lambda x: [[str(a), str(b)] for a, b in zip(x["Act/CFR Number"], x["Short Description"])]).to_dict()

R = pd.read_excel(REC_RAW)
REC_END = pd.to_datetime(R["Center Classification Date"]).max()
R["fei"] = pd.to_numeric(R["FEI Number"], errors="coerce")
R = R[R.fei.isin(text_feis) & R["Product Type"].eq("Drugs")].copy()
R["fei"] = R.fei.astype(int)
R["date"] = pd.to_datetime(R["Center Classification Date"])
REC = (R.groupby(["fei", "Event ID"])
         .agg(date=("date", "min"), cl=("Event Classification", "first"), status=("Status", "first"),
              reason=("Reason for Recall", "first"), product=("Product Description", "first"),
              n_prod=("Product ID", "nunique"))
         .reset_index().sort_values("date"))
print(f"  {len(I)} FDA inspections ({I.dqa.sum()} DQA), {len(C)} citations, "
      f"{len(REC)} drug recall events at {REC.fei.nunique()} facilities")

# Link each 483 to its FDA inspection record (nearest end date within MATCH_DAYS)
def match_iid(fei, d):
    x = I[(I.fei == fei)]
    if not len(x):
        return None
    dd = (x.date - d).abs()
    k = dd.idxmin()
    return int(x.loc[k, "iid"]) if dd[k] <= pd.Timedelta(days=MATCH_DAYS) else None


insp["iid"] = [match_iid(f, d) for f, d in zip(insp.fei, insp.insp_date)]
print(f"  483s linked to an FDA inspection record: {insp.iid.notna().sum()} of {len(insp)}")

# What happened next, per 483. Events strictly after the inspection; the
# next inspection must be a DQA inspection at least 30 days later (so the
# same visit's other records do not count). Warning letters come from the
# PDFs collected in Data/21 (2021-2025 only), so that column is incomplete.
WL = ev[ev.event_type == "Warning Letter"][["fei", "event_date"]]
FOLLOW_END = min(INSP_END, REC_END)


def follow(fei, t0, m):
    t1 = t0 + pd.DateOffset(months=m)
    nx = I[(I.fei == fei) & I.dqa & (I.date > t0 + pd.Timedelta(days=30))].sort_values("date")
    win = nx[nx.date <= t1]
    rec = REC[(REC.fei == fei) & (REC.date > t0) & (REC.date <= t1)]
    return dict(
        complete=bool(t1 <= FOLLOW_END),
        next_date=None if not len(nx) else str(nx.date.iloc[0].date()),
        next_cls=None if not len(nx) or pd.isna(nx.cls.iloc[0]) else nx.cls.iloc[0],
        reinsp=bool(len(win)),
        oai=bool((win.cls == "OAI").any()),
        wl=bool(((WL.fei == fei) & (WL.event_date > t0) & (WL.event_date <= t1)).any()),
        rec=int(len(rec)), rec12=int(rec.cl.isin(["Class I", "Class II"]).sum()),
        rec_before=int(((REC.fei == fei) & (REC.date <= t0) & (REC.date > t0 - pd.DateOffset(months=m))).sum()))


rows = []
for r in insp.itertuples():
    for m in WINDOWS:
        f = follow(r.fei, r.insp_date, m)
        rows.append(dict(fei=r.fei, insp_date=r.insp_date.date(), dqa_grade=r.dqa_grade, cm_share=r.cm_share,
                         window=m, **f))
FU = pd.DataFrame(rows)
FU["group"] = np.where(FU.dqa_grade == "VAI",
                       np.where(FU.cm_share >= oai_median, "VAI, OAI-level findings", "VAI, other"),
                       FU.dqa_grade.fillna("Class not matched"))
FU["escalation"] = FU.oai | FU.wl
FU.to_csv(FOLLOW_OUT, index=False)

summary = []
for m in WINDOWS:
    x = FU[(FU.window == m) & FU.complete & FU.dqa_grade.notna()]
    for gname in ["NAI", "VAI, other", "VAI, OAI-level findings", "OAI"]:
        y = x[x.group == gname]
        summary.append(dict(window=m, group=gname, n=int(len(y)), fac=int(y.fei.nunique()),
                            next=int(y.reinsp.sum()), oai=int(y.oai.sum()), wl=int(y.wl.sum()),
                            esc=int(y.escalation.sum()), rec=int((y.rec > 0).sum()), rec12=int((y.rec12 > 0).sum()),
                            rec_after_and_before=int(((y.rec > 0) & (y.rec_before > 0)).sum())))
SUMMARY = pd.DataFrame(summary)
print(SUMMARY.to_string(index=False))

# ── Assemble per-facility JSON ───────────────────────────────────────────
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
            "iid": None if pd.isna(r.iid) else int(r.iid),
            "next": {str(m): {k: v for k, v in follow(fei, r.insp_date, m).items()} for m in WINDOWS},
            "obs": [{
                "n": int(x.obs_num), "sys": SYSTEM_LABEL.get(x.violation_category, "Other"),
                "cm": bool(x.cm), "di": bool(x.data_integrity_flag_llm), "contam": bool(x.contamination_flag_llm),
                "crisk": bool(x.contamination_risk_flag_llm), "inv": bool(x.investigation_flag_llm),
                "pat": bool(x.patient_risk_flag_llm),
                "quote": "" if pd.isna(x.evidence_quote) else str(x.evidence_quote)[:300],
            } for x in obs.itertuples()],
        })

    hist = I[I.fei == fei].sort_values("date", ascending=False)
    text_iids = {x["iid"] for x in ins_rows if x["iid"]}
    history = [{"date": str(h.date.date()), "cls": h.cls if isinstance(h.cls, str) else None,
                "area": str(h.area), "dqa": bool(h.dqa), "iid": int(h.iid),
                "text": int(h.iid) in text_iids, "cites": cites.get(h.iid, [])} for h in hist.itertuples()]
    rc = REC[REC.fei == fei].sort_values("date", ascending=False)
    recalls = [{"date": str(x.date.date()), "cl": str(x.cl), "status": str(x.status), "n_prod": int(x.n_prod),
                "reason": str(x.reason)[:220], "product": str(x.product)[:160]} for x in rc.itertuples()]
    wls = sorted(str(d.date()) for d in WL[WL.fei == fei].event_date)
    irs = sorted(str(d.date()) for d in ev[(ev.fei == fei) & (ev.event_type == "Import Refusal")].event_date)
    counts.update(fda_insp=len(history), dqa=int(hist.dqa.sum()), dqa_oai=int((hist.dqa & (hist.cls == "OAI")).sum()),
                  recall_events=len(recalls), recall_c1=int((rc.cl == "Class I").sum()))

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
        "history": history, "recalls": recalls, "wl": wls, "ir": irs,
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
    "windows": list(WINDOWS),
    "summary": SUMMARY.to_dict("records"),
    "insp_end": str(INSP_END.date()), "rec_end": str(REC_END.date()), "follow_end": str(FOLLOW_END.date()),
    "n_fda_insp": int(len(I)), "n_rec": int(len(REC)), "n_rec_fac": int(REC.fei.nunique()),
}
print(f"  {meta['n_fac']} facilities, {meta['n_insp']} inspections, {meta['n_obs']} observations; "
      f"ProPublica products for {meta['n_pp']}, switch results for {meta['n_sw']}")

TEMPLATE = (OUT / "findings_profile_template.html").read_text()
html = TEMPLATE.replace("/*__DATA__*/", "const FAC = " + json.dumps(facilities, separators=(",", ":"))
                        + ";\nconst META = " + json.dumps(meta, separators=(",", ":")) + ";")
HTML_OUT.write_text(html)
print(f"Wrote {HTML_OUT.name} ({HTML_OUT.stat().st_size / 1e6:.1f} MB)")
