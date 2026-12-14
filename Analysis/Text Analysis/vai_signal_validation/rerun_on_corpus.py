"""
rerun_on_corpus.py
────────────────────────────────────────────────────────────────────────────
Re-runs the manuscript's outcome analyses on another 483 corpus without
touching the frozen paper scripts or their outputs (paper frozen 2026-12-10).

    python rerun_on_corpus.py valisure43

For corpus tag T (from 00_load_redica_obs.py / 01_extract --obs-csv), it:
  1. builds the product-system step02 file (02_aggregate --systems product
     --tag T); the all-systems step02_..._T.csv must already exist
  2. copies the FAERS build (Data/08 - Valisure/processed/20260930_...py)
     into Data/08 - Valisure/processed/T/, pointed at step00_..._T.csv, and
     runs it for serious and product-quality cases (no API, local FAERS)
  3. copies the outcome scripts into ../vai_signal_validation_T/ (same depth,
     so their relative paths still resolve) with every corpus file name
     switched to the _T version, every propublica_* outcome file switched
     to Data/08/.../T/, and the row-count asserts that pin the 98-facility
     sample removed
  4. runs them in pipeline order; outputs land in vai_signal_validation_T/outputs

Nothing in the copies changes outcome definitions, models or settings.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

T = sys.argv[1]
HERE = Path(__file__).resolve().parent
TA = HERE.parent
ROOT = TA.parents[1]
PY = sys.executable
VAL = ROOT / "Data" / "08 - Valisure" / "processed"
MIRROR = TA / f"vai_signal_validation_{T}"

SCRIPTS = ["01_build_inspection_panel.py", "01b_build_marketscan_outcomes.py", "02_vai_signal_model.py",
           "12_within_grade_spread.py", "14_within_vai_associations.py",
           "15_within_vai_burden_associations.py", "16_faers_benchmark_extension.py",
           "17_switch_event_score.py", "18_switch_outcome_association.py",
           "20_nested_model_selection.py", "21_switch_raw_visit_rates.py"]
# asserts that hard-code the 98-facility sample sizes
PINNED = [r"assert len\(result\['serious_all'\]\) == 129", r"assert len\(result\['defect_all'\]\) == 102",
          r"assert len\(check\) == int\(d\.keep\.sum\(\)\) == 213",
          r"assert \(len\(d\), d\.fei\.nunique\(\)\) == \(86, 53\), \(len\(d\), d\.fei\.nunique\(\)\)"]


def corpus_names(s):
    s = s.replace("claudesonnet5_v2", f"claudesonnet5_v2_{T}")
    s = s.replace("step00_redica_inspections.csv", f"step00_redica_inspections_{T}.csv")
    s = s.replace("step00_redica_483_observations.csv", f"step00_redica_483_observations_{T}.csv")
    return s


def run(args, cwd):
    print(f"\n$ {' '.join(map(str, args))}", flush=True)
    subprocess.run([PY, *map(str, args)], cwd=cwd, check=True)


# 1. product-system text features
run(["02_aggregate_fei_features.py", "--prompt-version", "v2", "--systems", "product", "--tag", T], TA)

# 2. FAERS outcome files for this corpus
fd = VAL / T
fd.mkdir(exist_ok=True)
(fd / ".gitignore").write_text("*\n")
src = (VAL / "20260930_build_propublica_anda_faers.py").read_text()
src = src.replace("DATA = HERE.parents[1]", "DATA = HERE.parents[2]")
src = corpus_names(src)
(fd / "20260930_build_propublica_anda_faers.py").write_text(src)
run(["20260930_build_propublica_anda_faers.py"], fd)
run(["20260930_build_propublica_anda_faers.py", "--reactions", "quality"], fd)

# 3. mirrored outcome scripts
MIRROR.mkdir(exist_ok=True)
(MIRROR / ".gitignore").write_text("*\n")
for f in SCRIPTS:
    s = corpus_names((HERE / f).read_text())
    s = re.sub(r"""(["'/])propublica_""", rf"\1{T}/propublica_", s)
    for p in PINNED:
        s = re.sub(p, "pass  # sample-size assert removed for corpus rerun", s)
    s = s.replace("assert len(d) == 125 and ", "assert ").replace("vai=125,", "vai=len(d),")
    (MIRROR / f).write_text(s)
for spec in HERE.glob("*_specification.md"):     # scripts hash their recorded plans
    shutil.copy2(spec, MIRROR / spec.name)

# 4. pipeline order
for args in (["01_build_inspection_panel.py", "--anda-ae", "--anda-source", "propublica"],
             ["01_build_inspection_panel.py", "--anda-ae", "--anda-source", "propublica", "--systems", "product"],
             ["01b_build_marketscan_outcomes.py"],
             ["12_within_grade_spread.py"],
             ["14_within_vai_associations.py"],
             ["15_within_vai_burden_associations.py"],
             ["16_faers_benchmark_extension.py"],
             ["20_nested_model_selection.py"],
             ["17_switch_event_score.py"],
             ["18_switch_outcome_association.py"],
             ["21_switch_raw_visit_rates.py"]):
    run(args, MIRROR)
print(f"\nDone. Outputs in {MIRROR / 'outputs'}")
