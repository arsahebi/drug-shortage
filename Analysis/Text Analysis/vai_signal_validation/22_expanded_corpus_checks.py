"""Expanded-corpus checks for the product-defect / product-system comparison.

Written 15 December 2026, when the 483 paper switched to the expanded
(valisure43) corpus. Uses the exact analysis rows and model settings of
16_faers_benchmark_extension.py (original: vai_signal_validation/outputs,
expanded: vai_signal_validation_valisure43/outputs). No model or API calls
beyond scikit-learn.

1. New-facility evaluation: fit on the 86 original inspections, score
   expanded-corpus inspections at facilities absent from the original corpus,
   facility bootstrap for the interval.
2. Prior-volume reference: last-year product-defect report count alone,
   same partitions and algorithms as the benchmark.
3. Facility-block permutation of the text rows (200 reassignments).

Each check is also run on the original rows so the published values
(0.57-0.61 volume reference, permutation p < 0.02) can be compared.
"""
from __future__ import annotations
from pathlib import Path
import importlib.util
import warnings

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import roc_auc_score

warnings.filterwarnings('ignore')
HERE = Path(__file__).resolve().parent
TA = HERE.parent
spec = importlib.util.spec_from_file_location('bench', HERE / '16_faers_benchmark_extension.py')
bench = importlib.util.module_from_spec(spec); spec.loader.exec_module(bench)
TEXT, models, partition = bench.TEXT, bench.models, bench.partition

OUT = TA / 'vai_signal_validation_valisure43/outputs/20261215_expanded_checks'
ROWS = 'outputs/20261021_faers_benchmark/defect_product_analysis_rows.csv'
orig = pd.read_csv(HERE / ROWS)
expd = pd.read_csv(TA / 'vai_signal_validation_valisure43' / ROWS)
orig_feis = set(pd.read_csv(TA / 'step00_redica_inspections.csv').fei)
lines = []


def log(s=''):
    lines.append(s); print(s)


def score(model_name, model, x):
    return model.decision_function(x) if model_name == 'SVM' else model.predict_proba(x)[:, 1]


def features(d, kind):
    if kind == 'text':
        return d[TEXT].to_numpy(float)
    if kind == 'FDA 3-class':
        return pd.get_dummies(d.fda_class).reindex(columns=['NAI', 'VAI', 'OAI'], fill_value=0).to_numpy(float)
    if kind == 'prior volume':
        return np.log1p(d[['n_ae_pre4q']].to_numpy(float))
    raise KeyError(kind)


def cv(d, kind, name, reps=100):
    g = d.fei.to_numpy(); y = d.rise.to_numpy(int); x = features(d, kind); res = []
    for rep in range(reps):
        f = partition(g, rep); a = []
        for k in range(5):
            te = f == k
            if len(np.unique(y[te])) < 2 or len(np.unique(y[~te])) < 2:
                continue
            m = clone(models()[name]).fit(x[~te], y[~te])
            a.append(roc_auc_score(y[te], score(name, m, x[te])))
        res.append(np.mean(a))
    return np.array(res)


def summarize(a):
    return f'{np.median(a):.3f} ({np.percentile(a, 2.5):.3f}-{np.percentile(a, 97.5):.3f})'


# 1. New-facility evaluation --------------------------------------------------
test = expd[~expd.fei.isin(orig_feis)].reset_index(drop=True)
log('# Expanded-corpus checks: product-defect reports, product-system text\n')
log(f'Training: {len(orig)} original inspections at {orig.fei.nunique()} facilities. '
    f'Test: {len(test)} inspections at {test.fei.nunique()} facilities not in the original corpus '
    f'({int(test.rise.sum())} rises).\n')
log('## 1. Fit on original, score new facilities (facility bootstrap, 2,000 draws)\n')
log('| Predictors | Model | AUC | 95% interval |\n|---|---|---:|---|')
rng = np.random.default_rng(2026)
tf = test.fei.to_numpy(); uf = np.unique(tf)
boot_idx = [np.concatenate([np.where(tf == f)[0] for f in rng.choice(uf, len(uf))]) for _ in range(2000)]
for kind in ['text', 'FDA 3-class', 'prior volume']:
    for name in ['SVM', 'LR']:
        m = clone(models()[name]).fit(features(orig, kind), orig.rise.to_numpy(int))
        s = score(name, m, features(test, kind)); y = test.rise.to_numpy(int)
        b = [roc_auc_score(y[i], s[i]) for i in boot_idx if len(np.unique(y[i])) == 2]
        log(f'| {kind} | {name} | {roc_auc_score(y, s):.3f} | {np.percentile(b, 2.5):.3f}-{np.percentile(b, 97.5):.3f} |')
s = -test.n_ae_pre4q.to_numpy(float); y = test.rise.to_numpy(int)  # unfitted: fewer prior reports ranks higher
b = [roc_auc_score(y[i], s[i]) for i in boot_idx if len(np.unique(y[i])) == 2]
log(f'| prior count, unfitted | none | {roc_auc_score(y, s):.3f} | {np.percentile(b, 2.5):.3f}-{np.percentile(b, 97.5):.3f} |')
log('\nFacilities absent from the original corpus (step00_redica_inspections.csv). An inline run on 14 Dec used '
    'facilities absent from the 86 training rows instead (64/44, two first-delivery facilities included): SVM text 0.621.')

# 2. Prior-volume reference ---------------------------------------------------
log('\n## 2. Prior-volume reference (100 facility-grouped partitions, benchmark seeds)\n')
log('| Corpus | Model | Prior volume AUC | Text AUC |\n|---|---|---|---|')
for label, d in [('original', orig), ('expanded', expd)]:
    for name in ['LR', 'RF', 'SVM', 'GB']:
        log(f'| {label} ({len(d)}/{d.fei.nunique()}) | {name} | {summarize(cv(d, "prior volume", name))} | '
            f'{summarize(cv(d, "text", name))} |')

# 3. Facility-block permutation ---------------------------------------------
log('\n## 3. Facility-block permutation of text rows, SVM (200 reassignments, 10 partitions each)\n')
log('| Corpus | Observed AUC | Null median | Null 95th pct | Share of null >= observed | p |\n|---|---:|---:|---:|---:|---:|')
for label, d in [('original', orig), ('expanded', expd)]:
    obs = np.median(cv(d, 'text', 'SVM'))
    g = d.fei.to_numpy(); feis = np.unique(g); prng = np.random.default_rng(7); null = []
    sizes = pd.Series(g).value_counts()
    for _ in range(200):
        perm = np.arange(len(d))
        for size in np.unique(sizes):
            blocks = [np.where(g == f)[0] for f in feis if sizes[f] == size]
            for b, o in zip(blocks, prng.permutation(len(blocks))):
                perm[b] = blocks[o]
        dp = d.copy(); dp[TEXT] = d[TEXT].to_numpy()[perm]
        null.append(np.median(cv(dp, 'text', 'SVM', reps=10)))
    null = np.array(null); share = (null >= obs).mean()
    log(f'| {label} | {obs:.3f} | {np.median(null):.3f} | {np.percentile(null, 95):.3f} | {share:.3f} | '
        f'{(1 + (null >= obs).sum()) / 201:.3f} |')

OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'RESULTS.md').write_text('\n'.join(lines) + '\n')
print('Wrote', OUT / 'RESULTS.md')
