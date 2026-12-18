"""Build the expanded FEI list to request from Redica (Dec 17 2026 meeting).

Plan agreed at the meeting: every facility (FEI) in a generic (ANDA) supply
chain, minus the FEIs Redica has already delivered or been asked for, sent to
Redica for the same inspection export as the Valisure43 delivery.

Sources of FEI x NDC links
  1. ProPublica Rx Inspector (Data/19 - ProPublica/raw/ndc_fei.csv, Nov 2025):
     carries the ANDA number and an API-only flag per link.
  2. DailyMed label parse (Data/17 - NDC-FEI Linkage/processed/all_daily_med.csv):
     every SPL establishment with its operation (manufacture, analysis, pack...).
     No application number, so NDCs are matched to an ANDA through the FDA NDC
     directory (Data/03 - FDA - NDC/product.csv) and through ProPublica's NDC->ANDA.

  3. FDA GDUFA self-identified generic drug facility lists, FY2014-FY2026
     (Data/16 - FDA - FEI): the official list of facilities in generic supply
     chains, with business operation (FDF/API manufacture, testing, pack,
     bioequivalence study). Parsed to Data/16 - FDA - FEI/processed/.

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
import re
import xml.etree.ElementTree as ET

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

# 3. FDA GDUFA self-identified generic drug facility lists, FY2014-FY2026 ----
# (Data/16 - FDA - FEI). Every facility that self-identified as part of a
# generic drug (ANDA) supply chain that year, with its business operation.
# Files come in three formats: SpreadsheetML 2003 XML, old binary .xls, .xlsx.
SS = '{urn:schemas-microsoft-com:office:spreadsheet}'


def read_fy(f):
    raw = f.read_bytes()
    if f.suffix == '.xlsx' or raw[:4] == b'\xd0\xcf\x11\xe0':
        d = pd.read_excel(f, sheet_name=0, header=None, dtype=str)
    else:
        raw = re.sub(rb'encoding="[^"]+"', b'encoding="latin-1"', raw.lstrip(), count=1)
        rows = []
        for r in next(ET.fromstring(raw).iter(SS + 'Worksheet')).iter(SS + 'Row'):
            row = []
            for c in r.iter(SS + 'Cell'):
                if c.get(SS + 'Index'):
                    row += [None] * (int(c.get(SS + 'Index')) - 1 - len(row))
                x = c.find(SS + 'Data')
                row.append(x.text if x is not None else None)
            rows.append(row)
        d = pd.DataFrame(rows)
    d.columns = [str(c).strip() for c in d.iloc[0]]
    return d.iloc[1:].assign(fy=int(f.name[3:7]))


G = pd.concat([read_fy(f) for f in sorted((DATA / '16 - FDA - FEI').glob('FY-*'))], ignore_index=True)
G['fei'] = norm_fei(G['FEI NUMBER'])
G['op'] = G['BUSINESS OPERATIONS'].str.strip().str.upper()
G['ctry3'] = G['BUSINESS ADDRESS'].str.strip().str.extract(r'([A-Z]{3})\s*$', expand=False)
G = G[G.fei.notna()]
G.to_csv(DATA / '16 - FDA - FEI/processed/gdufa_facilities_fy2014_2026.csv', index=False)
last = G.sort_values('fy').groupby('fei').last()
gf = (G.groupby('fei').agg(gd_first_fy=('fy', 'min'), gd_last_fy=('fy', 'max'), gd_ops=('op', lambda s: '; '.join(sorted(set(s.dropna())))))
      .join(last[['FACILITY NAME', 'ctry3']].rename(columns={'FACILITY NAME': 'gd_name', 'ctry3': 'gd_country'})).reset_index())
has = lambda pat: gf.gd_ops.str.contains(pat, regex=True)
gf['gd_fdf'], gf['gd_api'] = has('FDF MANUFACTURE'), has('API MANUFACTURE')
gf['gd_test_pack'] = has('ANALYTICAL TESTING|^PACK|; PACK|REPACK')

# 4. Combine and flag Redica coverage --------------------------------------
A = ppf.merge(dmf, on='fei', how='outer').merge(gf, on='fei', how='outer')
A['in_propublica'] = A.pp_n_anda.notna()
A['in_dailymed'] = A.dm_n_anda.notna()
A['in_gdufa'] = A.gd_ops.notna()
A['ndc_linked'] = A.in_propublica | A.in_dailymed
A['name'] = A.gd_name.fillna(A.pp_name).fillna(A.dm_name)
A['country'] = A.gd_country.fillna(A.pp_country)
A['n_anda'] = A[['pp_n_anda', 'dm_n_anda']].max(axis=1)
b = lambda c: A[c].astype(object).fillna(False).astype(bool)
A['fdf_maker'] = b('gd_fdf') | (A.in_propublica & ~b('pp_api_only')) | (b('dm_makes') & ~b('dm_api_only'))
A['api_maker'] = b('gd_api') | b('pp_api_only') | b('dm_api_only')
A['test_pack'] = b('gd_test_pack') | (A.in_dailymed & ~b('dm_makes'))
site = pd.read_excel(DATA / '07 - Redica/raw/Valisure43_Sites_AllTabs_RedicaDec26.xlsx', sheet_name='Site List', dtype=str)
req = pd.read_excel(DATA / '07 - Redica/requests/20261204_Redica_FEI_Request.xlsx', sheet_name='All FEIs (226)', dtype=str)
old = pd.read_csv(DATA / '07 - Redica/processed/redica_all_drugs_combined.csv', dtype=str, usecols=['FEI'])
delivered = set(norm_fei(site.FEI).dropna()) | set(norm_fei(old.FEI).dropna())
requested = set(norm_fei(req.FEI).dropna())
A['redica_delivered'] = A.fei.isin(delivered)
A['redica_requested_dec4'] = A.fei.isin(requested)
A['already_covered'] = A.redica_delivered | A.redica_requested_dec4

A['priority'] = np.select([A.fdf_maker & A.ndc_linked, A.fdf_maker, A.api_maker, A.test_pack],
                          ['1 Finished-dose maker, linked to NDCs', '2 Finished-dose maker, FDA generic list only (no NDC link)',
                           '3 API maker', '4 Testing / packing'],
                          '5 Bioequivalence study site / PET / other')
cols = ['fei', 'name', 'country', 'priority', 'ndc_linked', 'n_anda', 'in_gdufa', 'gd_first_fy', 'gd_last_fy', 'in_propublica', 'in_dailymed',
        'gd_ops', 'dm_ops', 'redica_delivered', 'redica_requested_dec4', 'already_covered']
A = (A[cols].rename(columns={'gd_ops': 'fda_generic_list_operations', 'dm_ops': 'dailymed_operations_on_anda_products',
                            'gd_first_fy': 'fda_list_first_fy', 'gd_last_fy': 'fda_list_last_fy'})
     .sort_values(['priority', 'n_anda'], ascending=[True, False]))
new = A[~A.already_covered].drop(columns=['redica_delivered', 'redica_requested_dec4', 'already_covered'])

summ = pd.DataFrame([
    ('FDA generic facility lists FY2014-26: FEIs', gf.shape[0]),
    ('ProPublica FEIs linked to an ANDA (Nov 2025)', ppf.shape[0]),
    ('DailyMed FEIs linked to an ANDA (labels to 2025)', dmf.shape[0]),
    ('  DailyMed NDCs whose ANDA status could be looked up (%)', round(dm.ndc.isin(ndc_known).mean() * 100, 1)),
    ('Union of all three sources', len(A)),
    ('  in all three', int((A.in_gdufa & A.in_propublica & A.in_dailymed).sum())),
    ('  linked to NDCs (ProPublica or DailyMed)', int(A.ndc_linked.sum())),
    ('  already delivered by Redica', int(A.redica_delivered.sum())),
    ('  requested Dec 4 (delivered or not)', int(A.redica_requested_dec4.sum())),
    ('  new, to request', len(new)),
] + [(f'    new, {p}', int((new.priority == p).sum())) for p in sorted(new.priority.unique())],
    columns=['item', 'count']).astype({'count': object})

with pd.ExcelWriter(OUT) as xw:
    new.to_excel(xw, sheet_name='Request (new FEIs)', index=False)
    A.to_excel(xw, sheet_name='All generic FEIs', index=False)
    summ.to_excel(xw, sheet_name='Summary', index=False)
print(summ.to_string(index=False))
print(new.country.value_counts().head(8).to_string())
