"""
17_switch_event_score.py
────────────────────────────────────────────────────────────────────────────
Rebuild the NEMA switch-design patient-outcome score (Friday_slide.pptx,
Paper/Quality Risk Index/, Dec 2026) from the aggregate MarketScan files we
already hold, then compute it in the windows around each 483 inspection.

The deck's score, per product k (labeler x exact product):
    O_k = events in the 90 days after switches TO k
    E_k = events in the 90 days before those switches x theta_d
    theta_d = after/before ratio over all switches on the same exact
              product (ingredient, route, form, strength)
    R_k = (O_k + 0.5) / (E_k + 0.5);  score = 50 + 100 * (1 - R_k)
    50 = the product's average maker; 10% more events -> 40.

What the aggregate files allow, and what they do not
  - theta is leave-maker-out (all OTHER labelers of the product), so a
    large maker does not set its own expectation. Two levels:
      L0  theta per product over the whole window
      L3q theta per product x calendar quarter (the deck's level 3 idea)
  - Patient-level controls (deck levels 1-2), two-stage weights and mass
    switches need refill-level data and are NOT reproduced here. The
    deck's India/China table moves little across levels 1-3, which is
    why an unadjusted rebuild is worth checking.
  - Events: the deck counts ER visit-days + drug-related hospital DAYS.
    Our files have ER visits (er_*) and failure-mode diagnosis ENCOUNTERS
    (dx_*), which can overlap with ER visits. Two event definitions:
      er    ER visits only
      dx    failure-mode encounters only (drug-related; added 2026-12-09
            after the ER result, at the PI's request)
      erdx  ER visits + failure-mode encounters (closest to the deck,
            may double-count an ER visit carrying a failure-mode code)
  - Scope: 13 Valisure ingredients minus the five acute ones (01b rule),
    not the deck's 712 ingredients.
  - quality_score_v2 in the delivered file is the OLDER composite (60%
    stopping after a switch). It is reported only as a loose correlate.

Part A  validation  (labeler-product, 2016Q1-2024Q3, CCAE+MDCR pooled)
  Score each labeler-product, then regress "% more events than expected"
  = 100*(R-1) on India/China vs US plant + log(1+switches) + product FE,
  SE clustered by plant, products with >= 300 switches. Compare with the
  deck's direction (China clearly worse than US, India slightly worse).

Part B  inspection windows  (plant level, same bridge as 01b)
  For each inspection in the step02 timeseries: sum O and E over the
  plant's bridged products in quarters t-4..t-1 (pre) and t+1..t+4
  (post), per cohort and pooled, under the L3q expectation. MDCR windows
  must end by 2022Q4 (vendor break), as in 01b.

Outputs (outputs/20261209_switch_event_score/)
  labeler_product_scores.csv     Part A scores, both event definitions
  country_gap.csv                Part A regression results
  validation_vs_v2.csv           Spearman vs quality_score_v2
  inspection_switch_scores.parquet  Part B, one row per FEI x inspection
  RESULTS.md                     printed summary

No text features are used here; associations with the 483 signals need a
written specification first (see within_vai_specification.md pattern).
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs" / "20261209_switch_event_score"

# Reuse 01b's constants, crosswalks and bridge so linkage rules are identical.
_spec = importlib.util.spec_from_file_location("b01", HERE / "01b_build_marketscan_outcomes.py")
b01 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b01)

PK = b01.PRODUCT_KEY
LP = ["manufacturer_labeler_code"] + PK
EVENTS = {"er": (["er_visits_after_90d"], ["er_visits_before_90d"]),
          "dx": (["dx_visits_after_90d"], ["dx_visits_before_90d"]),
          "erdx": (["er_visits_after_90d", "dx_visits_after_90d"],
                   ["er_visits_before_90d", "dx_visits_before_90d"])}
MIN_SW = 300


def load(cohort: str, xws) -> pd.DataFrame:
    d = pd.read_csv(b01.MS_DIR / f"manufacturer_product_quarter_{cohort}.csv",
                    dtype={"plant_fei": str, "manufacturer_labeler_code": str, "ndc9_list": str})
    d = d[~d["ingredient"].str.startswith(b01.ACUTE_PREFIXES)].copy()
    d["qi"] = d["quarter"].map(b01._qidx)
    last = b01.MDCR_LAST_QI if cohort == "MDCR" else b01.LAST_QI
    d = d[d["qi"] <= b01.LAST_QI].copy()
    d["cohort"] = cohort
    d["mdcr_ok"] = d["qi"] <= last
    for ev, (a, b) in EVENTS.items():
        d[f"A_{ev}"] = d[a].sum(axis=1)
        d[f"B_{ev}"] = d[b].sum(axis=1)
    # Plant bridge, identical to 01b.
    single = d["plant_fei"].notna() & ~d["plant_fei"].fillna("").str.contains(";")
    d["fei"] = d["plant_fei"].where(single)
    for _, mp in xws:
        need = d["fei"].isna()
        hit = d.loc[need, "ndc9_list"].map(lambda l: b01._single_fei(l, mp)).dropna()
        d.loc[hit.index, "fei"] = hit
    return d


def add_expected(d: pd.DataFrame, by: list[str], tag: str) -> pd.DataFrame:
    """Leave-maker-out theta within `by`; E = B * theta."""
    for ev in EVENTS:
        g = d.groupby(by)[[f"A_{ev}", f"B_{ev}"]].transform("sum")
        pa = g[f"A_{ev}"] - d[f"A_{ev}"]
        pb = (g[f"B_{ev}"] - d[f"B_{ev}"]).replace(0, np.nan)
        e = d[f"B_{ev}"] * (pa / pb)
        # O and E over the same rows: a row with no peer carries neither.
        d[f"O_{ev}_{tag}"] = d[f"A_{ev}"].where(e.notna(), 0)
        d[f"E_{ev}_{tag}"] = e.fillna(0)
    return d


def score(O, E):
    R = (O + 0.5) / (E + 0.5)
    return 50 + 100 * (1 - R), 100 * (R - 1)


def part_a(d: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    # Labeler-product over the whole window; theta per product (L0), cohorts pooled.
    lp = (d.groupby(LP + ["cohort"]).agg(
            n_switches=("n_switches", "sum"),
            **{f"A_{e}": (f"A_{e}", "sum") for e in EVENTS},
            **{f"B_{e}": (f"B_{e}", "sum") for e in EVENTS},
            **{f"{x}_{e}_L3q": (f"{x}_{e}_L3q", "sum") for e in EVENTS for x in "OE"},
            v2=("quality_score_v2", "first"),
            plant_country=("plant_country", "first"),
            fei=("fei", "first"))
          .reset_index())
    lp = add_expected(lp, PK + ["cohort"], "L0")
    lp = (lp.groupby(LP).agg(
            n_switches=("n_switches", "sum"),
            **{c: (c, "sum") for c in lp.columns if c.startswith(("A_", "B_", "O_", "E_"))},
            v2=("v2", "first"), plant_country=("plant_country", "first"),
            fei=("fei", "first"))
          .reset_index())
    for ev in EVENTS:
        for lv in ("L0", "L3q"):
            lp[f"score_{ev}_{lv}"], lp[f"pctmore_{ev}_{lv}"] = score(lp[f"O_{ev}_{lv}"], lp[f"E_{ev}_{lv}"])
            lp.loc[lp[f"E_{ev}_{lv}"] <= 0, [f"score_{ev}_{lv}", f"pctmore_{ev}_{lv}"]] = np.nan
            lp[f"rank_{ev}_{lv}"] = (lp.groupby(PK)[f"pctmore_{ev}_{lv}"]
                                     .rank(pct=True) * 100)

    # Country gap, deck slide 8 form.
    rows = []
    c = lp[(lp.n_switches >= MIN_SW) & lp.plant_country.isin(["US", "IN", "CN"])
           & ~lp.plant_country.fillna("").str.contains(";")].copy()
    c["prod"] = c[PK].astype(str).agg("|".join, axis=1)
    c["india"] = (c.plant_country == "IN").astype(int)
    c["china"] = (c.plant_country == "CN").astype(int)
    c["logsw"] = np.log1p(c.n_switches)
    for ev in EVENTS:
        for lv in ("L0", "L3q"):
            for y in (f"pctmore_{ev}_{lv}", f"rank_{ev}_{lv}"):
                s = c.dropna(subset=[y, "fei"])
                s = s[s.groupby("prod")["prod"].transform("size") >= 2]
                m = smf.ols(f"{y} ~ india + china + logsw + C(prod)", s).fit(
                    cov_type="cluster", cov_kwds={"groups": s["fei"].astype(str)})
                for v in ("india", "china"):
                    lo, hi = m.conf_int().loc[v]
                    rows.append(dict(outcome=y, term=v, est=m.params[v], lo=lo, hi=hi,
                                     p=m.pvalues[v], n_products=len(s),
                                     n_plants=s.fei.nunique(),
                                     n_plants_country=s.loc[s[v] == 1, "fei"].nunique(),
                                     n_plants_us=s.loc[s.plant_country == "US", "fei"].nunique()))
    gap = pd.DataFrame(rows)

    v = []
    for ev in EVENTS:
        for lv in ("L0", "L3q"):
            s = lp[(lp.n_switches >= MIN_SW)].dropna(subset=["v2", f"score_{ev}_{lv}"])
            r, p = spearmanr(s.v2, s[f"score_{ev}_{lv}"])
            v.append(dict(score=f"score_{ev}_{lv}", n=len(s), spearman_vs_v2=r, p=p))
    return lp, gap, pd.DataFrame(v)


def part_b(d: pd.DataFrame) -> pd.DataFrame:
    d = d[d.fei.notna()]
    cols = [f"{p}_{e}_L3q" for e in EVENTS for p in "OE"]
    agg = {c: d[(d.cohort == c) & (d.mdcr_ok if c == "MDCR" else True)]
              .groupby(["fei", "qi"])[["n_switches"] + cols].sum()
           for c in b01.COHORTS}
    ts = pd.read_csv(b01.TEXT_TS, usecols=["fei", "snapshot_date"], parse_dates=["snapshot_date"])
    ts["fei"] = ts["fei"].astype("int64").astype(str)
    ts["qi"] = ts["snapshot_date"].dt.year * 4 + ts["snapshot_date"].dt.quarter
    rows = []
    for _, r in ts.iterrows():
        row = {"fei": int(r.fei), "insp_date": r.snapshot_date}
        wins = {"pre": [r.qi + k for k in (-4, -3, -2, -1)], "post": [r.qi + k for k in (1, 2, 3, 4)]}
        for side, qs in wins.items():
            tot = None
            for c in b01.COHORTS:
                last = b01.MDCR_LAST_QI if c == "MDCR" else b01.LAST_QI
                v = b01._window(agg[c], r.fei, qs) if max(wins["post"]) <= last else \
                    pd.Series(0.0, index=agg[c].columns)
                tot = v if tot is None else tot + v
                row[f"{c.lower()}_{side}_n_sw"] = v["n_switches"]
            row[f"all_{side}_n_sw"] = tot["n_switches"]
            for e in EVENTS:
                row[f"all_{side}_O_{e}"] = tot[f"O_{e}_L3q"]
                row[f"all_{side}_E_{e}"] = tot[f"E_{e}_L3q"]
                row[f"all_{side}_score_{e}"] = (score(tot[f"O_{e}_L3q"], tot[f"E_{e}_L3q"])[0]
                                                if tot[f"E_{e}_L3q"] > 0 else np.nan)
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    xws = b01._load_crosswalks()
    d = pd.concat([load(c, xws) for c in b01.COHORTS], ignore_index=True)
    d = add_expected(d, PK + ["cohort", "qi"], "L3q")
    print(f"rows {len(d):,}; switches {d.n_switches.sum():,}; "
          f"bridged share {d.loc[d.fei.notna(), 'n_switches'].sum() / d.n_switches.sum():.1%}")

    lp, gap, v = part_a(d)
    lp.to_csv(OUT / "labeler_product_scores.csv", index=False)
    gap.to_csv(OUT / "country_gap.csv", index=False)
    v.to_csv(OUT / "validation_vs_v2.csv", index=False)

    ib = part_b(d)
    ib.to_parquet(OUT / "inspection_switch_scores.parquet", index=False)

    lines = ["# Switch-event score rebuild (17_switch_event_score.py)", "",
             f"Labeler-products scored: {len(lp)}; with >= {MIN_SW} switches: "
             f"{(lp.n_switches >= MIN_SW).sum()}", "",
             "## Country gap (positive = worse than US)", "",
             gap.round(3).to_string(index=False), "",
             "## Spearman vs delivered quality_score_v2 (older composite)", "",
             v.round(3).to_string(index=False), "",
             "## Inspection windows (pooled cohorts, L3q expectation)", ""]
    for thr in (0, 100, MIN_SW):
        k = (ib.all_pre_n_sw >= max(thr, 1)) & (ib.all_post_n_sw >= max(thr, 1))
        lines.append(f"- both sides >= {thr} switches: {k.sum()} inspections, "
                     f"{ib.loc[k, 'fei'].nunique()} plants")
    (OUT / "RESULTS.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
