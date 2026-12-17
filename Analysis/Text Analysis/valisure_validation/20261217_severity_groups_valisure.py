"""Valisure product failure by severity group of the plant's last inspection.

Written 17 December 2026, post hoc, for the group-meeting dashboard. Uses the
plant x drug units built by 20261214b_mechanism_country_valisure42.py
(outputs/20261214b_mechanism_country/analysis_units.csv): one row per plant
and drug, failure = any Valisure test failed, severity = share of findings
coded Critical or Major (S1) or product-system Critical/Major share (S2) in
the plant's last coded 483 before 2024.

Groups follow the dashboard: A under 40%, B 40-59%, C 60-79%, D 80% or more.
Comparisons are within drug (drug fixed effects), linear probability models
with standard errors clustered by plant. No model or API calls.
"""
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

warnings.filterwarnings('ignore')
HERE = Path(__file__).resolve().parent
SRC = HERE / 'outputs/20261214b_mechanism_country/analysis_units.csv'
OUT = HERE / 'outputs/20261217_severity_groups'
OUT.mkdir(parents=True, exist_ok=True)

d = pd.read_csv(SRC)
d = d[d.has_any == True].copy()  # noqa: E712
BANDS = ([-1, 39.999, 59.999, 79.999, 101], ['A', 'B', 'C', 'D'])
d['group'] = pd.cut(d.S1 * 100, bins=BANDS[0], labels=BANDS[1])
d['D'] = (d.group == 'D').astype(int)
d['s1'] = d.S1 * 10
d['s2'] = d.S2 * 10
d['oai'] = (d.dqa_grade == 'OAI').astype(int)

rates = []
for lab, sub in [('All units', d), ('VAI only', d[d.dqa_grade == 'VAI'])]:
    for g, gg in sub.groupby('group', observed=True):
        rates.append(dict(sample=lab, group=g, units=len(gg), plants=gg.fei.nunique(), fail_pct=round(gg.fail_any.mean() * 100, 1)))
rates = pd.DataFrame(rates)

models = []
for lab, f, k in [('Group D vs A-C', 'fail_any ~ D + C(drug)', 'D'),
                  ('Per 10 points Critical/Major', 'fail_any ~ s1 + C(drug)', 's1'),
                  ('Per 10 points product-system Critical/Major', 'fail_any ~ s2 + C(drug)', 's2'),
                  ('FDA OAI vs NAI/VAI', 'fail_any ~ oai + C(drug)', 'oai')]:
    r = smf.ols(f, d).fit(cov_type='cluster', cov_kwds={'groups': d.fei})
    lo, hi = r.conf_int().loc[k]
    models.append(dict(id=k, comparison=lab, diff_pp=round(r.params[k] * 100, 1), lo_pp=round(lo * 100, 1),
                       hi_pp=round(hi * 100, 1), p=round(r.pvalues[k], 3), units=len(d), plants=d.fei.nunique()))
models = pd.DataFrame(models)

rates.to_csv(OUT / 'failure_by_group.csv', index=False)
models.to_csv(OUT / 'within_drug_models.csv', index=False)
(OUT / 'RESULTS.md').write_text(
    '# Valisure failure by severity group (post hoc)\n\n'
    f'{len(d)} plant x drug units at {d.fei.nunique()} plants; overall failure {d.fail_any.mean() * 100:.1f}%.\n\n'
    '## Failure rate by group\n\n```\n' + rates.to_string(index=False) + '\n```\n\n'
    '## Within-drug models (drug fixed effects, SEs clustered by plant)\n\n```\n' + models.to_string(index=False) + '\n```\n')
print(rates.to_string(index=False)); print(models.to_string(index=False))
