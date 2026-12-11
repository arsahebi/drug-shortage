"""
02_aggregate_fei_features.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PURPOSE
  Aggregates observation-level signals from Step 1 into time-stamped FEI-level
  snapshots suitable for shortage prediction.

  Each output row is a feature profile of one facility (FEI) for a specific
  483 inspection date.  Features are computed from all observations within
  that single inspection only (non-cumulative).  Temporal aggregation
  (rolling windows, lag features, decay weighting) is left to the model.

PIPELINE POSITION (Redica/Anthropic — primary modeling path)
  Step 0  (00_load_redica_obs.py)
      Reads : Data/07 - Redica/Raw/...
      Writes: step00_redica_483_observations.csv

  Step 1  (01_extract_observation_signals.py --source redica --provider anthropic)
      Reads : step00_redica_483_observations.csv
      Writes: step01_redica_483_obs_llm_signals_anthropic.csv
              one row per observation; LLM semantic fields

  Step 2  (this script --source redica)
      Reads : step01_redica_483_obs_llm_signals_anthropic.csv
      Writes: step02_483_fei_text_features_timeseries_redica.csv
              one row per (fei, snapshot_date)

OUTPUT SCHEMA
  fei             : facility establishment identifier
  snapshot_date   : 483 inspection date of the event that updated this snapshot
  year_month      : YYYY-MM (for joining against monthly shortage panels)
  n_obs_*         : cumulative observation counts up to snapshot_date
  *_regex_share   : cumulative regex flag rates (all rows, regardless of LLM)
  severity_*      : cumulative LLM 4-tier severity distribution (Critical/Major/
                    Moderate/Minor; scored rows only)
  scope_*         : cumulative LLM scope distribution (SingleBatch/
                    MultipleProducts/FacilityWide/Unclear)
  *_root_cause_*  : cumulative root cause distribution
  remediation_*   : cumulative remediation signal distribution
  *_llm_share     : cumulative LLM binary flag rates (scored rows only)
  *_llm_only_share: share of obs where LLM flagged but regex did not (semantic lift)
  repeat_cross_insp_* : repeat detection ACROSS inspections of the same FEI:
                    the standardized citation sentence (text before
                    "Specifically,") matches an earlier inspection's observation
                    (template token overlap >= 0.80). Complements
                    repeat_flag_llm, which only sees one observation at a time

NOTE ON COMPOSITE INDICES
  TRI/SCRI/IRWI/QCI are removed.  Raw feature shares are passed directly to
  the model, which avoids manual weighting and lets the model learn weights
  from data.

OUTPUTS
  483_fei_text_features_timeseries.csv  (primary, time-aware)
    One row per (FEI, snapshot_date).  Cumulative features up to that date.
    Use for shortage prediction: join on fei and take the most recent snapshot
    before each prediction month.

  483_fei_context_features.csv  (static, legacy)
    One row per FEI.  All observations pooled, no time dimension.
    Kept for MQRI pipeline and any analysis that does not require time-awareness.
    Do NOT use for shortage prediction -- it leaks future observations.

DENOMINATOR RULES
  Regex shares     : all cumulative rows
  LLM shares       : scored (ok/partial) cumulative rows only
  Agreement/lift   : scored rows only (both regex and LLM present)
  Failed rows      : excluded from LLM features; never become false/zero labels

PROMPT VERSIONS (--prompt-version {v1,v2})
  v1 (default, unchanged): reads step01_*_llm_signals_anthropic.csv, writes
  step02_483_fei_text_features_timeseries_{redica,fdapdf}.csv — same
  filenames as always.
  v2 (expert-review revision, see 01_extract_observation_signals.py):
  reads step01_*_llm_signals_anthropic_v2.csv, writes
  step02_483_fei_text_features_timeseries_{redica,fdapdf}_v2.csv — a
  SEPARATE file. violation_category uses the FDA six-system (QSIT)
  framework (7 categories instead of 8) and an extra contamination_risk_
  flag_llm share is added. v1 output is never touched by a v2 run.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

# ── Paths ──────────────────────────────────────────────────────────────────
HERE        = Path(__file__).parent

# PDF pipeline (--source pdf)
SIGNALS_CSV = HERE / "step01_fdapdf_483_obs_llm_signals_anthropic.csv"
OUT_CSV     = HERE / "step02_483_fei_text_features_timeseries_fdapdf.csv"

# Redica pipeline (--source redica) — reads directly from step 01 output, no step 04 needed
REDICA_SIGNALS_CSV_ANTHROPIC = HERE / "step01_redica_483_obs_llm_signals_anthropic.csv"
REDICA_SIGNALS_CSV_OPENAI    = HERE / "step01_redica_483_obs_llm_signals_openai.csv"
# Inspection keep flag from 00_load_redica_obs.py (2026-10-19): drops inspections
# graded only under another FDA program or not tagged Human Drugs.
REDICA_INSPECTIONS_CSV = HERE / "step00_redica_inspections.csv"
OUT_REDICA_CSV      = HERE / "step02_483_fei_text_features_timeseries_redica.csv"


def _model_slug(model_id: str) -> str:
    """Short filesystem-safe tag for a model ID, matching
    01_extract_observation_signals.py's _model_slug (e.g. 'claude-sonnet-5' ->
    'claudesonnet5'), so this script can find that script's tagged output."""
    return re.sub(r"[^a-z0-9]+", "", model_id.lower())


# The model actually validated in human-eval round 1 and used for the v2
# full-scale extraction (see eval/results_and_notes/20260902_human_eval_round1_findings_and_fixes.md).
# v1 output was produced with the anthropic default (claude-haiku) and is untagged.
# Anthropic always runs with an explicit --model override (see
# 01_extract_observation_signals.py), so its v2 output is always tagged.
# OpenAI runs with its own default (gpt-5-mini) and is never tagged.
DEFAULT_V2_MODEL = {"anthropic": "claude-sonnet-5", "openai": None}


def _versioned(path: Path, version: str, model: str | None = None) -> Path:
    """Insert a model tag (e.g. '_claudesonnet5') and a version tag (e.g. '_v2')
    before the extension, in the same order 01_extract_observation_signals.py
    uses, so this script resolves to that script's actual output filename."""
    name = path.stem
    if model:
        name += f"_{_model_slug(model)}"
    if version != "v1":
        name += f"_{version}"
    return path.with_name(name + path.suffix)


LOW_CONFIDENCE_THRESHOLD = 0.70

# ── product-proximate system filter (--systems product) ────────────────────
# Tests a suggestion from Anthony Liu (INFORMS Healthcare 2026): a 483 covers
# staff protocol, site sanitation and management as well as the drug, so
# restricting to the text that is actually about the product may concentrate the
# signal. Implemented AFTER extraction rather than inside the prompt, using the
# FDA six-system category we already assign, so nothing has to be re-run and the
# dropped share stays measurable.
#   kept:    ProductionSystem (making it), LaboratoryControlsSystem (testing it),
#            MaterialsSystem (components, containers, closures),
#            PackagingLabelingSystem (the finished product)
#   dropped: QualitySystem (management, training, CAPA governance),
#            FacilitiesEquipmentSystem (building, HVAC, utilities), Other
PRODUCT_SYSTEMS = {
    "ProductionSystem", "LaboratoryControlsSystem",
    "MaterialsSystem", "PackagingLabelingSystem",
}

# ── violation_category sets by prompt version ───────────────────────────────
# v1: original 8-category scheme. v2: FDA six-system (QSIT) framework, see
# 01_extract_observation_signals.py VALID_VIOLATION_CATEGORY_V2.
VC_CATEGORIES_V1 = ["LabControls", "ProductionControls", "BuildingsEquipment",
                     "OrgPersonnel", "PackagingLabeling", "RecordsReports",
                     "QualitySystem", "Other"]
VC_CATEGORIES_V2 = ["QualitySystem", "ProductionSystem", "MaterialsSystem",
                     "FacilitiesEquipmentSystem", "LaboratoryControlsSystem",
                     "PackagingLabelingSystem", "Other"]

# Category-name equivalents used to build the joint co-occurrence flags below
# (same output column names across versions; different underlying category
# per version so v1 and v2 stay comparable at the column-name level).
_JOINT_CAT_EQUIV = {
    "v1": {"lab": "LabControls",  "production": "ProductionControls", "facilities": "BuildingsEquipment"},
    "v2": {"lab": "LaboratoryControlsSystem", "production": "ProductionSystem", "facilities": "FacilitiesEquipmentSystem"},
}


# ── Generic helpers ────────────────────────────────────────────────────────

def _share(series: pd.Series) -> float:
    if len(series) == 0:
        return float("nan")
    return float(series.astype(bool).mean())


def _value_share(series: pd.Series, value) -> float:
    valid = series.dropna()
    if len(valid) == 0:
        return float("nan")
    return float((valid == value).sum()) / len(valid)


def _mode_or_default(series: pd.Series, default: str = "Other") -> str:
    counts = series.dropna().value_counts()
    return str(counts.index[0]) if len(counts) > 0 else default


def _to_bool(series: pd.Series) -> pd.Series:
    return series.astype(str).str.lower().isin(["true", "1"])


def _is_blank(series: pd.Series) -> pd.Series:
    return series.isna() | (series.astype(str).str.strip() == "") | (series.astype(str).str.lower() == "nan")


# ── Cross-inspection repeat detection ──────────────────────────────────────
# An observation is a cross-inspection repeat when its standardized TEMPLATE
# FIRST SENTENCE (the citation language before "Specifically,") matches an
# observation of the SAME FEI at a STRICTLY EARLIER inspection date. The
# template sentence is the CFR-derived citation text, so a match means the
# same deficiency was cited again — the regulatory notion of a repeat finding.
# Full-text similarity does not work here: shared GMP vocabulary and OCR
# header noise give unrelated observations a ~0.45 baseline overlap, while
# true repeats differ in their specific examples.
# Similarity: overlap coefficient |A∩B| / min(|A|,|B|) on template tokens.

CROSS_REPEAT_OVERLAP  = 0.80
MIN_TEMPLATE_TOKENS   = 6


def _template_tokens(text: str) -> frozenset:
    """Tokens of the standardized citation sentence (text before 'Specifically')."""
    t = re.sub(r"^\s*OBSERVATION\s+\d+\s*", "", str(text), flags=re.IGNORECASE)
    head = re.split(r"[Ss]pecifically", t, maxsplit=1)[0]
    return frozenset(re.findall(r"[a-z]{3,}", head.lower()))


def _flag_cross_inspection_repeats(df: pd.DataFrame) -> pd.Series:
    flags = pd.Series(False, index=df.index)
    text_col = "obs_text_clean" if "obs_text_clean" in df.columns else "obs_text" if "obs_text" in df.columns else None
    if text_col is None:
        return flags
    for _, grp in df.groupby("fei"):
        if grp["insp_date"].nunique() < 2:
            continue
        grp = grp.sort_values("insp_date")
        toks = {idx: _template_tokens(t) for idx, t in grp[text_col].items()}
        idxs = list(grp.index)
        for i, idx in enumerate(idxs):
            a = toks[idx]
            if len(a) < MIN_TEMPLATE_TOKENS:
                continue
            cur_date = grp.loc[idx, "insp_date"]
            for jdx in idxs[:i]:
                if grp.loc[jdx, "insp_date"] >= cur_date:
                    continue
                b = toks[jdx]
                if len(b) < MIN_TEMPLATE_TOKENS:
                    continue
                if len(a & b) / min(len(a), len(b)) >= CROSS_REPEAT_OVERLAP:
                    flags.loc[idx] = True
                    break
    return flags


# ── Layer 1: extraction quality ────────────────────────────────────────────

def _layer1_quality(grp: pd.DataFrame, ns: int) -> dict:
    n      = len(grp)
    n_fail = n - ns
    scored = grp[grp["extraction_status"].isin(["ok", "partial"])]

    n_low_conf = int(
        (scored["confidence"] < LOW_CONFIDENCE_THRESHOLD).sum()
    ) if ns > 0 and "confidence" in scored.columns else 0

    n_blank_eq = int(_is_blank(grp["evidence_quote"]).sum()) if "evidence_quote" in grp.columns else 0

    mean_conf = round(float(scored["confidence"].mean()), 4) \
        if ns > 0 and "confidence" in scored.columns else float("nan")

    return {
        "n_obs_total":             n,
        "n_obs_scored":            ns,
        "n_obs_failed":            n_fail,
        "n_obs_low_confidence":    n_low_conf,
        "mean_confidence":         mean_conf,
        "n_blank_evidence_quotes": n_blank_eq,
    }


# ── Layer 2: Regex baseline ────────────────────────────────────────────────

def _layer2_regex(grp: pd.DataFrame) -> dict:
    pairs = [
        ("repeat_regex_share",             "has_repeat_regex"),
        ("systemic_regex_share",           "has_systemic_regex"),
        ("documentation_regex_share",      "has_documentation_regex"),
        ("investigation_regex_share",      "has_investigation_regex"),
        ("contamination_regex_share",      "has_contamination_regex"),
        ("data_integrity_regex_share",     "has_data_integrity_regex"),
        ("patient_risk_regex_share",       "has_patient_risk_regex"),
        ("quality_unit_regex_share",       "has_quality_unit_regex"),
        ("laboratory_regex_share",         "has_laboratory_regex"),
        ("equipment_facility_regex_share", "has_equipment_facility_regex"),
        ("process_control_regex_share",    "has_process_control_regex"),
        ("wl_ref_regex_share",             "has_wl_ref_regex"),
        ("oos_oot_regex_share",            "has_oos_oot_regex"),
    ]
    out = {}
    for feat, col in pairs:
        out[feat] = round(_share(_to_bool(grp[col])), 4) if col in grp.columns else float("nan")
    return out


# ── Layer 3: LLM semantic ──────────────────────────────────────────────────

def _layer3_llm(scored: pd.DataFrame, ns: int, categories: list[str]) -> dict:
    sev = scored["severity_tier"]      if ns > 0 else pd.Series(dtype=str)
    rem = scored["remediation_signal"] if ns > 0 else pd.Series(dtype=str)
    rc  = scored["root_cause_type"]    if ns > 0 else pd.Series(dtype=str)
    vc  = scored["violation_category"] if ns > 0 else pd.Series(dtype=str)
    sc  = scored["scope"] if ns > 0 and "scope" in scored.columns else pd.Series(dtype=str)

    # remediation_none: NaN or literal "None" both mean no remediation mentioned
    rem_none = round(
        float((rem.isna() | (rem.astype(str).str.strip().isin(["None", "nan", ""]))).sum())
        / max(ns, 1), 4
    ) if ns > 0 else float("nan")

    llm_flags = [
        ("repeat_llm_share",         "repeat_flag_llm"),
        ("patient_risk_llm_share",   "patient_risk_flag_llm"),
        ("data_integrity_llm_share", "data_integrity_flag_llm"),
        ("contamination_llm_share",  "contamination_flag_llm"),
        ("investigation_llm_share",  "investigation_flag_llm"),
    ]
    # v2 only: contamination split into confirmed (above) vs. control-risk (below)
    if "contamination_risk_flag_llm" in scored.columns:
        llm_flags.append(("contamination_risk_llm_share", "contamination_risk_flag_llm"))
    flag_shares = {}
    for feat, col in llm_flags:
        flag_shares[feat] = round(_share(_to_bool(scored[col])), 4) \
            if col in scored.columns and ns > 0 else float("nan")

    # Per-category violation share (not just dominant)
    vc_shares = {}
    for cat in categories:
        key = f"vc_{cat.lower()}_share"
        vc_shares[key] = round(_value_share(vc, cat), 4)

    out = {
        "severity_critical_share":     round(_value_share(sev, "Critical"), 4),
        "severity_major_share":        round(_value_share(sev, "Major"),    4),
        "severity_moderate_share":     round(_value_share(sev, "Moderate"), 4),
        "severity_minor_share":        round(_value_share(sev, "Minor"),    4),
        # 4-tier analog of the old severity_high_share; single column for models
        "severity_critmajor_share":    round(_value_share(sev, "Critical")
                                             + _value_share(sev, "Major"),  4),
        # Preferred severity feature (LLM Extraction Validation Report, Section 2):
        # human-eval accuracy is 90-94% for Major+Moderate collapsed vs. 66-68% for
        # the raw 4-tier -- the extraction's real confusion is at the Major/Moderate
        # boundary, not Critical/Major, so critmajor_share still carries that noise.
        "severity_majmod_share":       round(_value_share(sev, "Major")
                                             + _value_share(sev, "Moderate"), 4),
        "scope_singlebatch_share":     round(_value_share(sc, "SingleBatch"),      4),
        "scope_multipleproducts_share": round(_value_share(sc, "MultipleProducts"), 4),
        "scope_facilitywide_share":    round(_value_share(sc, "FacilityWide"),     4),
        "scope_unclear_share":         round(_value_share(sc, "Unclear"),          4),
        "dominant_violation_category": _mode_or_default(vc,  "Other"),
        "dominant_root_cause":         _mode_or_default(rc,  "Unclear"),
        "capital_root_cause_share":    round(_value_share(rc, "Capital"),    4),
        "cultural_root_cause_share":   round(_value_share(rc, "Cultural"),   4),
        "mixed_root_cause_share":      round(_value_share(rc, "Mixed"),      4),
        "unclear_root_cause_share":    round(_value_share(rc, "Unclear"),    4),
        "remediation_strong_share":    round(_value_share(rem, "Strong"),    4),
        "remediation_partial_share":   round(_value_share(rem, "Partial"),   4),
        "remediation_weak_share":      round(_value_share(rem, "Weak"),      4),
        "remediation_none_share":      rem_none,
    }
    out.update(flag_shares)
    out.update(vc_shares)
    return out


# ── Layer 5: Raw counts and joint co-occurrence flags ─────────────────────
# Counts: raw number of observations per category/severity (not shares).
#   Complement the shares — model sees both intensity and proportion.
# Joint flags: binary indicators for co-occurrence of two domains within
#   the same inspection. Key for two-failure-mode hypothesis:
#   governance failures (QualitySystem) vs technical failures (LabControls/DI).

def _layer5_counts_and_joints(scored: pd.DataFrame, ns: int, categories: list[str], version: str) -> dict:
    vc  = scored["violation_category"] if ns > 0 else pd.Series(dtype=str)
    sev = scored["severity_tier"]      if ns > 0 else pd.Series(dtype=str)

    # Raw counts per violation category
    vc_counts = {}
    for cat in categories:
        vc_counts[f"n_{cat.lower()}_obs"] = int((vc == cat).sum()) if ns > 0 else 0

    # Raw counts per severity tier
    sev_counts = {
        "n_critical_obs": int((sev == "Critical").sum()) if ns > 0 else 0,
        "n_major_obs":    int((sev == "Major").sum())    if ns > 0 else 0,
        "n_moderate_obs": int((sev == "Moderate").sum()) if ns > 0 else 0,
        "n_minor_obs":    int((sev == "Minor").sum())    if ns > 0 else 0,
    }

    # Joint co-occurrence flags: True if BOTH categories present in this inspection.
    # Output column names are stable across versions; the underlying category
    # names differ (see _JOINT_CAT_EQUIV) so v1/v2 stay comparable by column.
    def _has(cat):
        return (vc == cat).any() if ns > 0 else False

    equiv = _JOINT_CAT_EQUIV[version]
    joint_flags = {
        # Two-failure-mode pairs (governance vs technical)
        "joint_labcontrols_qualitysystem":   bool(_has(equiv["lab"])        and _has("QualitySystem")),
        "joint_labcontrols_dataintegrity":   bool(_has(equiv["lab"])        and
                                                  (scored["data_integrity_flag_llm"].astype(str).str.lower() == "true").any()
                                                  if ns > 0 and "data_integrity_flag_llm" in scored.columns else False),
        "joint_contamination_labcontrols":   bool(_has(equiv["lab"])        and _has(equiv["facilities"])),
        "joint_qualitysystem_production":    bool(_has("QualitySystem")     and _has(equiv["production"])),
        # Breadth flags: inspection hits 3+ distinct domains
        "multi_domain_insp":                 bool(vc.nunique() >= 3)    if ns > 0 else False,
    }

    out = {}
    out.update(vc_counts)
    out.update(sev_counts)
    out.update(joint_flags)
    return out


# ── Layer 4: Agreement and semantic lift ───────────────────────────────────

def _layer4_agreement(scored: pd.DataFrame, ns: int) -> dict:
    paired = [
        ("repeat",         "has_repeat_regex",        "repeat_flag_llm"),
        ("contamination",  "has_contamination_regex",  "contamination_flag_llm"),
        ("data_integrity", "has_data_integrity_regex", "data_integrity_flag_llm"),
        ("investigation",  "has_investigation_regex",  "investigation_flag_llm"),
        ("patient_risk",   "has_patient_risk_regex",   "patient_risk_flag_llm"),
    ]
    out = {}
    for label, rx_col, lm_col in paired:
        if rx_col in scored.columns and lm_col in scored.columns and ns > 0:
            rx = _to_bool(scored[rx_col])
            lm = _to_bool(scored[lm_col])
            out[f"{label}_regex_llm_agreement"] = round(float((rx == lm).mean()), 4)
            out[f"{label}_llm_only_share"]       = round(float((~rx & lm).mean()),  4)
        else:
            out[f"{label}_regex_llm_agreement"] = float("nan")
            out[f"{label}_llm_only_share"]       = float("nan")
    return out


# ── Snapshot aggregation ───────────────────────────────────────────────────

def _aggregate_snapshot(subset: pd.DataFrame, categories: list[str], version: str) -> dict:
    """Aggregate all observations in subset (cumulative up to snapshot_date)."""
    scored = subset[subset["extraction_status"].isin(["ok", "partial"])]
    ns     = len(scored)

    l1 = _layer1_quality(subset, ns)
    l2 = _layer2_regex(subset)
    l3 = _layer3_llm(scored, ns, categories)
    l4 = _layer4_agreement(scored, ns)
    l5 = _layer5_counts_and_joints(scored, ns, categories, version)

    flat = {}
    for layer in (l1, l2, l3, l4, l5):
        flat.update(layer)

    if "repeat_cross_insp" in subset.columns:
        flat["n_repeat_cross_insp"]     = int(subset["repeat_cross_insp"].sum())
        flat["repeat_cross_insp_share"] = round(_share(subset["repeat_cross_insp"]), 4)
    return flat


# ── Column ordering ────────────────────────────────────────────────────────

_COL_ORDER = [
    # keys
    "fei", "snapshot_date", "year_month",
    # earliest date in current snapshot and total files seen
    "n_obs_total", "n_obs_scored", "n_obs_failed", "n_obs_low_confidence",
    "mean_confidence", "n_blank_evidence_quotes",
    # Layer 2 -- regex
    "repeat_regex_share", "systemic_regex_share", "documentation_regex_share",
    "investigation_regex_share", "contamination_regex_share",
    "data_integrity_regex_share", "patient_risk_regex_share",
    "quality_unit_regex_share", "laboratory_regex_share",
    "equipment_facility_regex_share", "process_control_regex_share",
    "wl_ref_regex_share", "oos_oot_regex_share",
    # Layer 3 -- LLM categorical
    "severity_critical_share", "severity_major_share",
    "severity_moderate_share", "severity_minor_share",
    "severity_critmajor_share", "severity_majmod_share",
    "scope_singlebatch_share", "scope_multipleproducts_share",
    "scope_facilitywide_share", "scope_unclear_share",
    "dominant_violation_category", "dominant_root_cause",
    "capital_root_cause_share", "cultural_root_cause_share",
    "mixed_root_cause_share", "unclear_root_cause_share",
    "remediation_strong_share", "remediation_partial_share",
    "remediation_weak_share", "remediation_none_share",
    # Layer 3 -- LLM binary flags
    "repeat_llm_share", "patient_risk_llm_share",
    "data_integrity_llm_share", "contamination_llm_share",
    "investigation_llm_share",
    # Layer 3 -- per-category violation shares
    "vc_labcontrols_share", "vc_productioncontrols_share",
    "vc_buildingsequipment_share", "vc_orgpersonnel_share",
    "vc_packaginglabeling_share", "vc_recordsreports_share",
    "vc_qualitysystem_share", "vc_other_share",
    # Layer 4 -- agreement / semantic lift
    "repeat_regex_llm_agreement",         "repeat_llm_only_share",
    "contamination_regex_llm_agreement",  "contamination_llm_only_share",
    "data_integrity_regex_llm_agreement", "data_integrity_llm_only_share",
    "investigation_regex_llm_agreement",  "investigation_llm_only_share",
    "patient_risk_regex_llm_agreement",   "patient_risk_llm_only_share",
    # Cross-inspection repeat (text similarity vs earlier inspections)
    "n_repeat_cross_insp", "repeat_cross_insp_share",
    # Layer 5 -- raw counts per violation category
    "n_labcontrols_obs", "n_productioncontrols_obs", "n_buildingsequipment_obs",
    "n_orgpersonnel_obs", "n_packaginglabeling_obs", "n_recordsreports_obs",
    "n_qualitysystem_obs", "n_other_obs",
    # Layer 5 -- raw counts per severity tier
    "n_critical_obs", "n_major_obs", "n_moderate_obs", "n_minor_obs",
    # Layer 5 -- joint co-occurrence flags (two-failure-mode hypothesis)
    "joint_labcontrols_qualitysystem", "joint_labcontrols_dataintegrity",
    "joint_contamination_labcontrols", "joint_qualitysystem_production",
    "multi_domain_insp",
]


# ── Main ───────────────────────────────────────────────────────────────────

def _run_aggregation(df: pd.DataFrame, out_csv: Path, label: str, version: str = "v1") -> pd.DataFrame:
    """Core aggregation logic shared by all source modes."""
    categories = VC_CATEGORIES_V2 if version == "v2" else VC_CATEGORIES_V1
    sep = "=" * 70
    print(sep)
    print(f"02_aggregate_fei_features.py — {label}")
    print(sep)

    print(f"\n-- Input QA --")
    print(f"  Rows loaded      : {len(df):,}")
    print(f"  Unique FEIs      : {df['fei'].nunique()}")
    if "filename" in df.columns:
        print(f"  Unique filenames : {df['filename'].nunique()}")
    status_counts = df["extraction_status"].value_counts(dropna=False)
    for status, cnt in status_counts.items():
        print(f"  status={status!s:<20}: {cnt}")

    df["fei"]        = pd.to_numeric(df["fei"], errors="coerce").astype("Int64")
    df["confidence"] = pd.to_numeric(df["confidence"], errors="coerce")
    df["insp_date"]  = pd.to_datetime(df["insp_date"], errors="coerce")
    df = df.dropna(subset=["fei", "insp_date"])
    print(f"  Rows with valid fei + date: {len(df):,}")

    df["repeat_cross_insp"] = _flag_cross_inspection_repeats(df)
    n_cross = int(df["repeat_cross_insp"].sum())
    print(f"  Cross-inspection repeats  : {n_cross} observations "
          f"(template overlap >= {CROSS_REPEAT_OVERLAP} vs an earlier inspection of same FEI)")

    snapshots_index = (
        df.groupby(["fei", "insp_date"])
        .size()
        .reset_index()[["fei", "insp_date"]]
        .sort_values(["fei", "insp_date"])
    )
    print(f"\n  Snapshots to build: {len(snapshots_index)}")
    print(f"  (one per unique FEI x inspection date)\n")

    rows = []
    for _, snap in snapshots_index.iterrows():
        fei  = snap["fei"]
        date = snap["insp_date"]
        subset = df[(df["fei"] == fei) & (df["insp_date"] == date)].copy()
        agg = _aggregate_snapshot(subset, categories, version)
        agg["fei"]           = int(fei)
        agg["snapshot_date"] = date.date().isoformat()
        agg["year_month"]    = date.strftime("%Y-%m")
        rows.append(agg)

    out_df = pd.DataFrame(rows)
    ordered = [c for c in _COL_ORDER if c in out_df.columns]
    extras  = [c for c in out_df.columns if c not in set(_COL_ORDER)]
    out_df  = out_df[ordered + extras]
    out_df  = out_df.sort_values(["fei", "snapshot_date"]).reset_index(drop=True)
    out_df.to_csv(out_csv, index=False)

    print(sep)
    print(f"DONE -- {len(out_df)} snapshots across {out_df['fei'].nunique()} FEIs")
    print(f"Output: {out_csv.name}  ({len(out_df.columns)} columns)")
    print(sep)

    print("\n-- Snapshots per FEI --")
    snap_counts = out_df.groupby("fei").size().describe()
    print(f"  mean={snap_counts['mean']:.1f}  min={snap_counts['min']:.0f}  max={snap_counts['max']:.0f}")
    print("\n-- Date range --")
    print(f"  Earliest: {out_df['snapshot_date'].min()}")
    print(f"  Latest  : {out_df['snapshot_date'].max()}")
    return out_df


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate FEI text features into time-series snapshots.")
    parser.add_argument(
        "--source", choices=["pdf", "redica"], default="redica",
        help=(
            "'redica' — reads step01_redica_483_obs_llm_signals_anthropic.csv "
            "(98 FEIs; primary modeling pipeline).\n"
            "'pdf'    — reads step01_fdapdf_483_obs_llm_signals_anthropic.csv "
            "(38 FEIs; kept for reference/comparison)."
        ),
    )
    parser.add_argument(
        "--provider", choices=["anthropic", "openai"], default="anthropic",
        help=(
            "Which --provider's step01 output to read (--source redica only; "
            "the pdf branch is anthropic-only). 'anthropic' reads "
            "step01_redica_483_obs_llm_signals_anthropic*.csv, 'openai' reads "
            "step01_redica_483_obs_llm_signals_openai*.csv."
        ),
    )
    parser.add_argument(
        "--prompt-version", choices=["v1", "v2"], default="v1",
        help=(
            "'v1' (default, unchanged) reads/writes the usual step01/step02 "
            "filenames. 'v2' reads step01_*_v2.csv (see "
            "01_extract_observation_signals.py --prompt-version v2) and writes "
            "step02_*_v2.csv — a separate file; v1 output is never touched."
        ),
    )
    parser.add_argument(
        "--systems", choices=["all", "product"], default="all",
        help="'product' keeps only observations in the production, laboratory, "
             "materials and packaging systems, dropping quality-system and "
             "facilities/equipment observations before aggregating. Writes to a "
             "_prodsys output file.",
    )
    parser.add_argument(
        "--model", type=str, default=None,
        help=(
            "Model tag to look for in the step01 filename, matching whatever "
            "--model was passed to 01_extract_observation_signals.py (e.g. "
            "'claude-sonnet-5'). Default: DEFAULT_V2_MODEL[--provider] when "
            "--prompt-version v2 (claude-sonnet-5 for anthropic, none for "
            "openai — gpt-5-mini is openai's own default and is never "
            "tagged), none for v1. Pass --model '' to force no tag."
        ),
    )
    parser.add_argument(
        "--tag", type=str, default="",
        help="Corpus tag from 00_load_redica_obs.py run on a workbook (e.g. "
             "'valisure43'). Reads step01_*_<tag>.csv and "
             "step00_redica_inspections_<tag>.csv, writes step02_*_<tag>.csv. "
             "Default '' keeps the original 98-FEI files.",
    )
    args = parser.parse_args()
    version = args.prompt_version
    tag = f"_{args.tag}" if args.tag else ""
    provider = args.provider
    model = args.model
    if model is None:
        model = DEFAULT_V2_MODEL[provider] if version != "v1" else None

    if args.source == "redica":
        base = REDICA_SIGNALS_CSV_ANTHROPIC if provider == "anthropic" else REDICA_SIGNALS_CSV_OPENAI
        signals_csv = _versioned(base, version, model)
        out_base = OUT_REDICA_CSV if provider == "anthropic" else OUT_REDICA_CSV.with_name(
            OUT_REDICA_CSV.stem + "_openai" + OUT_REDICA_CSV.suffix)
        out_csv = _versioned(out_base, version, model)
        insp_csv = REDICA_INSPECTIONS_CSV
        if tag:
            signals_csv = signals_csv.with_name(signals_csv.stem + tag + signals_csv.suffix)
            out_csv = out_csv.with_name(out_csv.stem + tag + out_csv.suffix)
            insp_csv = insp_csv.with_name(insp_csv.stem + tag + insp_csv.suffix)
        if not signals_csv.exists():
            sys.exit(f"\n[ERROR] Redica LLM signals not found:\n  {signals_csv}\n"
                     f"Run 01_extract_observation_signals.py --source redica --provider {provider} "
                     f"--prompt-version {version} first.\n")
        df = pd.read_csv(signals_csv)
        # keep only drug-quality inspections (step00_redica_inspections.csv keep flag)
        insp = pd.read_csv(insp_csv)
        kept = set(zip(insp.loc[insp["keep"], "fei"],
                       pd.to_datetime(insp.loc[insp["keep"], "insp_date"])))
        before, before_insp = len(df), df[["fei", "insp_date"]].drop_duplicates().shape[0]
        is_kept = [(f, d) in kept for f, d in zip(df["fei"], pd.to_datetime(df["insp_date"]))]
        df = df[is_kept]
        print(f"  drug-quality inspections only: kept {len(df):,} of {before:,} observations, "
              f"{df[['fei', 'insp_date']].drop_duplicates().shape[0]} of {before_insp} inspections")
        if "extraction_status" not in df.columns:
            df["extraction_status"] = "ok"
        if args.systems == "product":
            before, before_fei = len(df), df["fei"].nunique()
            df = df[df["violation_category"].isin(PRODUCT_SYSTEMS)]
            print(f"  --systems product: kept {len(df):,} of {before:,} observations "
                  f"({100*len(df)/before:.1f}%), {df['fei'].nunique()} of {before_fei} FEIs")
            print(f"    dropped categories: "
                  f"{sorted(set(pd.read_csv(signals_csv)['violation_category'].dropna().unique()) - PRODUCT_SYSTEMS)}")
            out_csv = out_csv.with_name(out_csv.stem + "_prodsys" + out_csv.suffix)
        default_model_desc = "claude-haiku" if provider == "anthropic" else "gpt-5-mini"
        label = (f"Redica pipeline ({provider}, {model or default_model_desc}, "
                 f"{df['fei'].nunique()} FEIs, prompt {version}{', ' + args.tag if tag else ''})")
        _run_aggregation(df, out_csv, label=label, version=version)
        return

    # Default: PDF-only pipeline
    signals_csv = _versioned(SIGNALS_CSV, version, model)
    out_csv     = _versioned(OUT_CSV, version, model)
    if not signals_csv.exists():
        sys.exit(
            f"\n[ERROR] Observation signals file not found:\n  {signals_csv}\n"
            f"Run 01_extract_observation_signals.py --prompt-version {version} first.\n"
        )

    df = pd.read_csv(signals_csv)
    out_df = _run_aggregation(df, out_csv, label=f"PDF pipeline ({model or 'claude-haiku'}) — 38 FEIs, prompt {version}", version=version)

    print("\n-- LLM lift at latest snapshot per FEI (mean across facilities) --")
    latest = out_df.sort_values("snapshot_date").groupby("fei").last().reset_index()
    for col in ["patient_risk_llm_only_share", "contamination_llm_only_share",
                "data_integrity_llm_only_share", "investigation_llm_only_share",
                "repeat_cross_insp_share"]:
        if col in latest.columns:
            print(f"  {col:<40}: {latest[col].mean():.3f}")

    print("\n-- Downstream join --")
    print("  Join: shortage_panel[fei, year_month]")
    print("        -> take most recent snapshot where snapshot_date <= prediction month")
    print("        -> use *_llm_share, *_regex_share, severity_*, remediation_* as features")
    print()


if __name__ == "__main__":
    main()
