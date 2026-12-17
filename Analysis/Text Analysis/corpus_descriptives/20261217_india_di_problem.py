"""Post hoc: data-integrity findings at Indian VAI plants and the recalls that follow.

Written 17 December 2026 after the prespecified matched recall test
(20261217_matched_recall_test.py) was seen. Reuses its inspection sample,
NDC-linked recalls and outcome windows. Everything here is exploratory and is
meant to define a problem for later confirmatory work, not to confirm one.

1. Among VAI inspections, the share followed within 730 days by a cGMP-deviation
   or potency/dissolution recall at the plant, by facility country and by
   whether the 483 recorded any data-integrity finding; logistic models within
   India and within the US (prior same-kind recall, year; SEs by facility).
2. What the data-integrity findings describe, India vs US VAI inspections:
   keyword themes in the observation text (no model calls).
3. Which recalls followed data-integrity-positive Indian VAI inspections:
   reasons and products.
Outputs: corpus_descriptives/outputs/20261217_india_di/
"""
from pathlib import Path
import contextlib
import io
import runpy

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

HERE = Path(__file__).resolve().parent
TA = HERE.parent
OUT = HERE / 'outputs' / '20261217_india_di'
OUT.mkdir(parents=True, exist_ok=True)
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(HERE / '20261217_matched_recall_test.py'))
I, rc, WIN = g['I'], g['rc'], g['WIN']
F = pd.read_csv(HERE / 'outputs/20261215/facility_attributes.csv')[['fei', 'country', 'dosage']]
V = I[I.dqa_grade.eq('VAI')].merge(F, on='fei', how='left')
V['di_any'] = (V.di > 0).astype(int)

# 1. Recall rates by country x data-integrity finding
rates = (V.groupby(['country', 'di_any']).agg(inspections=('post_gmp_pot', 'size'), plants=('fei', 'nunique'), recall=('post_gmp_pot', 'mean'))
         .reset_index())
rates['recall_pct'] = (rates.recall * 100).round(1)
rates = rates.drop(columns='recall')
rates['key'] = rates.country + '|' + rates.di_any.astype(str)
mods = []
for c in ['India', 'United States']:
    d = V[V.country == c]
    r = smf.logit('post_gmp_pot ~ di_any + pre_gmp_pot + yr', d).fit(disp=0, cov_type='cluster', cov_kwds={'groups': d.fei})
    lo, hi = np.exp(r.conf_int().loc['di_any'])
    mods.append(dict(country=c, odds_ratio=round(np.exp(r.params['di_any']), 2), lo=round(lo, 2), hi=round(hi, 2), p=round(r.pvalues['di_any'], 3),
                     inspections=len(d), plants=d.fei.nunique()))
mods = pd.DataFrame(mods)

# 2. Themes in the data-integrity findings
obs = pd.read_csv(TA / 'step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2_valisure43.csv', parse_dates=['insp_date'])
obs = obs.merge(V[['fei', 'insp_date', 'country']].drop_duplicates(), on=['fei', 'insp_date'])
di = obs[obs.data_integrity_flag_llm.astype(str).str.lower().eq('true')]
THEMES = [('Out-of-specification results invalidated or not investigated', r'out[- ]of[- ]specification|\boos\b'),
          ('Chromatography data (HPLC/GC)', r'hplc|chromatogra|\bgc\b|empower|chromeleon'),
          ('Audit trails not reviewed or disabled', r'audit trail'),
          ('Dissolution testing', r'dissolution'),
          ('Manual integration or reprocessing', r'integrat|reprocess'),
          ('Deleted or overwritten data', r'delet|overwrit'),
          ('Shared logins or weak access control', r'password|login|user (?:id|account)|access (?:control|privilege|right)')]
th = []
for c in ['India', 'United States']:
    txt = di[di.country == c].obs_text_clean.fillna('').str.lower()
    for lab, pat in THEMES:
        th.append(dict(country=c, theme=lab, pct=round(txt.str.contains(pat).mean() * 100, 1), findings=len(txt)))
th = pd.DataFrame(th)
th['key'] = th.country + '|' + th.theme
lab_share = di.groupby('country').violation_category.apply(lambda s: round((s == 'LaboratoryControlsSystem').mean() * 100, 1)).to_dict()

# 3. Recalls that followed data-integrity-positive Indian VAI inspections
hits = V[(V.country == 'India') & (V.di_any == 1) & (V.post_gmp_pot == 1)]
fol = pd.concat([rc[(rc.fei == f) & (rc.date > dt) & (rc.date <= dt + WIN) & rc.reason.isin(['cGMP deviation', 'Potency / dissolution'])]
                 for f, dt in zip(hits.fei, hits.insp_date)]).drop_duplicates(['fei', 'Event ID'])
reasons = fol.reason.value_counts().rename_axis('reason').reset_index(name='events')
dissol = int(fol['Reason for Recall'].str.contains('issolution', case=False).sum())

rates.to_csv(OUT / 'recall_rates.csv', index=False)
mods.to_csv(OUT / 'models.csv', index=False)
th.to_csv(OUT / 'di_themes.csv', index=False)
reasons.to_csv(OUT / 'following_recall_reasons.csv', index=False)
summary = pd.DataFrame([dict(id='following', events=fol['Event ID'].nunique(), plants=fol.fei.nunique(), dissolution_events=dissol,
                             india_lab_share=lab_share.get('India'), us_lab_share=lab_share.get('United States'),
                             india_di_share_of_di_pos=round((V[V.di_any == 1].country == 'India').mean() * 100, 1))])
summary.to_csv(OUT / 'summary.csv', index=False)
(OUT / 'RESULTS.md').write_text('# Data integrity at Indian VAI plants (post hoc)\n\n```\n' + rates.to_string(index=False) + '\n\n' + mods.to_string(index=False)
                                + '\n\n' + th.to_string(index=False) + '\n\n' + reasons.to_string(index=False) + '\n\n' + summary.to_string(index=False) + '\n```\n')
print(rates.to_string(index=False)); print(mods.to_string(index=False)); print(th.to_string(index=False)); print(summary.to_string(index=False))


# Added 17 Dec after review questions: specificity and mechanism checks --------
# (a) recalls of any reason; (b) DI findings about test results vs other DI;
# (c) breakdown of following recall reasons in plain categories.
V['post_all'] = [int(len(rc[(rc.fei == f) & (rc.date > d) & (rc.date <= d + WIN)]) > 0) for f, d in zip(V.fei, V.insp_date)]
di['test_related'] = di.obs_text_clean.fillna('').str.lower().str.contains(r'out[- ]of[- ]specification|\boos\b|dissolution|assay|potency')
tr = di.groupby(['fei', 'insp_date']).test_related.max().reset_index()
W = V.merge(tr, on=['fei', 'insp_date'], how='left')
W['di_kind'] = np.select([W.di_any.eq(0), W.test_related.eq(True)], ['No data-integrity finding', 'Data integrity: about test results'], 'Data integrity: other kinds')
kinds = (W[W.country.isin(['India', 'United States'])].groupby(['country', 'di_kind'])
         .agg(inspections=('post_gmp_pot', 'size'), plants=('fei', 'nunique'), matched_pct=('post_gmp_pot', 'mean'), any_recall_pct=('post_all', 'mean')).reset_index())
kinds[['matched_pct', 'any_recall_pct']] = (kinds[['matched_pct', 'any_recall_pct']] * 100).round(1)
kinds['key'] = kinds.country + '|' + kinds.di_kind
anyr = V[V.country.isin(['India', 'United States'])].groupby(['country', 'di_any']).post_all.mean().mul(100).round(1).reset_index(name='any_recall_pct')
anyr['key'] = anyr.country + '|' + anyr.di_any.astype(str)
t_ = fol['Reason for Recall'].str.lower()
plain = pd.Series(np.select([t_.str.contains('dissolution'), t_.str.contains('subpoten|superpoten|assay|potency|content uniform'), t_.str.contains('cgmp')],
                            ['Failed dissolution', 'Wrong strength (too weak, too strong or failed assay)', 'Other manufacturing-practice problem'], 'Other'))
plain = plain.value_counts().rename_axis('reason').reset_index(name='events')
plain['stability_mentions'] = int(t_.str.contains('stabil|shelf|expir').sum())
kinds.to_csv(OUT / 'di_kind_recall.csv', index=False)
anyr.to_csv(OUT / 'any_recall_rates.csv', index=False)
plain.to_csv(OUT / 'following_recalls_plain.csv', index=False)
with open(OUT / 'RESULTS.md', 'a') as fh:
    fh.write('\n## Specificity and mechanism checks\n\n```\n' + kinds.to_string(index=False) + '\n\n' + anyr.to_string(index=False) + '\n\n' + plain.to_string(index=False) + '\n```\n')
print(kinds.to_string(index=False)); print(anyr.to_string(index=False)); print(plain.to_string(index=False))


# Added 17 Dec (dashboard review): recalls for other reasons only ------------
# "Any recall" contains the quality recalls, so it always sits above them. The
# cleaner specificity check is a recall for a non-quality reason (contamination,
# sterility, labeling, other), which does not overlap the quality outcome.
QUAL = ['cGMP deviation', 'Potency / dissolution']
oth = rc[~rc.reason.isin(QUAL)]
W['post_other'] = [int(len(oth[(oth.fei == f) & (oth.date > d) & (oth.date <= d + WIN)]) > 0) for f, d in zip(W.fei, W.insp_date)]
WW = W[W.country.isin(['India', 'United States'])]
ok = (WW.groupby(['country', 'di_kind']).agg(inspections=('post_gmp_pot', 'size'), quality_pct=('post_gmp_pot', 'mean'), other_pct=('post_other', 'mean')).reset_index())
oa = (WW.groupby(['country', 'di_any']).agg(inspections=('post_gmp_pot', 'size'), quality_pct=('post_gmp_pot', 'mean'), other_pct=('post_other', 'mean')).reset_index())
for t in (ok, oa):
    t[['quality_pct', 'other_pct']] = (t[['quality_pct', 'other_pct']] * 100).round(1)
ok['key'] = ok.country + '|' + ok.di_kind
oa['key'] = oa.country + '|' + oa.di_any.astype(str)
ok.to_csv(OUT / 'quality_vs_other_by_kind.csv', index=False)
oa.to_csv(OUT / 'quality_vs_other_by_di.csv', index=False)
with open(OUT / 'RESULTS.md', 'a') as fh:
    fh.write('\n## Quality recalls vs recalls for other reasons only\n\n```\n' + ok.to_string(index=False) + '\n\n' + oa.to_string(index=False) + '\n```\n')
print(ok.to_string(index=False)); print(oa.to_string(index=False))
