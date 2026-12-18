"""Build the expanded FEI list to request from Redica (Dec 17 2026 meeting).

Plan agreed at the meeting: every facility (FEI) linked to a generic (ANDA)
drug, minus the FEIs Redica has already delivered or been asked for, sent to
Redica for the same inspection export as the Valisure43 delivery.

Sources of FEI x NDC links
  1. ProPublica Rx Inspector (Data/19 - ProPublica/raw/ndc_fei.csv, Nov 2025):
     carries the ANDA number and an API-only flag per link.
  2. DailyMed label parse (Data/17 - NDC-FEI Linkage/processed/all_daily_med.csv):
     every SPL establishment with its operation (manufacture, analysis, pack...).
     No application number, so NDCs are matched to an ANDA through the FDA NDC
     directory (Data/03 - FDA - NDC/product.csv) and through ProPublica's NDC->ANDA.

Already covered by Redica (excluded)
  - Site List of the Dec 2026 Valisure43 delivery
  - All 226 FEIs in the 2026-12-04 request (requested even if not delivered)
  - FEIs in redica_all_drugs_combined.csv (earlier deliveries)

Output: Data/07 - Redica/requests/20261218_Redica_ANDA_FEI_Expansion.xlsx
  Sheet "Request (new FEIs)": what goes to Redica, with priority tier.
  Sheet "All ANDA FEIs": full list with source and coverage flags.
  Sheet "Summary": counts.
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[3]
OUT = DATA / '07 - Redica/requests/20261218_Redica_ANDA_FEI_Expansion.xlsx'


def norm_fei(s):
    s = s.astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    s = s.where(s.str.fullmatch(r'\d+'))
    return s.str.lstrip('0')


def ndc11(s):
    """Product NDC (two segments) to 5-4 zero-padded form."""
    parts = s.astype(str).str.strip().str.split('-', n=2, expand=True)
    ok = parts[1].notna()
    return (parts[0].str.zfill(5) + '-' + parts[1].str.zfill(4)).where(ok)


# 1. ProPublica ------------------------------------------------------------
pp = pd.read_csv(DATA / '19 - ProPublica/raw/ndc_fei.csv', dtype=str)
pp['fei'] = norm_fei(pp.fei)
pp['ndc'] = ndc11(pp.ndc)
pp['anda'] = pp.anda.str.replace('ANDA-', 'ANDA', regex=False)
pp_anda = pp[pp.anda.notna() & pp.fei.notna()]
ppf = (pp_anda.groupby('fei').agg(pp_name=('registrant', 'first'), pp_country=('country', 'first'), pp_n_anda=('anda', 'nunique'),
                                   pp_n_ndc=('ndc', 'nunique'), pp_api_only=('api_mfr', lambda s: s.eq('TRUE').all()))
       .reset_index())

# 2. DailyMed -------------------------------------------------------------
dm = pd.read_csv(DATA / '17 - NDC-FEI Linkage/processed/all_daily_med.csv', dtype=str,
                 usecols=['ndc', 'name', 'opr_type', 'link_type', 'FEI'])
dm['fei'] = norm_fei(dm.FEI)
dm['ndc'] = ndc11(dm.ndc)
dm = dm[dm.fei.notna()]
prod = pd.read_csv(DATA / '03 - FDA - NDC/product.csv', dtype=str, encoding='latin1', sep=None, engine='python',
                   usecols=['PRODUCTNDC', 'MARKETINGCATEGORYNAME', 'APPLICATIONNUMBER'])
prod['ndc'] = ndc11(prod.PRODUCTNDC)
app = pd.concat([prod.loc[prod.MARKETINGCATEGORYNAME.eq('ANDA'), ['ndc', 'APPLICATIONNUMBER']].rename(columns={'APPLICATIONNUMBER': 'anda'}),
                 pp.loc[pp.anda.notna(), ['ndc', 'anda']]]).dropna().drop_duplicates()
ndc_known = set(prod.ndc.dropna()) | set(pp.ndc.dropna())
dm_anda = dm.merge(app, on='ndc')
MAKE = {'manufacture', 'api manufacture', 'sterilize', 'fdf manufacture', 'particle size reduction'}
dmf = (dm_anda.groupby('fei').agg(dm_name=('name', 'first'), dm_n_anda=('anda', 'nunique'), dm_n_ndc=('ndc', 'nunique'),
                                   dm_ops=('opr_type', lambda s: '; '.join(sorted(set(s.dropna())))),
                                   dm_makes=('opr_type', lambda s: bool(set(s.dropna()) & MAKE)),
                                   dm_api_only=('opr_type', lambda s: set(s.dropna()) == {'api manufacture'}))
       .reset_index())

# 3. Combine and flag Redica coverage --------------------------------------
A = ppf.merge(dmf, on='fei', how='outer')
A['in_propublica'] = A.pp_n_anda.notna()
A['in_dailymed'] = A.dm_n_anda.notna()
A['name'] = A.pp_name.fillna(A.dm_name)
A['country'] = A.pp_country
A['n_anda'] = A[['pp_n_anda', 'dm_n_anda']].max(axis=1).astype(int)
A['api_only'] = np.where(A.in_propublica & A.in_dailymed, A.pp_api_only.astype(bool) & A.dm_api_only.astype(bool),
                         A.pp_api_only.astype(object).fillna(A.dm_api_only).astype(bool))
# a DailyMed-only FEI whose ANDA operations are only analysis/pack/label is not a maker
A['maker'] = np.where(A.in_propublica, True, A.dm_makes.astype(bool))

site = pd.read_excel(DATA / '07 - Redica/raw/Valisure43_Sites_AllTabs_RedicaDec26.xlsx', sheet_name='Site List', dtype=str)
req = pd.read_excel(DATA / '07 - Redica/requests/20261204_Redica_FEI_Request.xlsx', sheet_name='All FEIs (226)', dtype=str)
old = pd.read_csv(DATA / '07 - Redica/processed/redica_all_drugs_combined.csv', dtype=str, usecols=['FEI'])
delivered = set(norm_fei(site.FEI).dropna()) | set(norm_fei(old.FEI).dropna())
requested = set(norm_fei(req.FEI).dropna())
A['redica_delivered'] = A.fei.isin(delivered)
A['redica_requested_dec4'] = A.fei.isin(requested)
A['already_covered'] = A.redica_delivered | A.redica_requested_dec4

A['priority'] = np.select([A.maker & ~A.api_only & A.in_propublica & A.in_dailymed,
                           A.maker & ~A.api_only,
                           A.maker & A.api_only],
                          ['1 Finished-dose maker, both sources', '2 Finished-dose maker, one source', '3 API-only maker'],
                          '4 Testing / packing / labeling only')
cols = ['fei', 'name', 'country', 'priority', 'n_anda', 'in_propublica', 'in_dailymed', 'api_only', 'dm_ops',
        'redica_delivered', 'redica_requested_dec4', 'already_covered']
A = A[cols].rename(columns={'dm_ops': 'dailymed_operations_on_anda_products'}).sort_values(['priority', 'n_anda'], ascending=[True, False])
new = A[~A.already_covered].drop(columns=['redica_delivered', 'redica_requested_dec4', 'already_covered'])

summ = pd.DataFrame([
    ('ProPublica FEIs (any link)', pp.fei.nunique()),
    ('ProPublica FEIs linked to an ANDA', ppf.shape[0]),
    ('DailyMed FEIs (any link)', dm.fei.nunique()),
    ('DailyMed NDCs found in NDC directory or ProPublica (%)', round(dm.ndc.isin(ndc_known).mean() * 100, 1)),
    ('DailyMed FEIs linked to an ANDA', dmf.shape[0]),
    ('ANDA FEIs in both sources', int((A.in_propublica & A.in_dailymed).sum())),
    ('ANDA FEIs, union of both sources', len(A)),
    ('  already delivered by Redica', int(A.redica_delivered.sum())),
    ('  requested Dec 4 (delivered or not)', int(A.redica_requested_dec4.sum())),
    ('  new, to request', len(new)),
] + [(f'    new, {p}', int((new.priority == p).sum())) for p in sorted(new.priority.unique())],
    columns=['item', 'count']).astype({'count': object})

with pd.ExcelWriter(OUT) as xw:
    new.to_excel(xw, sheet_name='Request (new FEIs)', index=False)
    A.to_excel(xw, sheet_name='All ANDA FEIs', index=False)
    summ.to_excel(xw, sheet_name='Summary', index=False)
print(summ.to_string(index=False))
print(new.country.value_counts().head(8).to_string())
