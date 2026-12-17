"""Matched recall test: do the kinds of 483 findings predict the matching kind of recall?

Plan written 17 December 2026 and committed before this script was first run.

Question. Plants that share an FDA label differ in what kind of problems their
483 findings describe. Valisure measures chemical quality and cannot see
microbial or data problems. FDA drug recalls state a reason, so a finding type
can be matched to the recall it should lead to.

Unit. Retained inspections with coded 483 text (step00 keep), inspection date
1 January 2015 to 9 December 2024, so every inspection has 24 months of
follow-up in the recall export (FDA Data Dashboard, exported 16 December 2026,
last classification 9 December 2026).

Recall link. Drug recalls linked to the making facility through the National
Drug Codes in the recall's product description, using only codes that
ProPublica Rx Inspector links to a single facility (as in
20261215_corpus_descriptives.py). One recall event counts once per facility.
Reason categories by keyword, as in 20261215_corpus_descriptives.py.

Outcome windows. Any recall event of the matched kind at the facility
classified within 730 days after the inspection date. Control for the same
kind of recall at the facility in the 730 days before.

Prespecified hypotheses (one exposure each; exposure = share of the
inspection's findings, per 10 percentage points):
  H1 contamination-control risk share  -> sterility/microbial or particulate recall
  H2 confirmed contamination share     -> sterility/microbial or particulate recall
  H3 laboratory-controls share         -> potency/dissolution or stability recall
  H4 data-integrity share              -> cGMP-deviation or potency/dissolution recall
Comparator (same outcomes): FDA OAI classification vs NAI/VAI, among classified
inspections.

Model. Logistic regression of the outcome on the exposure, prior same-kind
recall, inspection year and inspection reason (Redica), standard errors
clustered by facility. Holm correction across H1-H4. Each hypothesis is also
reported with the exposure swapped to an unmatched recall kind as a
specificity check (H1/H2 against potency/dissolution or stability recalls;
H3/H4 against sterility/microbial or particulate recalls).

No API or model calls. Outputs: corpus_descriptives/outputs/20261217_matched_recall/
"""
from __future__ import annotations
from pathlib import Path
import re
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

warnings.filterwarnings('ignore')
HERE = Path(__file__).resolve().parent
TA = HERE.parent
ROOT = TA.parents[1]
DATA = ROOT / 'Data'
OUT = HERE / 'outputs' / '20261217_matched_recall'
OUT.mkdir(parents=True, exist_ok=True)
S00 = TA / 'step00_redica_inspections_valisure43.csv'
S01 = TA / 'step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2_valisure43.csv'
PP = DATA / '19 - ProPublica/raw/ndc_fei.csv'
RECALL = DATA / '22 - FDA - Recall/raw/Recall Data.xlsx'
REDICA = DATA / '07 - Redica/raw/Valisure43_Sites_AllTabs_RedicaDec26.xlsx'
END_INSP = pd.Timestamp('2024-12-09')
WIN = pd.Timedelta(days=730)
REASONS = [('cGMP deviation', r'cgmp|good manufacturing'),
           ('Sterility / microbial', r'steril|microb|bacteria|fung|mold|endotoxin|contamina'),
           ('Impurity / carcinogen', r'impurit|nitros|ndma|ndea|nmba|benzene|carcinog'),
           ('Potency / dissolution', r'dissolution|subpoten|superpoten|potency|assay|content uniform'),
           ('Particulate / foreign', r'particulate|foreign|glass|metal'),
           ('Stability / expiry', r'stabilit|expir|degrad'),
           ('Labeling / mix-up', r'label|mix-up|mislabel|incorrect|wrong')]
KINDS = {'micro': {'Sterility / microbial', 'Particulate / foreign'},
         'chem': {'Potency / dissolution', 'Stability / expiry'},
         'gmp_pot': {'cGMP deviation', 'Potency / dissolution'}}
HYP = [('H1', 'ccr', 'Contamination-control risk', 'micro', 'chem'),
       ('H2', 'cc', 'Confirmed contamination', 'micro', 'chem'),
       ('H3', 'lab', 'Laboratory controls', 'chem', 'micro'),
       ('H4', 'di', 'Data integrity', 'gmp_pot', 'micro')]
KIND_LABEL = {'micro': 'sterility/microbial or particulate', 'chem': 'potency/dissolution or stability',
              'gmp_pot': 'cGMP deviation or potency/dissolution'}


def ndc9(x):
    a, b = str(x).split('-')[:2]
    return a.zfill(5) + b.zfill(4)


# Inspections and exposures ---------------------------------------------------
ins = pd.read_csv(S00, parse_dates=['insp_date'])
obs = pd.read_csv(S01, parse_dates=['insp_date'])
tf = lambda c: obs[c].astype(str).str.lower().eq('true')
obs['ccr'], obs['cc'], obs['di'] = tf('contamination_risk_flag_llm'), tf('contamination_flag_llm'), tf('data_integrity_flag_llm')
obs['lab'] = obs.violation_category.eq('LaboratoryControlsSystem')
X = obs.groupby(['fei', 'insp_date'])[['ccr', 'cc', 'lab', 'di']].mean().reset_index()
I = ins[ins.keep & ins.insp_date.between('2015-01-01', END_INSP)][['fei', 'insp_date', 'dqa_grade']].merge(X, on=['fei', 'insp_date'])
ev = pd.read_excel(REDICA, sheet_name='Red Flag Events')
ev['fei'] = pd.to_numeric(ev.FEI, errors='coerce')
ev = ev[ev['Event Type'].eq('Inspection') & ev['Agency List'].astype(str).str.contains('US - FDA')]
R = ev.groupby(['fei', 'Event Date'])['Risk Event Attribute Value'].apply(lambda s: ' '.join(s.astype(str))).reset_index(name='v')
R['reason'] = np.select([R.v.str.contains('For-Cause'), R.v.str.contains('Pre-Approval'), R.v.str.contains('Routine')],
                        ['For-cause', 'Pre-approval', 'Routine'], 'Other')
I = I.merge(R.rename(columns={'Event Date': 'insp_date'})[['fei', 'insp_date', 'reason']], on=['fei', 'insp_date'], how='left')
I['reason'] = I.reason.fillna('Other'); I['yr'] = I.insp_date.dt.year - 2015

# Recalls linked through single-facility NDCs ---------------------------------
pp = pd.read_csv(PP, dtype=str)
pp['fei'] = pd.to_numeric(pp.fei, errors='coerce')
pp = pp.dropna(subset=['fei']).assign(fei=lambda d: d.fei.astype(int))
pp['ndc9'] = pp.ndc.map(lambda x: ndc9(x) if isinstance(x, str) and '-' in x else None)
one = pp.dropna(subset=['ndc9']).groupby('ndc9').fei.nunique()
ppu = pp[pp.ndc9.isin(one[one == 1].index)][['ndc9', 'fei']].drop_duplicates()
rc = pd.read_excel(RECALL)
rc = rc[rc['Product Type'].eq('Drugs')].copy()
NDC_RE = re.compile(r'(\d{4,5})-(\d{3,4})-\d{1,2}')
rc['ndc9'] = rc['Product Description'].fillna('').map(lambda s: sorted({a.zfill(5) + b.zfill(4) for a, b in NDC_RE.findall(s)}))
rc = rc.explode('ndc9').merge(ppu, on='ndc9')
txt = rc['Reason for Recall'].fillna('').str.lower()
rc['reason'] = np.select([txt.str.contains(p) for _, p in REASONS], [n for n, _ in REASONS], 'Other')
rc['date'] = pd.to_datetime(rc['Center Classification Date'], errors='coerce')
rc = rc[rc.fei.isin(I.fei)].drop_duplicates(['fei', 'Event ID', 'reason'])
export_end = rc.date.max()


def any_recall(fei, start, end, kinds):
    r = rc[(rc.fei == fei) & (rc.date > start) & (rc.date <= end) & rc.reason.isin(kinds)]
    return int(len(r) > 0)


for kind, reasons in KINDS.items():
    I[f'post_{kind}'] = [any_recall(f, d, d + WIN, reasons) for f, d in zip(I.fei, I.insp_date)]
    I[f'pre_{kind}'] = [any_recall(f, d - WIN, d, reasons) for f, d in zip(I.fei, I.insp_date)]
I['oai'] = np.where(I.dqa_grade.isin(['NAI', 'VAI', 'OAI']), I.dqa_grade.eq('OAI').astype(float), np.nan)


def fit(df, x, y, pre):
    f = f'{y} ~ {x} + {pre} + yr + C(reason)'
    r = smf.logit(f, df).fit(disp=0, cov_type='cluster', cov_kwds={'groups': df.fei}, maxiter=200)
    lo, hi = np.exp(r.conf_int().loc[x])
    return np.exp(r.params[x]), lo, hi, r.pvalues[x]


rows = []
for h, x, xlab, kind, other in HYP:
    d = I.assign(x10=I[x] * 10)
    for role, k in [('matched', kind), ('unmatched', other)]:
        orr, lo, hi, p = fit(d, 'x10', f'post_{k}', f'pre_{k}')
        rows.append(dict(hypothesis=h, exposure=f'{xlab} share (per 10 pts)', recall=KIND_LABEL[k], role=role,
                         odds_ratio=round(orr, 2), lo=round(lo, 2), hi=round(hi, 2), p=round(p, 4),
                         inspections=len(d), facilities=d.fei.nunique(), events_rate=round(d[f'post_{k}'].mean(), 3)))
    dg = I.dropna(subset=['oai'])
    orr, lo, hi, p = fit(dg, 'oai', f'post_{kind}', f'pre_{kind}')
    rows.append(dict(hypothesis=h, exposure='FDA OAI vs NAI/VAI', recall=KIND_LABEL[kind], role='comparator',
                     odds_ratio=round(orr, 2), lo=round(lo, 2), hi=round(hi, 2), p=round(p, 4),
                     inspections=len(dg), facilities=dg.fei.nunique(), events_rate=round(dg[f'post_{kind}'].mean(), 3)))
res = pd.DataFrame(rows)
m = res.role == 'matched'
res.loc[m, 'p_holm'] = multipletests(res.loc[m, 'p'], method='holm')[1].round(4)
res.to_csv(OUT / 'matched_recall_results.csv', index=False)
desc = (f'Inspections {len(I)} at {I.fei.nunique()} facilities, {I.insp_date.min().date()} to {I.insp_date.max().date()}; '
        f'recall export through {export_end.date()}; linked recall events at these facilities {rc["Event ID"].nunique()}.')
(OUT / 'RESULTS.md').write_text('# Matched recall test\n\n' + desc + '\n\n```\n' + res.to_string(index=False) + '\n```\n')
print(desc); print(res.to_string(index=False))


# Post hoc (added after the prespecified results above were seen) -------------
# Does data integrity add to the FDA label? (a) OAI and DI together among
# classified inspections; (b) DI among VAI inspections only.
post = []
dg = I.dropna(subset=['oai']).assign(x10=lambda d: d.di * 10)
r = smf.logit('post_gmp_pot ~ x10 + oai + pre_gmp_pot + yr + C(reason)', dg).fit(disp=0, cov_type='cluster', cov_kwds={'groups': dg.fei})
for k, lab in [('x10', 'Data integrity share (per 10 pts), adjusted for OAI'), ('oai', 'FDA OAI, adjusted for data integrity')]:
    lo, hi = np.exp(r.conf_int().loc[k])
    post.append(dict(analysis=lab, sample='classified', odds_ratio=round(np.exp(r.params[k]), 2), lo=round(lo, 2), hi=round(hi, 2), p=round(r.pvalues[k], 4), inspections=len(dg)))
dv = I[I.dqa_grade.eq('VAI')].assign(x10=lambda d: d.di * 10)
r = smf.logit('post_gmp_pot ~ x10 + pre_gmp_pot + yr + C(reason)', dv).fit(disp=0, cov_type='cluster', cov_kwds={'groups': dv.fei})
lo, hi = np.exp(r.conf_int().loc['x10'])
post.append(dict(analysis='Data integrity share (per 10 pts), VAI inspections only', sample='VAI', odds_ratio=round(np.exp(r.params['x10']), 2),
                 lo=round(lo, 2), hi=round(hi, 2), p=round(r.pvalues['x10'], 4), inspections=len(dv)))
dv = dv.assign(di_any=(dv.di > 0).astype(int))
post.append(dict(analysis='VAI with vs without any data-integrity finding: recall rate', sample='VAI',
                 odds_ratio=np.nan, lo=round(dv[dv.di_any == 1].post_gmp_pot.mean() * 100, 1), hi=round(dv[dv.di_any == 0].post_gmp_pot.mean() * 100, 1),
                 p=np.nan, inspections=len(dv)))
post = pd.DataFrame(post)
post.to_csv(OUT / 'posthoc_di_beyond_label.csv', index=False)
with open(OUT / 'RESULTS.md', 'a') as fh:
    fh.write('\n## Post hoc: does data integrity add to the FDA label?\n\n(lo/hi in the last row are recall rates % with and without a DI finding)\n\n```\n' + post.to_string(index=False) + '\n```\n')
print(post.to_string(index=False))
