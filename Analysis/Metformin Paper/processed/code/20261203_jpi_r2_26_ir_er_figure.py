# %%
"""
J Pharm Innov R&R, Reviewer 2 comment 2.26: market volume vs tested attributes,
split by formulation (IR vs ER).

Same sample, filters, correlation test (Spearman with NDC-level block bootstrap)
and drawing style as Figure 2 in build_submission_figures.py / build_variant_graphs.py,
with one row of panels per formulation. Dissolution difference was tested only
for ER products (2024), so it stays in Figure 2 and is not repeated here.

Output: outputs/submission_figures/FigureS_IR_ER_volume_vs_quality.{tif,png}

--fill-ir: also count Aurobindo NDC 65862-0008-01 (2024) as IR. Valisure's 2024
sheet has no IR/ER label for it, so the default run drops it from both rows;
Valisure's 2020/2022 sheets and the FDA NDC directory (film-coated tablet,
ANDA077095) show it is IR. Output gets the suffix _with_aurobindo_IR.
"""
# %%
import sys

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.scale import SymmetricalLogTransform
import numpy as np

import build_variant_graphs as b
import fig1_style as fs

MM = 1 / 25.4
WIDTH = 174 * MM
OUT = b.PROC / "outputs" / "submission_figures"

matplotlib.rcParams.update({"font.family": "Arial", "font.size": 9,
                            "pdf.fonttype": 42, "ps.fonttype": 42})
fs.DPI = 600
Y_LABEL = "IQVIA Extended Units (log scale)"
METRICS = [(b.DMF_COL, "DMF (ng/day)"), (b.NDMA_COL, "NDMA (ng/day)")]
FILL_IR = {"65862-0008-01": "IR"}  # NDC11 -> formulation for 2024 rows missing a label
FORMS = [("IR", "Immediate release (IR)"), ("ER", "Extended release (ER)")]


def panel(ax, sub, col, xlab):
    for cc in b.COUNTRY_ORDER:
        s = sub[sub.CountryCode == cc]
        if len(s):
            ax.scatter(s[col], s[b.VOL_COL], s=22, alpha=0.75, color=b.COUNTRY_COLORS[cc])
    ax.set_xscale("symlog", linthresh=1)
    ax.set_yscale("log")
    ax.set_xlabel(xlab)
    ax.set_ylabel(Y_LABEL)
    res = b.correlation_tests(print, sub, col, b.VOL_COL)
    if res is None:
        return
    sig = " **" if res["p_boot"] < 0.01 else (" *" if res["p_boot"] < 0.05 else "")
    ci = f"[{res['ci_lo']:+.3f}, {res['ci_hi']:+.3f}]" if np.isfinite(res["ci_lo"]) else "[n/a]"
    ax.text(0.03, 0.97, f"n={res['n_obs']}\nrho={res['rho']:+.3f} {ci}\np={res['p_boot']:.4f}{sig}",
            transform=ax.transAxes, va="top", ha="left", fontsize=8,
            bbox=dict(boxstyle="round", facecolor="#f5eedc", edgecolor="#c9b98a", alpha=0.9))
    xs = sub[col].values.astype(float)
    ys = sub[b.VOL_COL].values.astype(float)
    if len(xs) >= 3 and xs.max() > xs.min():
        # Fit log(volume) against x in the axis's own symlog coordinates, so the
        # trend line is straight on screen. A log1p fit sampled on a linear grid
        # bent visibly where the axis switches from linear to log at x=1 (most
        # IR NDMA values are 0, so the first grid step spanned 0 to ~5 ng/day).
        tr = SymmetricalLogTransform(base=10, linthresh=1, linscale=1)
        u = tr.transform(xs)
        slope, icpt = np.polyfit(u, np.log(ys), 1)
        zu = np.linspace(u.min(), u.max(), 200)
        ax.plot(tr.inverted().transform(zu), np.exp(icpt + slope * zu), "--", color="#f4777f", linewidth=1.5)
    lo = np.log10(ax.get_ylim()[0]); hi = np.log10(ys.max())
    ax.set_ylim(top=10 ** (lo + (hi - lo) / 0.72))


def main(fill_ir=False):
    df = b.prepare("manual", "all")
    if fill_ir:
        miss = df.IR_ER.isna() & df.NDC11.isin(FILL_IR)
        df.loc[miss, "IR_ER"] = df.loc[miss, "NDC11"].map(FILL_IR)
        print(f"Filled IR_ER for {int(miss.sum())} row(s)")
    d = df[df[b.VOL_COL].notna() & (df[b.VOL_COL] > 0)
           & df.CountryCode.isin(b.COUNTRY_ORDER) & df.matched_fei.notna()]
    fig, axes = plt.subplots(2, 2, figsize=(WIDTH, 150 * MM))
    for r, (form, form_label) in enumerate(FORMS):
        for c, (col, xlab) in enumerate(METRICS):
            print(f"\n[{form_label}: {xlab}]")
            panel(axes[r, c], d[(d.IR_ER == form) & d[col].notna()], col, xlab)
        axes[r, 0].text(-0.28, 0.5, form_label, transform=axes[r, 0].transAxes, rotation=90,
                        ha="center", va="center", fontsize=10, fontweight="bold")
    b._country_legend(fig, axes[0, 0], title="Country")
    fig.tight_layout(rect=[0.03, 0.07, 1, 1])
    OUT.mkdir(parents=True, exist_ok=True)
    stem = OUT / ("FigureS_IR_ER_volume_vs_quality" + ("_with_aurobindo_IR" if fill_ir else ""))
    fs.save(fig, [stem.with_suffix(".tif")])
    fig.savefig(stem.with_suffix(".png"), dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"\nSaved {stem}.tif/.png")


if __name__ == "__main__":
    main(fill_ir="--fill-ir" in sys.argv)
