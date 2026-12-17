"""Exploratory description of the 483 corpus for the expanded section 2.3.

Written 15 December 2026. Asks how the coded findings vary by time, country,
dosage form, drug and the facility's wider regulatory history. Description
only: no models are fitted to outcomes and no API is called.

Unit: the 604 retained inspections at 200 facilities (step00 keep == True)
and their observations. Facility attributes:
  country        ProPublica Rx Inspector NDC-FEI file, most common country
  dosage profile ProPublica NDCs joined to the FDA NDC product file
  drug           Valisure 42-drug NDCs -> ProPublica facilities
  regulatory     Redica Data Availability tab (warning letters, import alerts),
                 FDA recall enterprise data (drug recalls), FDA import refusals

Outputs: corpus_descriptives/outputs/20261215/ (PNG figures, CSV tables, RESULTS.md)
"""
from __future__ import annotations
import os
import re
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR', '/private/tmp/483_matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
TA = HERE.parent
ROOT = TA.parents[1]
DATA = ROOT / 'Data'
OUT = HERE / 'outputs' / '20261215'
OUT.mkdir(parents=True, exist_ok=True)
S00 = TA / 'step00_redica_inspections_valisure43.csv'
S01 = TA / 'step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2_valisure43.csv'
PP = DATA / '19 - ProPublica/raw/ndc_fei.csv'
NDC = DATA / '03 - FDA - NDC/product.csv'
VAL = DATA / '08 - Valisure/raw/DoD Final 42 Drug Scores with ANDA and NDC info (2).xlsx'
REDICA = DATA / '07 - Redica/raw/Valisure43_Sites_AllTabs_RedicaDec26.xlsx'
RECALL = DATA / '22 - FDA - Recall/raw/Recall Data.xlsx'
REFUSAL = DATA / '23 - FDA - Import Refusal/raw/Import Refusal Data.xlsx'

BLUE, ORANGE, DARK, GRAY, LIGHT = '#24669a', '#b05c19', '#293947', '#707b84', '#c9d6e2'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.labelcolor': DARK, 'text.color': DARK,
                     'xtick.color': DARK, 'ytick.color': DARK, 'savefig.facecolor': 'white'})
SYSTEMS = [('QualitySystem', 'Quality system'), ('LaboratoryControlsSystem', 'Laboratory controls'),
           ('FacilitiesEquipmentSystem', 'Facilities & equipment'), ('ProductionSystem', 'Production'),
           ('MaterialsSystem', 'Materials'), ('PackagingLabelingSystem', 'Packaging & labeling'),
           ('Other', 'Other')]
SYS_COLORS = ['#24669a', '#5b8fbf', '#9dbcd9', '#b05c19', '#d99a62', '#ecc9a5', '#bfc5ca']
PRODUCT_SYSTEMS = {'ProductionSystem', 'LaboratoryControlsSystem', 'MaterialsSystem', 'PackagingLabelingSystem'}
FLAGS = ['data_integrity_flag_llm', 'contamination_risk_flag_llm', 'contamination_flag_llm',
         'investigation_flag_llm', 'patient_risk_flag_llm', 'repeat_flag_llm']
md: list[str] = []


def log(s=''):
    md.append(s); print(s)


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=180, bbox_inches='tight', pad_inches=.12)
    plt.close(fig)


def ndc9(x):
    a, b = str(x).split('-')[:2]
    return a.zfill(5) + b.zfill(4)


# ── Inspections and observations ───────────────────────────────────────────
ins = pd.read_csv(S00, parse_dates=['insp_date'])
obs = pd.read_csv(S01, parse_dates=['insp_date'])
for f in FLAGS:
    obs[f] = obs[f].astype(str).str.lower().eq('true')
kept = ins[ins.keep].copy()
obs = obs.merge(kept[['fei', 'insp_date', 'dqa_grade']], on=['fei', 'insp_date'])
assert (len(kept), kept.fei.nunique()) == (604, 200)
obs['critmaj'] = obs.severity_tier.isin(['Critical', 'Major'])
obs['critical'] = obs.severity_tier.eq('Critical')
obs['product_sys'] = obs.violation_category.isin(PRODUCT_SYSTEMS)
obs['year'] = obs.insp_date.dt.year

agg = obs.groupby(['fei', 'insp_date']).agg(
    n_obs=('obs_num', 'size'), critmaj_share=('critmaj', 'mean'), any_critical=('critical', 'max'),
    di_share=('data_integrity_flag_llm', 'mean'), contam_risk_share=('contamination_risk_flag_llm', 'mean'),
    product_share=('product_sys', 'mean'), n_systems=('violation_category', 'nunique')).reset_index()
I = kept.merge(agg, on=['fei', 'insp_date'], how='left')
I['n_obs'] = I.n_obs.fillna(0).astype(int)
I['year'] = I.insp_date.dt.year
I['oai'] = np.where(I.dqa_grade.isin(['NAI', 'VAI', 'OAI']), I.dqa_grade.eq('OAI'), np.nan)

# ── Facility attributes ────────────────────────────────────────────────────
pp = pd.read_csv(PP, dtype=str)
pp['fei'] = pd.to_numeric(pp.fei, errors='coerce')
pp = pp.dropna(subset=['fei']).assign(fei=lambda d: d.fei.astype(int))
pp['ndc9'] = pp.ndc.map(lambda x: ndc9(x) if isinstance(x, str) and '-' in x else None)
pp_full = pp.copy()  # all ProPublica facilities, for NDC uniqueness
pp = pp[pp.fei.isin(kept.fei)]
cmap = {'US': 'United States', 'IN': 'India', 'CN': 'China'}
country = pp.groupby('fei').country.agg(lambda s: s.mode().iloc[0] if s.notna().any() else None)
country = country.map(lambda c: cmap.get(c, 'Other') if isinstance(c, str) else None)

prod = pd.read_csv(NDC, encoding='latin1', sep=None, engine='python', dtype=str)
prod = prod[['PRODUCTNDC', 'DOSAGEFORMNAME', 'ROUTENAME', 'NONPROPRIETARYNAME']].rename(columns={'PRODUCTNDC': 'ndc'})
pn = pp.merge(prod, on='ndc', how='left')
form = pn.DOSAGEFORMNAME.fillna('').str.upper(); route = pn.ROUTENAME.fillna('').str.upper()
pn['inj'] = form.str.contains('INJECT|INFUSION|FOR SOLUTION|POWDER, FOR') & route.str.contains('INTRAVEN|MUSCULAR|SUBCUTANE|INJECT|EPIDURAL|INTRATHECAL|INTRAVIT|PARENTERAL') | form.str.contains('INJECT')
pn['oral_solid'] = route.eq('ORAL') & form.str.contains('TABLET|CAPSULE')
pn['matched'] = pn.DOSAGEFORMNAME.notna()
fp = pn[pn.matched].groupby('fei').agg(any_inj=('inj', 'max'), all_oral_solid=('oral_solid', 'min'),
                                       n_products=('ndc', 'nunique'))
fp['dosage'] = np.select([fp.any_inj, fp.all_oral_solid], ['Makes injectables', 'Oral solids only'], 'Other / mixed')
n_anda = pp.groupby('fei').anda.nunique()
api_site = pp.groupby('fei').api_mfr.apply(lambda s: s.eq('TRUE').any())

# Valisure drugs -> facilities (facility makes at least one tested NDC of that drug)
drug_rows = []
for drug, d in pd.read_excel(VAL, sheet_name=None, header=None).items():
    vals = d.astype(str).to_numpy().ravel()
    nd = {ndc9(v) for v in vals if re.match(r'^\d{4,5}-\d{3,4}(-\d{1,2})?$', v.strip())}
    drug_rows += [(drug.strip(), n) for n in nd]
vd = pd.DataFrame(drug_rows, columns=['drug', 'ndc9'])
fei_drug = vd.merge(pp[['ndc9', 'fei']].drop_duplicates(), on='ndc9')[['fei', 'drug']].drop_duplicates()

# Redica: warning letters, import alerts (counts over the Redica history)
sites = pd.read_excel(REDICA, sheet_name='Site List')[['FEI', 'Site Redica Id']]
avail = pd.read_excel(REDICA, sheet_name='Data Availability')
red = avail.merge(sites, on='Site Redica Id').rename(columns={'FEI': 'fei'})
red['fei'] = pd.to_numeric(red.fei, errors='coerce')
red = red.groupby('fei')[['Warning Letters Issued', 'Import Alerts Issued', 'FDA Inspections', '483s Issued']].max()

# FDA drug recalls linked to the making facility through the NDCs in the product
# description. The recall file's own FEI is the recalling firm, often a US
# distributor, which credits foreign plants' recalls to US sites. Only NDCs
# that ProPublica links to a single facility are used.
rc_all = pd.read_excel(RECALL)
rc_all = rc_all[rc_all['Product Type'].eq('Drugs')].copy()
NDC_RE = re.compile(r'(\d{4,5})-(\d{3,4})-\d{1,2}')
rc_all['ndc9'] = rc_all['Product Description'].fillna('').map(
    lambda s: sorted({a.zfill(5) + b.zfill(4) for a, b in NDC_RE.findall(s)}))
one = pp_full.dropna(subset=['ndc9']).groupby('ndc9').fei.nunique()
pp_unique = pp_full[pp_full.ndc9.isin(one[one == 1].index)][['ndc9', 'fei']].drop_duplicates()
rc = rc_all.explode('ndc9').merge(pp_unique, on='ndc9')
rc = rc[rc.fei.isin(kept.fei)].drop(columns='ndc9')
rc['date'] = pd.to_datetime(rc['Center Classification Date'], errors='coerce')
firm_fei_recall = set(pd.to_numeric(rc_all['FEI Number'], errors='coerce').dropna().astype(int)) & set(kept.fei)
REASONS = [('cGMP deviation', r'cgmp|good manufacturing'),
           ('Sterility / microbial', r'steril|microb|bacteria|fung|mold|endotoxin|contamina'),
           ('Impurity / carcinogen', r'impurit|nitros|ndma|ndea|nmba|benzene|carcinog'),
           ('Potency / dissolution', r'dissolution|subpoten|superpoten|potency|assay|content uniform'),
           ('Particulate / foreign', r'particulate|foreign|glass|metal'),
           ('Stability / expiry', r'stabilit|expir|degrad'),
           ('Labeling / mix-up', r'label|mix-up|mislabel|incorrect|wrong')]
txt = rc['Reason for Recall'].fillna('').str.lower()
rc['reason'] = np.select([txt.str.contains(p) for _, p in REASONS], [n for n, _ in REASONS], 'Other')
rc['year'] = pd.to_datetime(rc['Center Classification Date'], errors='coerce').dt.year
# Same window as the corpus (2015 onward) for every regulatory action
rec_events = rc[rc.year >= 2015].drop_duplicates(['fei', 'Event ID'])
recf = rec_events.groupby('fei').agg(n_recall_events=('Event ID', 'nunique'),
                                     any_class1=('Event Classification', lambda s: s.eq('Class I').any()))

ir = pd.read_excel(REFUSAL, usecols=['FEI Number', 'Refused Date', 'Product Code and Description'])
ir['fei'] = pd.to_numeric(ir['FEI Number'], errors='coerce')
ir['d'] = pd.to_datetime(ir['Refused Date'], errors='coerce')
irf = ir[ir.fei.isin(kept.fei)]  # export (16 Dec 2026) covers Oct 2016 onward
irf = irf.groupby('fei').size().rename('n_import_refusals')
# Dated warning-letter events in Redica (Data Availability counts are lifetime and undated)
_ev = pd.read_excel(REDICA, sheet_name='Red Flag Events'); _ev['fei'] = pd.to_numeric(_ev.FEI, errors='coerce')
wl_dated = _ev[_ev['Risk Event Attribute Value'].astype(str).str.contains('Warning Letter') & (_ev['Event Date'] >= '2015-01-01')]
wlf = wl_dated.groupby('fei')['Event Date'].nunique().rename('n_wl_2015')

F = pd.DataFrame(index=pd.Index(sorted(kept.fei.unique()), name='fei'))
F['country'] = country
F = F.join(fp[['dosage', 'n_products']]).join(n_anda.rename('n_anda')).join(api_site.rename('api_site'))
F = F.join(red).join(recf).join(irf).join(wlf)
F['n_recall_events'] = F.n_recall_events.fillna(0).astype(int)
F['any_class1'] = F.any_class1.astype('boolean').fillna(False).astype(bool)
F['n_import_refusals'] = F.n_import_refusals.fillna(0).astype(int)
fi = I.groupby('fei').agg(n_insp=('insp_date', 'size'), n_obs=('n_obs', 'sum'),
                          critmaj_share=('critmaj_share', 'mean'), di_share=('di_share', 'mean'),
                          ever_oai=('oai', 'max'), first=('year', 'min'), last=('year', 'max'))
F = F.join(fi)
F.reset_index().to_csv(OUT / 'facility_attributes.csv', index=False)
I = I.merge(F[['country', 'dosage']].reset_index(), on='fei', how='left')
obs = obs.merge(F[['country', 'dosage']].reset_index(), on='fei', how='left')

log('# Exploratory corpus description (expanded section 2.3)\n')
log(f'Retained inspections: {len(I)} at {I.fei.nunique()} facilities; {len(obs)} observations; '
    f'{int(I.n_obs.eq(0).sum())} inspections with no coded observation (no 483 text).\n')
log('## Linkage coverage (facilities, of 200)\n')
log(f'- Country: {F.country.notna().sum()}; {F.country.value_counts().to_dict()}')
log(f'- Dosage profile: {F.dosage.notna().sum()}; {F.dosage.value_counts().to_dict()}')
log(f'- Valisure drug link: {fei_drug.fei.nunique()} facilities, {fei_drug.drug.nunique()} drugs')
log(f'- Redica regulatory counts: {F["Warning Letters Issued"].notna().sum()}')
log(f'- Recall-firm FEI link (old method, US-biased): {len(firm_fei_recall)} facilities')
log(f'- FDA drug recalls, NDC link: {int((F.n_recall_events > 0).sum())} facilities with any recall event '
    f'({len(rec_events)} events, {int(F.any_class1.sum())} with a Class I)')
log(f'- Import refusals (export from Oct 2016): {int((F.n_import_refusals > 0).sum())} facilities; warning letters 2015+ (Redica dated events): {int(F.n_wl_2015.notna().sum())} facilities\n')
log(f'Regulatory actions from 2015 onward; recall export {rc_all["Center Classification Date"].min().date()} to {rc_all["Center Classification Date"].max().date()}; import refusals {ir.d.min().date()} to {ir.d.max().date()}.')


def rate_table(df, by, order):
    g = df.groupby(by)
    t = pd.DataFrame({'inspections': g.size(), 'facilities': g.fei.nunique(),
                      'obs_per_insp': g.n_obs.mean(), 'critmaj_share': g.critmaj_share.mean(),
                      'any_critical': g.any_critical.mean(), 'di_share': g.di_share.mean(),
                      'contam_risk_share': g.contam_risk_share.mean(), 'oai_of_graded': g.oai.mean(),
                      'n_graded': g.oai.count()})
    return t.reindex([o for o in order if o in t.index])


def system_mix(df, by, order):
    t = pd.crosstab(df[by], df.violation_category, normalize='index').reindex(columns=[k for k, _ in SYSTEMS], fill_value=0)
    return t.reindex([o for o in order if o in t.index])


def kw(df, by, col):
    groups = [g[col].dropna().to_numpy() for _, g in df.groupby(by)]
    return stats.kruskal(*groups).pvalue


def chi(df, by, col='violation_category'):
    return stats.chi2_contingency(pd.crosstab(df[by], df[col]))[1]


# ── 1. Time ────────────────────────────────────────────────────────────────
bins = [2014, 2017, 2019, 2021, 2023, 2026]
labels = ['2015-17', '2018-19', '2020-21', '2022-23', '2024-26']
I['period'] = pd.cut(I.year, bins, labels=labels).astype(str)
obs['period'] = pd.cut(obs.year, bins, labels=labels).astype(str)
Iw = I[I.n_obs > 0]
tt = rate_table(Iw, 'period', labels)
log('## 1. Time (inspections with 483 text)\n')
log('```'); log(tt.round(3).to_string()); log('```')
log(f'\nAll retained inspections per year: {I.groupby("year").size().to_dict()}')
log(f'Critical/Major share trend: Spearman rho with year {stats.spearmanr(Iw.year, Iw.critmaj_share)[0]:.3f} '
    f'(p={stats.spearmanr(Iw.year, Iw.critmaj_share)[1]:.3f}); DI share rho '
    f'{stats.spearmanr(Iw.year, Iw.di_share)[0]:.3f} (p={stats.spearmanr(Iw.year, Iw.di_share)[1]:.3f}); '
    f'system mix by period chi2 p={chi(obs, "period"):.2g}\n')
tm = system_mix(obs, 'period', labels)
log(tm.round(3).to_string()); tt.to_csv(OUT / 'by_period.csv')

fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.1))
yr = I.groupby('year').agg(n=('fei', 'size'), oai=('oai', 'mean'))
wy = Iw.groupby('year').agg(cm=('critmaj_share', 'mean'), di=('di_share', 'mean'), obs=('n_obs', 'mean'))
axes[0].bar(yr.index, yr.n, color=BLUE); axes[0].set_title('a  Retained inspections per year', loc='left', fontweight='bold')
axes[1].plot(wy.index, wy.cm * 100, 'o-', color=BLUE, label='Critical/Major share')
axes[1].plot(wy.index, wy.di * 100, 's-', color=ORANGE, label='Data-integrity share')
axes[1].plot(yr.index, yr.oai * 100, '^--', color=GRAY, label='OAI, % of graded')
axes[1].set_ylabel('%'); axes[1].legend(frameon=False, fontsize=7)
axes[1].set_title('b  Severity, data integrity, OAI', loc='left', fontweight='bold')
left = np.zeros(len(tm))
for (k, lab), c in zip(SYSTEMS, SYS_COLORS):
    axes[2].barh(tm.index, tm[k] * 100, left=left, color=c, label=lab); left += tm[k].to_numpy() * 100
axes[2].invert_yaxis(); axes[2].set_xlabel('% of observations')
axes[2].set_title('c  System mix by period', loc='left', fontweight='bold')
axes[2].legend(frameon=False, fontsize=6.5, bbox_to_anchor=(1, 1), loc='upper left')
for ax in axes[:2]:
    ax.axvspan(2019.6, 2021.6, color=LIGHT, alpha=.4, lw=0)
save(fig, 'fig_time')

# ── 2. Country ─────────────────────────────────────────────────────────────
corder = ['United States', 'India', 'China', 'Other']
ct = rate_table(Iw, 'country', corder)
log('\n## 2. Country (inspections with 483 text)\n')
log(ct.round(3).to_string())
log(f'\nKruskal-Wallis across countries: Critical/Major share p={kw(Iw, "country", "critmaj_share"):.3g}; '
    f'DI share p={kw(Iw, "country", "di_share"):.3g}; obs/insp p={kw(Iw, "country", "n_obs"):.3g}; '
    f'system mix chi2 p={chi(obs, "country"):.2g}\n')
cm_ = system_mix(obs, 'country', corder); log(cm_.round(3).to_string()); ct.to_csv(OUT / 'by_country.csv')
flag_c = obs.groupby('country')[FLAGS].mean().reindex(corder)
log('\nFlag rates (observation level)\n'); log(flag_c.round(3).to_string())


def group_figure(rt, mix, flag_t, order, name, title):
    fig, axes = plt.subplots(1, 3, figsize=(11, 1.6 + .55 * len(order)), gridspec_kw=dict(wspace=.55))
    left = np.zeros(len(mix))
    for (k, lab), c in zip(SYSTEMS, SYS_COLORS):
        axes[0].barh(mix.index, mix[k] * 100, left=left, color=c, label=lab); left += mix[k].to_numpy() * 100
    axes[0].invert_yaxis(); axes[0].set_xlabel('% of observations')
    axes[0].set_title('a  System mix', loc='left', fontweight='bold')
    axes[0].legend(frameon=False, fontsize=6, ncol=2, bbox_to_anchor=(0, -.22), loc='upper left')
    y = np.arange(len(rt)); h = .27
    for j, (col, lab, c) in enumerate([('critmaj_share', 'Critical/Major share', BLUE),
                                       ('di_share', 'Data-integrity share', ORANGE),
                                       ('oai_of_graded', 'OAI, % of graded', GRAY)]):
        axes[1].barh(y + (j - 1) * h, rt[col] * 100, h, color=c, label=lab)
    axes[1].set_yticks(y, [f'{i}\n({int(r.inspections)} insp, {int(r.facilities)} fac)' for i, r in rt.iterrows()])
    axes[1].invert_yaxis(); axes[1].set_xlabel('%'); axes[1].legend(frameon=False, fontsize=6, bbox_to_anchor=(0, -.22), loc='upper left')
    axes[1].set_title('b  Severity, data integrity, OAI', loc='left', fontweight='bold')
    fl = flag_t[['contamination_risk_flag_llm', 'investigation_flag_llm', 'repeat_flag_llm']]
    for j, (col, lab, c) in enumerate(zip(fl.columns, ['Contamination-control risk', 'Investigation failure', 'Repeat finding'],
                                          [BLUE, '#5b8fbf', ORANGE])):
        axes[2].barh(y + (j - 1) * h, fl[col] * 100, h, color=c, label=lab)
    axes[2].set_yticks(y, list(fl.index)); axes[2].invert_yaxis(); axes[2].set_xlabel('% of observations')
    axes[2].legend(frameon=False, fontsize=6, bbox_to_anchor=(0, -.22), loc='upper left'); axes[2].set_title('c  Selected flags', loc='left', fontweight='bold')
    fig.suptitle(title, x=.08, y=1.02, ha='left', fontsize=9, fontweight='bold')
    save(fig, name)


group_figure(ct, cm_, flag_c, corder, 'fig_country', 'Findings by facility country')

# ── 3. Dosage profile ──────────────────────────────────────────────────────
dorder = ['Makes injectables', 'Oral solids only', 'Other / mixed']
dt = rate_table(Iw, 'dosage', dorder)
log('\n## 3. Dosage profile (facility makes any injectable / only oral solids / other)\n')
log(dt.round(3).to_string())
log(f'\nKruskal-Wallis: Critical/Major p={kw(Iw.dropna(subset=["dosage"]), "dosage", "critmaj_share"):.3g}; '
    f'system mix chi2 p={chi(obs.dropna(subset=["dosage"]), "dosage"):.2g}\n')
dm = system_mix(obs, 'dosage', dorder); log(dm.round(3).to_string()); dt.to_csv(OUT / 'by_dosage.csv')
flag_d = obs.groupby('dosage')[FLAGS].mean().reindex(dorder)
log('\n'); log(flag_d.round(3).to_string())
group_figure(dt, dm, flag_d, dorder, 'fig_dosage', 'Findings by facility dosage profile')
log(f'\nCountry x dosage (facilities):\n\n{pd.crosstab(F.country, F.dosage).to_string()}')

# ── 4. Drugs ───────────────────────────────────────────────────────────────
Id = Iw.merge(fei_drug, on='fei')
dr = Id.groupby('drug').agg(facilities=('fei', 'nunique'), inspections=('insp_date', 'size'),
                            critmaj=('critmaj_share', 'mean'), di=('di_share', 'mean'),
                            oai=('oai', 'mean'), injectable=('dosage', lambda s: s.eq('Makes injectables').mean()))
dr = dr[dr.facilities >= 3].sort_values('critmaj')
log('\n## 4. Valisure drugs (facilities making at least one tested NDC; drugs with >= 3 facilities)\n')
log(dr.round(3).to_string()); dr.to_csv(OUT / 'by_drug.csv')
log(f'\nFacilities per drug: median {Id.groupby("drug").fei.nunique().median():.0f}; '
    f'drugs per facility: median {fei_drug.groupby("fei").drug.nunique().median():.0f}, '
    f'max {fei_drug.groupby("fei").drug.nunique().max()}. Drug groups overlap: a facility counts under every drug it makes.')
fig, ax = plt.subplots(figsize=(6.5, .2 * len(dr) + 1))
y = np.arange(len(dr))
ax.scatter(dr.critmaj * 100, y, s=dr.facilities * 6, color=BLUE, alpha=.8, label='Critical/Major share')
ax.scatter(dr.oai * 100, y, s=14, marker='|', color=ORANGE, label='OAI, % of graded')
ax.set_yticks(y, [f'{d} ({int(r.facilities)})' for d, r in dr.iterrows()], fontsize=6.5)
ax.axvline(Iw.critmaj_share.mean() * 100, color=GRAY, ls=':', lw=.8)
ax.set_xlabel('% (marker size = facilities)'); ax.legend(frameon=False, fontsize=7, loc='lower right')
ax.set_title('Findings at facilities making each tested drug', loc='left', fontweight='bold')
save(fig, 'fig_drug')

# ── 5. Regulatory history ──────────────────────────────────────────────────
F['wl'] = F.n_wl_2015.fillna(0) > 0
F['ia'] = F['Import Alerts Issued'].fillna(0) > 0
F['recall'] = F.n_recall_events > 0
F['refusal'] = F.n_import_refusals > 0
log('\n## 5. Regulatory history (facility level, 200 facilities)\n')
rows = []
for col, lab in [('wl', 'Any warning letter 2015+ (Redica)'), ('ia', 'Any import alert (Redica)'),
                 ('recall', 'Any drug recall (NDC link)'), ('any_class1', 'Any Class I recall'),
                 ('refusal', 'Any import refusal')]:
    a, b = F[F[col]], F[~F[col]]
    p_cm = stats.mannwhitneyu(a.critmaj_share.dropna(), b.critmaj_share.dropna()).pvalue if len(a) > 2 else np.nan
    p_di = stats.mannwhitneyu(a.di_share.dropna(), b.di_share.dropna()).pvalue if len(a) > 2 else np.nan
    rows.append(dict(event=lab, facilities=len(a), critmaj_with=a.critmaj_share.mean(), critmaj_without=b.critmaj_share.mean(),
                     p_critmaj=p_cm, di_with=a.di_share.mean(), di_without=b.di_share.mean(), p_di=p_di,
                     ever_oai_with=a.ever_oai.mean(), ever_oai_without=b.ever_oai.mean()))
reg = pd.DataFrame(rows); log(reg.round(3).to_string(index=False)); reg.to_csv(OUT / 'regulatory_history.csv', index=False)
log('\nRegulatory events by country (share of facilities):\n')
log(F.groupby('country')[['wl', 'ia', 'recall', 'any_class1', 'refusal']].mean().round(3).to_string())
rr = rec_events.reason.value_counts(); log(f'\nRecall reasons ({len(rec_events)} events): {rr.to_dict()}')
log(f'Recall events by year: {rec_events.year.value_counts().sort_index().to_dict()}')

fig, axes = plt.subplots(1, 2, figsize=(9.5, 2.8))
y = np.arange(len(reg)); h = .38
axes[0].barh(y - h / 2, reg.critmaj_with * 100, h, color=ORANGE, label='Facilities with the event')
axes[0].barh(y + h / 2, reg.critmaj_without * 100, h, color=LIGHT, label='Without')
axes[0].set_yticks(y, [f'{e} ({n})' for e, n in zip(reg.event, reg.facilities)]); axes[0].invert_yaxis()
axes[0].set_xlabel('Mean Critical/Major share of findings (%)'); axes[0].legend(frameon=False, fontsize=7, loc='lower right')
axes[0].set_title('a  Severity of 483 findings by regulatory history', loc='left', fontweight='bold')
axes[1].barh(rr.index, rr.values, color=BLUE); axes[1].invert_yaxis(); axes[1].set_xlabel('Recall events')
axes[1].set_title(f'b  Drug recall reasons ({int(F.recall.sum())} facilities)', loc='left', fontweight='bold')
fig.tight_layout(); save(fig, 'fig_regulatory')

# ── 6. All FDA inspections at the 203 facilities (Redica events), reason and grade ──
# The corpus holds only inspections that produced a Form 483. To read trends in
# FDA classification, use every FDA inspection Redica lists for these facilities.
import statsmodels.formula.api as smf
ev = pd.read_excel(REDICA, sheet_name='Red Flag Events')
ev['fei'] = pd.to_numeric(ev.FEI, errors='coerce')
ev = ev[ev.fei.isin(ins.fei) & ev['Event Type'].eq('Inspection') & ev['Agency List'].astype(str).str.contains('US - FDA')]
R = ev.groupby(['fei', 'Event Date'])['Risk Event Attribute Value'].apply(lambda s: ' '.join(s.astype(str))).reset_index(name='v')
R = R.rename(columns={'Event Date': 'date'})
R['grade'] = np.select([R.v.str.contains(f'{g}: Drug Quality') for g in ['OAI', 'VAI', 'NAI']], ['OAI', 'VAI', 'NAI'], '')
R['reason'] = np.select([R.v.str.contains('For-Cause'), R.v.str.contains('Pre-Approval'), R.v.str.contains('Routine')],
                        ['For-cause', 'Pre-approval', 'Routine'], 'Other')
R['year'] = R.date.dt.year
PER = ([2014, 2019, 2021, 2026], ['2015-19', '2020-21', '2022-26'])
R['per'] = pd.cut(R.year, PER[0], labels=PER[1])
Rg = R[R.grade != '']
log('\n## 6. All FDA inspections at the corpus facilities (Redica events)\n')
log(f'FDA inspections: {len(R)} at {R.fei.nunique()} facilities, {R.date.min().date()} to {R.date.max().date()}; '
    f'graded under Drug Quality Assurance: {len(Rg)} {Rg.grade.value_counts().to_dict()}')
mix = pd.crosstab(R.per, R.reason, normalize='index')
log('\nReason mix by period (share of all FDA inspections)\n'); log(mix.round(3).to_string())
oai_t = Rg.groupby('per', observed=True).grade.apply(lambda s: f"{(s == 'OAI').mean()*100:.1f}% of {len(s)}")
oai_r = Rg.groupby(['reason', 'per'], observed=True).grade.apply(lambda s: f"{(s == 'OAI').mean()*100:.1f}% of {len(s)}").unstack()
log(f'\nOAI share of graded, all reasons: {oai_t.to_dict()}'); log(oai_r.to_string())
fc = Rg.assign(fc=Rg.reason.eq('For-cause'), oai=Rg.grade.eq('OAI'))
log(f"For-cause share of OAI inspections: 2015-19 {fc[(fc.per=='2015-19') & fc.oai].fc.mean():.3f}, "
    f"2022-26 {fc[(fc.per=='2022-26') & fc.oai].fc.mean():.3f}")

# FDA Data Dashboard cross-check (Data/14 raw export)
fda = pd.read_excel(DATA / '14 - FDA - Inspection/raw/Inspections Details.xlsx')
fda = fda[fda['Product Type'].eq('Drugs') & fda['Project Area'].astype(str).str.contains('Drug Quality Assurance')]
fda['fei'] = pd.to_numeric(fda['FEI Number'], errors='coerce'); fda['date'] = pd.to_datetime(fda['Inspection End Date'], errors='coerce')
fda = fda[fda.fei.isin(ins.fei)]
fda['cls'] = fda.Classification.str.extract(r'\((\w+)\)')[0]
fda = fda.groupby(['fei', 'date']).cls.first().reset_index()
def near(r):
    x = fda[(fda.fei == r.fei) & ((fda.date - r.insp_date).abs() <= pd.Timedelta(days=14))]
    return x.cls.iloc[0] if len(x) else None
kk = kept.copy(); kk['fda_cls'] = kk.apply(near, axis=1)
both = kk[kk.dqa_grade.isin(['NAI', 'VAI', 'OAI']) & kk.fda_cls.notna()]
fda['per'] = pd.cut(fda.date.dt.year, PER[0], labels=PER[1])
fda_oai = fda.dropna(subset=['per']).groupby('per', observed=True).cls.apply(lambda s: f"{(s == 'OAI').mean()*100:.1f}% of {len(s)}")
log(f'\nFDA Data Dashboard (DQA, drugs; export ends {fda.date.max().date()}): {len(fda)} inspections at these facilities. '
    f'Corpus inspections matched within 14 days: {kk.fda_cls.notna().sum()} of {len(kk)}; same grade in '
    f'{(both.dqa_grade == both.fda_cls).sum()} of {len(both)}. Dashboard OAI share by period: {fda_oai.to_dict()}')

# Text severity within inspection reason
M = Iw.merge(R[['fei', 'date', 'reason']].rename(columns={'date': 'insp_date'}), on=['fei', 'insp_date'], how='left')
M['reason'] = M.reason.fillna('Unmatched'); M['per'] = pd.cut(M.year, PER[0], labels=PER[1]); M['yr'] = M.year - 2015
log(f'\nCorpus inspections by reason: {M.reason.value_counts().to_dict()}')
log(M.groupby(['reason', 'per'], observed=True).critmaj_share.agg(['mean', 'size']).round(3).unstack().to_string())
Mm = M[M.reason != 'Unmatched']
trend = {}
for lab, f in [('pooled', 'critmaj_share ~ yr'), ('reason-adjusted', 'critmaj_share ~ yr + C(reason)'),
               ('reason + facility fixed effects', 'critmaj_share ~ yr + C(reason) + C(fei)'),
               ('reason + country + dosage', 'critmaj_share ~ yr + C(reason) + C(country) + C(dosage)')]:
    d_ = Mm.dropna(subset=['country', 'dosage']) if 'country' in f else Mm
    r = smf.ols(f, d_).fit(cov_type='cluster', cov_kwds={'groups': d_.fei})
    ci = r.conf_int().loc['yr']; trend[lab] = (r.params['yr'], ci[0], ci[1], r.pvalues['yr'], len(d_))
    log(f'Critical/Major share per year, {lab}: {r.params["yr"]*100:.2f} pp (95% CI {ci[0]*100:.2f} to {ci[1]*100:.2f}), '
        f'p={r.pvalues["yr"]:.3f}, n={len(d_)}')
_wr = []
for rr_ in ['Routine', 'For-cause', 'Pre-approval']:
    x = M[M.reason == rr_]; rho, pv = stats.spearmanr(x.year, x.critmaj_share)
    log(f'  within {rr_}: Spearman rho {rho:.3f}, p={pv:.3f}, n={len(x)}')
    _wr.append(dict(reason=rr_, rho=round(rho, 3), p=round(pv, 3), n=len(x)))
pd.DataFrame(_wr).to_csv(OUT / 'severity_trend_by_reason.csv', index=False)
for lab, f in [('DI share, reason-adjusted', 'di_share ~ yr + C(reason)'), ('obs per inspection, reason-adjusted', 'n_obs ~ yr + C(reason)')]:
    r = smf.ols(f, Mm).fit(cov_type='cluster', cov_kwds={'groups': Mm.fei})
    log(f'{lab}: {r.params["yr"]:.4f} per year, p={r.pvalues["yr"]:.3f}')

# Did FDA's threshold for OAI change? Same narrative severity and reason, before vs after COVID
_T = I[I.dqa_grade.isin(['NAI', 'VAI', 'OAI']) & (I.n_obs > 0)].merge(
    R[['fei', 'date', 'reason']].rename(columns={'date': 'insp_date'}), on=['fei', 'insp_date'], how='left')
_T['reason'] = _T.reason.fillna('Other'); _T['oai'] = _T.dqa_grade.eq('OAI').astype(int)
_T = _T[(_T.year <= 2019) | (_T.year >= 2022)].assign(post=lambda d: (d.year >= 2022).astype(int), cm10=lambda d: d.critmaj_share * 10)
_thr = []
for lab, f in [('unadjusted for reason', 'oai ~ cm10 + post'), ('adjusted for reason', 'oai ~ cm10 + post + C(reason)')]:
    r = smf.logit(f, _T).fit(disp=0, cov_type='cluster', cov_kwds={'groups': _T.fei})
    lo, hi = np.exp(r.conf_int().loc['post'])
    _thr.append(dict(model=lab, post_or=round(np.exp(r.params['post']), 2), lo=round(lo, 2), hi=round(hi, 2), p=round(r.pvalues['post'], 3),
                     per10pt_or=round(np.exp(r.params['cm10']), 2), n=len(_T)))
    log(f'OAI threshold check, {lab}: post-COVID OR {np.exp(r.params["post"]):.2f} ({lo:.2f}-{hi:.2f}), p={r.pvalues["post"]:.3f}; '
        f'OR per 10 pts Critical/Major {np.exp(r.params["cm10"]):.2f}; n={len(_T)}')
pd.DataFrame(_thr).to_csv(OUT / 'oai_threshold_check.csv', index=False)

# Country and dosage, adjusted for each other, reason and year (inspection level)
Mc = Mm.dropna(subset=['country', 'dosage'])
adj_rows = []
for out in ['critmaj_share', 'di_share', 'contam_risk_share']:
    r = smf.ols(f'{out} ~ C(country, Treatment("United States")) + C(dosage, Treatment("Oral solids only")) + C(reason) + yr',
                Mc).fit(cov_type='cluster', cov_kwds={'groups': Mc.fei})
    keep_ = [i for i in r.params.index if 'country' in i or 'dosage' in i]
    log(f'\n{out} (adjusted, n={len(Mc)}):')
    for i in keep_:
        lo, hi = r.conf_int().loc[i]
        log(f'  {i.split("[T.")[1].rstrip("]")}: {r.params[i]*100:+.1f} pp ({lo*100:.1f} to {hi*100:.1f}), p={r.pvalues[i]:.3f}')
        adj_rows.append(dict(outcome=out, group=i.split('[T.')[1].rstrip(']'), dimension='country' if 'country' in i else 'dosage',
                             diff_pp=r.params[i]*100, lo_pp=lo*100, hi_pp=hi*100, p=r.pvalues[i], n=len(Mc)))

# Does FDA's grade show the country and dosage differences? (all classified FDA inspections)
_G = Rg.merge(F[['country', 'dosage']].reset_index(), on='fei').dropna(subset=['country', 'dosage'])
_G = _G.assign(oai=_G.grade.eq('OAI').astype(int), yr=_G.year - 2015)
_gm = []
for dim in ['country', 'dosage']:
    t = pd.crosstab(_G[dim], _G.grade, normalize='index')[['NAI', 'VAI', 'OAI']] * 100
    for grp, row in t.iterrows():
        _gm.append(dict(dimension=dim, group=grp, n=int((_G[dim] == grp).sum()), nai_pct=round(row.NAI, 1), vai_pct=round(row.VAI, 1), oai_pct=round(row.OAI, 1)))
_gm = pd.DataFrame(_gm)
r = smf.logit('oai ~ C(country, Treatment("United States")) + C(dosage, Treatment("Oral solids only")) + C(reason) + yr', _G).fit(
    disp=0, cov_type='cluster', cov_kwds={'groups': _G.fei})
for i in r.params.index:
    if 'country' in i or 'dosage' in i:
        g_ = i.split('[T.')[1].rstrip(']'); lo, hi = np.exp(r.conf_int().loc[i])
        _gm.loc[_gm.group == g_, ['oai_or', 'oai_or_lo', 'oai_or_hi', 'oai_or_p']] = [round(np.exp(r.params[i]), 2), round(lo, 2), round(hi, 2), round(r.pvalues[i], 3)]
_gm.to_csv(OUT / 'grade_by_group.csv', index=False)
log('\nFDA grade mix by country and dosage (all classified FDA inspections), with adjusted odds of OAI:'); log(_gm.to_string(index=False))
# Same text comparison among VAI inspections only
_V = Mm[Mm.dqa_grade.eq('VAI')].dropna(subset=['country', 'dosage'])
_wv = []
for out in ['critmaj_share', 'di_share', 'contam_risk_share']:
    r = smf.ols(f'{out} ~ C(country, Treatment("United States")) + C(dosage, Treatment("Oral solids only")) + C(reason) + yr', _V).fit(
        cov_type='cluster', cov_kwds={'groups': _V.fei})
    for i in r.params.index:
        if 'country' in i or 'dosage' in i:
            lo, hi = r.conf_int().loc[i]
            _wv.append(dict(outcome=out, group=i.split('[T.')[1].rstrip(']'), diff_pp=round(r.params[i] * 100, 1), lo_pp=round(lo * 100, 1), hi_pp=round(hi * 100, 1), p=round(r.pvalues[i], 3), n=len(_V)))
pd.DataFrame(_wv).to_csv(OUT / 'within_vai_differences.csv', index=False)
log(f'\nWithin VAI only (n={len(_V)}):'); log(pd.DataFrame(_wv).to_string(index=False))

# Signal profiles by country and dosage form within the same FDA label (VAI, OAI)
PROFILE = [('critmaj', 'Critical/Major'), ('data_integrity_flag_llm', 'Data Integrity'), ('contamination_risk_flag_llm', 'Contamination-Control Risk'),
           ('contamination_flag_llm', 'Confirmed Contamination'), ('investigation_flag_llm', 'Investigation Failure'),
           ('sys_lab', 'Laboratory Controls'), ('sys_fac', 'Facilities and Equipment'), ('sys_qs', 'Quality System')]
_o = obs.assign(sys_lab=obs.violation_category.eq('LaboratoryControlsSystem'), sys_fac=obs.violation_category.eq('FacilitiesEquipmentSystem'),
                sys_qs=obs.violation_category.eq('QualitySystem'))
_pi = _o.groupby(['fei', 'insp_date'])[[k for k, _ in PROFILE]].mean().reset_index()
_pi = _pi.merge(kept[['fei', 'insp_date', 'dqa_grade']], on=['fei', 'insp_date']).merge(F[['country', 'dosage']].reset_index(), on='fei')
_prof = []
for grade in ['VAI', 'OAI']:
    g = _pi[_pi.dqa_grade == grade]
    base = {lab: g[k].mean() * 100 for k, lab in PROFILE}
    for dim in ['country', 'dosage']:
        for grp, gg in g.dropna(subset=[dim]).groupby(dim):
            for k, lab in PROFILE:
                _prof.append(dict(grade=grade, dimension=dim, group=grp, signal=lab, pct=round(gg[k].mean() * 100, 1),
                                  label_avg=round(base[lab], 1), n=len(gg), facilities=gg.fei.nunique()))
_prof = pd.DataFrame(_prof)
_prof.to_csv(OUT / 'profiles_within_label.csv', index=False)
log('\nSignal profiles within the same FDA label (percent of findings, inspection means):')
log(_prof.pivot_table(index=['grade', 'dimension', 'group', 'n'], columns='signal', values='pct').round(1).to_string())

# Adjusted within-label differences for all eight profile signals, with false-discovery control
from statsmodels.stats.multitest import multipletests
_pr = _pi.merge(R[['fei', 'date', 'reason']].rename(columns={'date': 'insp_date'}), on=['fei', 'insp_date'], how='left')
_pr['reason'] = _pr.reason.fillna('Other'); _pr['yr'] = _pr.insp_date.dt.year - 2015
_wl = []
for grade in ['VAI', 'OAI']:
    d_ = _pr[_pr.dqa_grade == grade].dropna(subset=['country', 'dosage'])
    for k, lab in PROFILE:
        r = smf.ols(f'{k} ~ C(country, Treatment("United States")) + C(dosage, Treatment("Oral solids only")) + C(reason) + yr', d_.assign(**{k: d_[k].astype(float)})).fit(
            cov_type='cluster', cov_kwds={'groups': d_.fei})
        for i in r.params.index:
            if 'country' in i or 'dosage' in i:
                lo, hi = r.conf_int().loc[i]; grp = i.split('[T.')[1].rstrip(']')
                ref = 'US plants' if 'country' in i else 'oral-solid plants'
                _wl.append(dict(grade=grade, group=grp, reference=ref, signal=lab, diff_pp=round(r.params[i] * 100, 1),
                                lo_pp=round(lo * 100, 1), hi_pp=round(hi * 100, 1), p=r.pvalues[i], n=len(d_)))
_wl = pd.DataFrame(_wl)
_wl['q'] = np.nan
for grade in ['VAI', 'OAI']:
    m_ = _wl.grade == grade
    _wl.loc[m_, 'q'] = multipletests(_wl.loc[m_, 'p'], method='fdr_bh')[1]
_wl['p'] = _wl.p.round(4); _wl['q'] = _wl.q.round(4)
_wl.to_csv(OUT / 'within_label_differences.csv', index=False)
log('\nWithin-label adjusted differences, FDR q < 0.10:')
log(_wl[_wl.q < 0.10].sort_values(['grade', 'group', 'q']).to_string(index=False))

# Tables for the meeting dashboard (aggregates only)
pd.DataFrame(adj_rows).to_csv(OUT / 'adjusted_differences.csv', index=False)
pd.DataFrame([dict(model=k, pp_per_year=v[0]*100, lo_pp=v[1]*100, hi_pp=v[2]*100, p=v[3], n=v[4]) for k, v in trend.items()]).to_csv(OUT / 'severity_trend_models.csv', index=False)
pd.crosstab(R.year, R.reason).reset_index().melt(id_vars='year', var_name='reason', value_name='inspections').to_csv(OUT / 'fda_inspections_year_reason.csv', index=False)
_o = [dict(period=p_, reason=lab, oai_pct=(sub.grade == 'OAI').mean()*100, n=len(sub))
      for lab, s_ in [('All', Rg), ('Routine', Rg[Rg.reason == 'Routine']), ('For-cause', Rg[Rg.reason == 'For-cause'])]
      for p_, sub in s_.groupby('per', observed=True)]
pd.DataFrame(_o).to_csv(OUT / 'oai_period_reason.csv', index=False)
_s = [dict(period=p_, reason=r_, critmaj_pct=sub.critmaj_share.mean()*100, n=len(sub))
      for r_ in ['Routine', 'For-cause', 'Pre-approval'] for p_, sub in M[M.reason == r_].groupby('per', observed=True) if len(sub) >= 5]
pd.DataFrame(_s).to_csv(OUT / 'severity_period_reason.csv', index=False)
_g = I[I.dqa_grade.isin(['NAI', 'VAI', 'OAI']) & (I.n_obs > 0)]
_g[['dqa_grade', 'critmaj_share', 'di_share']].assign(critmaj_pct=lambda d: d.critmaj_share*100, di_pct=lambda d: d.di_share*100)[['dqa_grade', 'critmaj_pct', 'di_pct']].to_csv(OUT / 'graded_inspections_signals.csv', index=False)
log(f"\nGraded inspections with text: {len(_g)}; OAI median Critical/Major {(_g[_g.dqa_grade=='OAI'].critmaj_share.median()*100):.1f}%; "
    f"VAI at or above it: {(_g[_g.dqa_grade=='VAI'].critmaj_share >= _g[_g.dqa_grade=='OAI'].critmaj_share.median()).sum()} of {(_g.dqa_grade=='VAI').sum()}")
# OAI change split into inspection mix and reason-specific rates (classified inspections)
_t = Rg.groupby(['per', 'reason'], observed=True).agg(n=('grade', 'size'), oai=('grade', lambda x: (x == 'OAI').sum())).reset_index()
_t['rate_pct'] = (_t.oai / _t.n * 100).round(1)
_t['mix_pct'] = (_t.n / _t.groupby('per', observed=True).n.transform('sum') * 100).round(1)
_t.to_csv(OUT / 'oai_reason_mix.csv', index=False)
_a = _t[_t.per == '2015-19'].set_index('reason'); _b = _t[_t.per == '2022-26'].set_index('reason')
_ra, _rb, _ma, _mb = _a.oai / _a.n, _b.oai / _b.n, _a.n / _a.n.sum(), _b.n / _b.n.sum()
dec = pd.DataFrame([
    dict(id='obs_2015_19', label='Observed, 2015-19', oai_pct=round((_ra * _ma).sum() * 100, 1)),
    dict(id='new_rates_old_mix', label='2022-26 rates, 2015-19 mix of reasons', oai_pct=round((_rb * _ma).sum() * 100, 1)),
    dict(id='old_rates_new_mix', label='2015-19 rates, 2022-26 mix of reasons', oai_pct=round((_ra * _mb).sum() * 100, 1)),
    dict(id='obs_2022_26', label='Observed, 2022-26', oai_pct=round((_rb * _mb).sum() * 100, 1))])
dec.to_csv(OUT / 'oai_decomposition.csv', index=False)
log('\nOAI decomposition (classified inspections):'); log(dec.to_string(index=False))
log(_t.to_string(index=False))
rec_events.reason.value_counts().rename_axis('reason').reset_index(name='events').to_csv(OUT / 'recall_reasons.csv', index=False)

# ── 7. Paper figures (PDF to the paper folder, PNG preview here) ─────────────
PAPER_FIG = ROOT / 'Paper/Text Analysis/figures'
REASONS_ORDER = [('Routine', BLUE), ('For-cause', ORANGE), ('Pre-approval', '#9dbcd9'), ('Other', '#bfc5ca')]


def save_paper(fig, name):
    fig.savefig(PAPER_FIG / f'{name}.pdf', bbox_inches='tight', pad_inches=.12)
    fig.savefig(OUT / f'{name}.png', dpi=180, bbox_inches='tight', pad_inches=.12)
    plt.close(fig)


fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.2), gridspec_kw=dict(wspace=.45, hspace=.5))
(axA, axB), (axC, axD) = axes
PCOL = {'2015-19': '#b9c3cc', '2022-26': BLUE}
RNAME = {'Other': 'Other / not\nrecorded'}
yc = pd.crosstab(R.year, R.reason).reindex(columns=[r for r, _ in REASONS_ORDER], fill_value=0)
bottom = np.zeros(len(yc))
for r_, c in REASONS_ORDER:
    axA.bar(yc.index, yc[r_], bottom=bottom, color=c, label=RNAME.get(r_, r_).replace('\n', ' '), width=.8); bottom += yc[r_].to_numpy()
axA.set_ylabel('FDA inspections'); axA.set_ylim(0, yc.sum(axis=1).max() * 1.32); axA.legend(frameon=False, fontsize=7, ncol=2, loc='upper right')
axA.set_title(f'a  FDA inspections at the {R.fei.nunique()} facilities', loc='left', fontweight='bold')

def paired(ax, vals, xlabel, title, fmt, top_all=None, legend_loc='lower right'):
    rows = (['All'] if top_all is not None else []) + ['Routine', 'For-cause', 'Pre-approval', 'Other']
    y = np.arange(len(rows)); h = .38
    for j, per in enumerate(['2015-19', '2022-26']):
        v = [top_all[per] if r_ == 'All' else vals.get((per, r_), np.nan) for r_ in rows]
        ax.barh(y + (j - .5) * h, v, h, color=PCOL[per], label=f'{per}')
        for yi, vv in zip(y, v):
            ax.text(vv + .6, yi + (j - .5) * h, fmt(vv), va='center', fontsize=6.5, color=DARK,
                    fontweight='bold' if rows[yi] == 'All' else None)
    ax.set_yticks(y, ['All inspections' if r_ == 'All' else RNAME.get(r_, r_) for r_ in rows], fontsize=7.5)
    if top_all is not None:
        ax.get_yticklabels()[0].set_fontweight('bold'); ax.axhline(.5, color=GRAY, lw=.5)
    ax.invert_yaxis(); ax.set_xlabel(xlabel); ax.legend(frameon=False, fontsize=7, loc=legend_loc)
    ax.set_title(title, loc='left', fontweight='bold')

mixv = {(r.per, r.reason): r.mix_pct for r in _t.itertuples()}
ratev = {(r.per, r.reason): r.rate_pct for r in _t.itertuples()}
allv = {p_: (Rg[Rg.per == p_].grade == 'OAI').mean() * 100 for p_ in ['2015-19', '2022-26']}
paired(axB, mixv, '% of classified inspections', 'b  Mix of inspection reasons', lambda v: f'{v:.0f}%')
paired(axC, ratev, '% of that kind ending in OAI', 'c  OAI rate by inspection reason', lambda v: f'{v:.1f}%', top_all=allv, legend_loc='upper right')
_wrp = {r['reason']: r['p'] for r in _wr}
_lab = []
for lab, c in [('Routine', BLUE), ('For-cause', ORANGE), ('Pre-approval', '#9dbcd9')]:
    sub = M[M.reason == lab]
    g_ = sub.groupby('per', observed=True).critmaj_share.mean().reindex(['2015-19', '2022-26']) * 100
    axD.plot([0, 1], g_.values, '-o', color=c, lw=2.2, ms=6, label=lab)
    _lab.append((g_.values[0], g_.values[1], lab, c))
for side in (0, 1):  # dodge labels that sit close together
    pos = sorted([(v[side], i) for i, v in enumerate(_lab)]); placed = {}
    last = -99
    for v, i in pos:
        yy = max(v, last + 2.6); placed[i] = yy; last = yy
    for i, (v0, v1, lab, c) in enumerate(_lab):
        v = (v0, v1)[side]
        txt = f'{v:.0f}%' if side == 0 else f'{v:.0f}%   {lab}, p = {_wrp[lab]:.3f}'.replace('p = 0.', 'p = .')
        axD.text(-0.06 if side == 0 else 1.06, placed[i], txt, ha='right' if side == 0 else 'left', va='center', fontsize=7, color=DARK)
axD.set_xlim(-0.35, 2.1); axD.set_ylim(40, 70)
axD.set_xticks([0, 1], ['2015-19', '2022-26']); axD.set_yticks([])
axD.spines['left'].set_visible(False); axD.spines['bottom'].set_visible(False); axD.tick_params(axis='x', length=0)
axD.set_title('d  Critical/Major share of findings by reason', loc='left', fontweight='bold')
save_paper(fig, 'figure_inspection_trends')

import matplotlib.colors as mcolors
GROUPS = [('country', 'United States', 'United States'), ('country', 'India', 'India'), ('country', 'China', 'China'), ('country', 'Other', 'Other countries'),
          ('dosage', 'Makes injectables', 'Makes injectables'), ('dosage', 'Oral solids only', 'Oral solids only'), ('dosage', 'Other / mixed', 'Other or mixed')]
fig = plt.figure(figsize=(9.5, 10.2))
gs = fig.add_gridspec(3, 1, height_ratios=[2.3, 3.6, 2.6], hspace=.5)
axA = fig.add_subplot(gs[0]); axB = fig.add_subplot(gs[1]); axC = fig.add_subplot(gs[2])
ylab = [lab for _, _, lab in GROUPS]; y = np.arange(len(GROUPS))
GCOL = {'NAI': '#c9d6e2', 'VAI': '#7fa3c4', 'OAI': ORANGE}
for i, (dim, grp, lab) in enumerate(GROUPS):
    r = _gm[(_gm.dimension == dim) & (_gm.group == grp)].iloc[0]; left = 0
    for gname, col in [('NAI', 'nai_pct'), ('VAI', 'vai_pct'), ('OAI', 'oai_pct')]:
        axA.barh(i, r[col], left=left, color=GCOL[gname], height=.7, label=gname if i == 0 else None)
        if r[col] >= 6: axA.text(left + r[col] / 2, i, f'{r[col]:.0f}%', ha='center', va='center', fontsize=7, color='white' if gname == 'OAI' else DARK)
        left += r[col]
    axA.text(101, i, f'n = {int(r.n)}', va='center', fontsize=6.5, color=GRAY)
axA.set_yticks(y, ylab); axA.invert_yaxis(); axA.set_xlim(0, 100); axA.axhline(3.5, color=GRAY, lw=.6)
axA.set_xlabel('% of classified FDA inspections'); axA.legend(frameon=False, fontsize=7, ncol=3, loc='lower right', bbox_to_anchor=(1, 1.0))
axA.set_title('a  FDA classification by facility country and dosage form', loc='left', fontweight='bold', pad=14)
COMPS = [('India', 'India vs US plants'), ('China', 'China vs US plants'), ('Makes injectables', 'Injectable vs oral-solid plants')]
for ax, grade, letter, nn in [(axB, 'VAI', 'b', 365), (axC, 'OAI', 'c', 70)]:
    rows_ = []
    for grp, title in COMPS:
        sub = _wl[(_wl.grade == grade) & (_wl.group == grp) & (_wl.q < 0.05)].sort_values('diff_pp', ascending=False)
        if sub.empty: continue
        rows_.append(('h', title, None))
        rows_ += [('r', r.signal, r) for r in sub.itertuples()]
    yy = np.arange(len(rows_))[::-1]
    for (kind, lab, r), y_ in zip(rows_, yy):
        if kind == 'h': continue
        c = ORANGE if r.diff_pp > 0 else BLUE
        ax.plot([r.lo_pp, r.hi_pp], [y_, y_], color=c, lw=2); ax.plot(r.diff_pp, y_, 'o', color=c, ms=5.5)
        ax.text(1.01, y_, f'{r.diff_pp:+.1f} ({r.lo_pp:.1f} to {r.hi_pp:.1f})', fontsize=7, va='center', ha='left', color=DARK,
                transform=ax.get_yaxis_transform())
    ax.set_yticks(yy, [lab if kind == 'h' else '   ' + lab for kind, lab, _ in rows_], fontsize=7.5)
    for tl, (kind, _, _) in zip(ax.get_yticklabels(), rows_):
        if kind == 'h': tl.set_fontweight('bold')
    ax.tick_params(axis='y', length=0)
    ax.axvline(0, color=GRAY, lw=.8, ls='--'); ax.set_xlim(-56, 56); ax.set_ylim(-0.7, len(rows_) - 0.3)
    ax.spines['left'].set_visible(False)
    ax.set_xticks([-40, -20, 0, 20, 40]); ax.set_xlabel('Difference in share of findings, percentage points')
    ax.set_title(f'{letter}  Inside {grade} inspections ({nn}): differences that hold after correction', loc='left', fontweight='bold', fontsize=8.5)
fig.text(0.98, 0.02, 'Adjusted for country or dosage form, inspection reason and year; false discovery rate 5% across 40 comparisons per label.', ha='right', fontsize=6.5, color=GRAY)
save_paper(fig, 'figure_country_dosage')

(OUT / 'RESULTS.md').write_text('\n'.join(md) + '\n')
print('Wrote', OUT)
