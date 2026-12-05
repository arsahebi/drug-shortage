# %%
"""
J Pharm Innov R&R, Reviewer 2 Results 6 (lot-to-lot): sensitivity of the main
volume correlations to how multiple tested lots are combined.

step3 takes the MAX across lots for NDMA and DMF (one value per NDC-year), and
the Difference Factor file keeps the first row per NDC. Here the same Valisure
sheets are re-aggregated with the MEAN across lots and the pooled Spearman
correlations with IQVIA volume are recomputed on the 110 NDC-year analysis
sample (manual linkage, U.S./India/China), same test as Figure 2.

Only 10 of 110 NDC-years have more than one lot (one of them has f1), so the
two versions are expected to be close.
"""
# %%
import numpy as np
import pandas as pd

import build_variant_graphs as b

SRC = open("step3_build_panel_with_valisure_july26.py").read()
NS = {}
exec(SRC[:SRC.find("# ── 1a.")], NS)  # paths + parse_qual / to_ndc11_bare helpers
PQ, N11 = NS["parse_qual"], NS["to_ndc11_bare"]

# Novast 50742-0633-60 (2024) is the only multi-lot product with f1 in the sample
NOVAST_F1_LOTS = [0.333617996035035, 0.22622929021542365]


def lots_mean(df, key, ndma_col, dmf_col, year):
    out = pd.DataFrame({"k": key,
                        "ndma_mean": df[ndma_col].apply(PQ) if ndma_col else np.nan,
                        "dmf_mean": df[dmf_col].apply(PQ)})
    g = out.dropna(subset=["k"]).groupby("k").agg(
        ndma_mean=("ndma_mean", "mean"), dmf_mean=("dmf_mean", "mean"),
        n_lots=("dmf_mean", "size")).reset_index()
    g["TestYear"] = year
    return g


def main():
    xls = pd.ExcelFile(NS["RAW24"])
    d20 = xls.parse("2020 Testing Data", dtype=str)
    d22 = xls.parse("2022 Testing Data - Actual", dtype=str)
    d24 = xls.parse("2024 Testing Data", header=1, dtype=str)
    lots = pd.concat([
        lots_mean(d20, d20["NDC"].apply(N11), "NDMA Daily Intake (ng/day)", "DMF Daily Intake (ng/day)", 2020),
        lots_mean(d22, d22["NDC11"].apply(N11).fillna(d22["NDC"].apply(N11)),
                  "NDMA (ng/Max Daily Dose)", "DMF (ng/Max Daily Dose)", 2022),
        lots_mean(d24, d24["NDC11"].apply(N11).fillna(d24["NDC"].apply(N11)),
                  None, "DMF (ng/DAY) Valisure", 2024),
    ])

    df = b.prepare("manual", "all")
    d = df[df.matched_fei.notna() & df.CountryCode.isin(b.COUNTRY_ORDER)].copy()
    d["k"] = d.NDC11.str.replace("-", "")
    d = d.drop(columns="n_lots").merge(lots, on=["k", "TestYear"], how="left")
    d["f1_mean"] = d[b.DIFF_COL]
    d.loc[d.k == "50742063360", "f1_mean"] = np.mean(NOVAST_F1_LOTS)
    print(f"NDC-years: {len(d)}; with >1 lot: {int((d.n_lots > 1).sum())}")

    v = d[d[b.VOL_COL] > 0]
    for label, col in [("DMF, max of lots", b.DMF_COL), ("DMF, mean of lots", "dmf_mean"),
                       ("NDMA, max of lots", b.NDMA_COL), ("NDMA, mean of lots", "ndma_mean"),
                       ("f1, as used", b.DIFF_COL), ("f1, mean of lots", "f1_mean")]:
        s = v[v[col].notna()]
        r = b.correlation_tests(lambda *a: None, s, col, b.VOL_COL)
        print(f"{label:20s} n={r['n_obs']:3d}  rho={r['rho']:+.3f}  p={r['p_boot']:.4f}")
    print(f"NDMA > 96 ng/day: max {int((d[b.NDMA_COL] > 96).sum())}, "
          f"mean {int((d.ndma_mean > 96).sum())} of {int(d[b.NDMA_COL].notna().sum())}")


if __name__ == "__main__":
    main()
