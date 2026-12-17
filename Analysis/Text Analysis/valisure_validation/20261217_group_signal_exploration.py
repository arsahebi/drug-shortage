"""Exploratory: Valisure failure by country and dosage profile, and by 483 signals within each group.

Written 17 December 2026 at the group meeting's request, after earlier
Valisure analyses were seen; every result here is exploratory. Unit: plant x
drug (outputs/20261214b_mechanism_country/analysis_units.csv), last coded 483
before 2024. Within-drug linear probability models, SEs clustered by plant;
Benjamini-Hochberg across all signal x group x outcome tests.
Outputs: outputs/20261217_group_signals/
"""
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

warnings.filterwarnings('ignore')
HERE = Path(__file__).resolve().parent
TA = HERE.parent
OUT = HERE / 'outputs/20261217_group_signals'
OUT.mkdir(parents=True, exist_ok=True)
U = pd.read_csv(HERE / 'outputs/20261214b_mechanism_country/analysis_units.csv', parse_dates=['insp_date'])
F = pd.read_csv(TA / 'corpus_descriptives/outputs/20261215/facility_attributes.csv')[['fei', 'dosage']]
o = pd.read_csv(TA / 'step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2_valisure43.csv', parse_dates=['insp_date'])
tf = lambda c: o[c].astype(str).str.lower().eq('true')
o['critmaj'] = o.severity_tier.isin(['Critical', 'Major'])
o['di'], o['ccr'], o['cc'], o['inv'] = tf('data_integrity_flag_llm'), tf('contamination_risk_flag_llm'), tf('contamination_flag_llm'), tf('investigation_flag_llm')
o['lab'] = o.violation_category.eq('LaboratoryControlsSystem')
o['fac'] = o.violation_category.eq('FacilitiesEquipmentSystem')
o['qs'] = o.violation_category.eq('QualitySystem')
prodsys = o.violation_category.isin(['ProductionSystem', 'LaboratoryControlsSystem', 'MaterialsSystem', 'PackagingLabelingSystem'])
o['ps_cm'] = o.critmaj & prodsys
SIG = {'critmaj': 'Critical/Major', 'ps_cm': 'Product-system Critical/Major', 'di': 'Data integrity', 'ccr': 'Contamination-control risk',
       'cc': 'Confirmed contamination', 'inv': 'Investigation failure', 'lab': 'Laboratory controls', 'fac': 'Facilities and equipment', 'qs': 'Quality system'}
P = o.groupby(['fei', 'insp_date'])[list(SIG)].mean().reset_index()
D = U[U.has_any == True].merge(P, on=['fei', 'insp_date']).merge(F, on='fei', how='left')  # noqa: E712
D['country'] = D.country.fillna('Other')


def lpm(f, d, k):
    r = smf.ols(f, d).fit(cov_type='cluster', cov_kwds={'groups': d.fei})
    lo, hi = r.conf_int().loc[k]
    return r.params[k] * 100, lo * 100, hi * 100, r.pvalues[k]


grp = []
for lab, f, k, d in [('India vs US', 'fail_any ~ C(country, Treatment("United States")) + C(drug)', 'C(country, Treatment("United States"))[T.India]', D),
                     ('China vs US', 'fail_any ~ C(country, Treatment("United States")) + C(drug)', 'C(country, Treatment("United States"))[T.China]', D),
                     ('Injectable vs oral-solid plants', 'fail_any ~ C(dosage, Treatment("Oral solids only")) + C(drug)',
                      'C(dosage, Treatment("Oral solids only"))[T.Makes injectables]', D.dropna(subset=['dosage']))]:
    b, lo, hi, p = lpm(f, d, k)
    grp.append(dict(comparison=lab, diff_pp=round(b, 1), lo=round(lo, 1), hi=round(hi, 1), p=round(p, 3)))
grp = pd.DataFrame(grp)

rows = []
groups = {'India': D.country == 'India', 'United States': D.country == 'United States', 'Makes injectables': D.dosage == 'Makes injectables',
          'Oral solids only': D.dosage == 'Oral solids only', 'Other / mixed': D.dosage == 'Other / mixed'}
OUTC = {'fail_any': ('has_any', 'any test'), 'fail_perf': ('has_perf', 'dissolution or dosage'), 'fail_contam': ('has_contam', 'carcinogens, toxic elements or talc')}
for g, mask in groups.items():
    for y, (has, ylab) in OUTC.items():
        dd = D[mask & (D[has] == True)]  # noqa: E712
        if dd[y].nunique() < 2 or dd.fei.nunique() < 15:
            continue
        for k, klab in SIG.items():
            try:
                b, lo, hi, p = lpm(f'{y} ~ I({k}*10) + C(drug)', dd, f'I({k} * 10)')
            except Exception:
                continue
            rows.append(dict(group=g, outcome=ylab, signal=klab, units=len(dd), plants=dd.fei.nunique(), base=round(dd[y].mean(), 3),
                             pp_per10=round(b, 2), lo=round(lo, 2), hi=round(hi, 2), p=p))
R = pd.DataFrame(rows)
R['q'] = multipletests(R.p, method='fdr_bh')[1]
R = R.round({'p': 4, 'q': 4}).sort_values('p')
grp.to_csv(OUT / 'group_differences.csv', index=False)
R.to_csv(OUT / 'signals_within_groups.csv', index=False)
(OUT / 'RESULTS.md').write_text('# Exploratory Valisure by group and signal\n\n## Group differences within drug\n\n```\n' + grp.to_string(index=False)
                                + '\n```\n\n## Signals within groups, top 15 of ' + str(len(R)) + ' (BH q across all)\n\n```\n' + R.head(15).to_string(index=False) + '\n```\n')
print(grp.to_string(index=False)); print(R.head(12).to_string(index=False))
