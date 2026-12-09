"""Implement within_vai_specification.md; no source writes, LLM calls or CV.

Run from the repository root with .venv/bin/python and this script's path.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from scipy.stats import t
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TEXT = HERE.parent
OLD = HERE/'outputs'
OUT = OLD/'20261020_within_vai'
OBS = TEXT/'step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2.csv'
INSP = TEXT/'step00_redica_inspections.csv'
TS = TEXT/'step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2.csv'
VAL = ROOT/'Data/08 - Valisure/processed'
MS = OLD/'marketscan_inspection_outcomes.parquet'
PANEL = OLD/'fei_ae_panel_inspection_centered_anda_propublica.parquet'
MAP = VAL/'propublica_anda_fei_map.csv'
FAERS = {
    'faers_serious': VAL/'propublica_fei_ae_quarterly_single_cases.csv',
    'faers_defect': VAL/'propublica_fei_ae_quarterly_single_cases_quality.csv',
}
FLAGS = {
    'data_integrity': ('data_integrity_flag_llm', 'Data integrity'),
    'confirmed_contamination': ('contamination_flag_llm', 'Confirmed contamination'),
    'contamination_risk': ('contamination_risk_flag_llm', 'Contamination-control risk'),
    'patient_risk': ('patient_risk_flag_llm', 'Patient risk'),
    'investigation': ('investigation_flag_llm', 'Investigation failure'),
    'repeat': ('repeat_flag_llm', 'Explicit repeat finding'),
}
MAIN = ['faers_serious', 'faers_defect', 'ccae_stopping', 'ccae_er']
NAMES = {
    'faers_serious': 'Serious FAERS reports', 'faers_defect': 'Product-defect FAERS reports',
    'ccae_stopping': 'CCAE excess stopping', 'ccae_er': 'CCAE net ER visits',
    'mdcr_stopping': 'MDCR excess stopping', 'mdcr_er': 'MDCR net ER visits',
}
KEY = ['fei', 'insp_date']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def keys(d, name):
    d = d.copy()
    d['fei'] = pd.to_numeric(d.fei, errors='raise').astype('int64')
    d['insp_date'] = pd.to_datetime(d.insp_date)
    assert not d[KEY].isna().any().any(), name
    return d


def inspections():
    d = keys(pd.read_csv(INSP), 'inspection keys')
    assert not d.duplicated(KEY).any()
    o = keys(pd.read_csv(OBS), 'observation keys')
    assert not o.duplicated(KEY+['obs_num']).any()
    for field, _ in FLAGS.values():
        norm = o[field].astype(str).str.lower()
        assert norm.isin(['true', 'false']).all(), field
        o[field] = norm.eq('true')
    grouped = o.groupby(KEY)
    counts = grouped.size().rename('n_observations').to_frame()
    for flag, (field, _) in FLAGS.items():
        counts[flag+'_count'] = grouped[field].sum()
        counts[flag] = counts[flag+'_count'].gt(0).astype(int)
    d = d.merge(counts.reset_index(), on=KEY, how='left', validate='one_to_one')
    assert d.n_observations.notna().all()
    ts = keys(pd.read_csv(TS).rename(columns={'snapshot_date': 'insp_date'}), 'timeseries')
    check = d.loc[d.keep].merge(ts, on=KEY, how='outer', validate='one_to_one', indicator=True)
    assert len(check) == int(d.keep.sum()) == 213
    assert check['_merge'].eq('both').all(), 'Retained-inspection feature coverage differs'
    for flag, share in [('data_integrity', 'data_integrity_llm_share'),
                        ('confirmed_contamination', 'contamination_llm_share'),
                        ('patient_risk', 'patient_risk_llm_share'),
                        ('investigation', 'investigation_llm_share')]:
        # The existing aggregation CSV rounds shares to four decimal places.
        assert np.allclose(check[flag+'_count']/check.n_observations, check[share], atol=5.1e-5, rtol=0)
        assert check[flag].eq(check[share].gt(0).astype(int)).all()
    d = d[d.keep & d.dqa_grade.eq('VAI')].copy()
    assert len(d) == 125 and d.fei.nunique() > 0
    d['quarter'] = d.insp_date.dt.year*4+d.insp_date.dt.quarter
    d['year'] = d.insp_date.dt.year+(d.insp_date.dt.dayofyear-1)/365.25
    return d


def build_samples(d):
    """Reconstruct FAERS counts independently; read existing claims outcomes."""
    samples, flow = {}, []
    mapping = pd.read_csv(MAP)
    linked = set(mapping.loc[mapping.n_fei_per_anda.eq(1), 'fei'].astype(int))
    for name, path in FAERS.items():
        q = pd.read_csv(path)
        assert not q.duplicated(['fei', 'ae_idx']).any()
        assert q.n_ae_serious.ge(0).all()
        lookup = q.set_index(['fei', 'ae_idx']).n_ae_serious
        s = d.copy()
        for side, offsets in [('pre', range(-4, 0)), ('post', range(1, 5)), ('at', [0])]:
            s[side] = [sum(lookup.get((r.fei, r.quarter+k), 0) for k in offsets)
                       for r in s.itertuples()]
        s['linked'] = s.fei.isin(linked)
        s['full_window'] = s.quarter.sub(4).ge(2015*4+1) & s.quarter.add(4).le(2026*4+1)
        s['has_baseline'] = s.pre.add(s['at']).ge(1)
        flow.append(dict(outcome=name, vai=125, linked=int(s.linked.sum()),
                         linked_full_window=int((s.linked & s.full_window).sum()),
                         eligible=int((s.linked & s.full_window & s.has_baseline).sum())))
        s = s[s.linked & s.full_window & s.has_baseline].copy()
        s['outcome'] = name
        samples[name] = s
        if name == 'faers_serious':
            old = keys(pd.read_parquet(PANEL), 'retained serious panel')
            z = s.merge(old, on=KEY, validate='one_to_one', suffixes=('', '_old'))
            assert len(z) == len(s)
            assert np.array_equal(z.pre, z[[f'n_ae_tm{k}' for k in range(1, 5)]].fillna(0).sum(axis=1))
            assert np.array_equal(z.post, z[[f'n_ae_tp{k}' for k in range(1, 5)]].fillna(0).sum(axis=1))
            assert z.n_vai.eq(1).all() and z.any_oai.eq(0).all()
    ms = keys(pd.read_parquet(MS), 'claims outcomes')
    assert not ms.duplicated(KEY).any()
    d = d.merge(ms, on=KEY, how='left', validate='one_to_one')
    for cohort in ['ccae', 'mdcr']:
        for target, measure, scale in [('stopping', 'ab_excess', 100), ('er', 'er_net', 1)]:
            name = cohort+'_'+target
            s = d.copy()
            adequate = s[f'ms_{cohort}_pre_n_sw'].ge(300) & s[f'ms_{cohort}_post_n_sw'].ge(300)
            observed = s[[f'ms_{cohort}_pre_{measure}', f'ms_{cohort}_post_{measure}']].notna().all(axis=1)
            flow.append(dict(outcome=name, vai=125, adequate_switches=int(adequate.sum()),
                             eligible=int((adequate & observed).sum())))
            s = s[adequate & observed].copy()
            s['pre'] = s[f'ms_{cohort}_pre_{measure}']*scale
            s['post'] = s[f'ms_{cohort}_post_{measure}']*scale
            s['outcome'] = name
            samples[name] = s
    return samples, pd.DataFrame(flow)


def support(d, flag):
    return dict(n=len(d), n_feis=d.fei.nunique(), n_present=int(d[flag].sum()),
                n_absent=int(d[flag].eq(0).sum()),
                feis_present=d.loc[d[flag].eq(1), 'fei'].nunique(),
                feis_absent=d.loc[d[flag].eq(0), 'fei'].nunique())


def model(d, flag, poisson):
    x = pd.DataFrame({'const': 1., 'flag': d[flag].astype(float),
                      'baseline': np.log1p(d.pre) if poisson else d.pre,
                      'year': d.year-d.year.mean()}, index=d.index)
    # Scaling changes neither flag coefficient nor predictions, but improves conditioning.
    sd = x.baseline.std()
    if not np.isfinite(sd) or sd <= 0:
        raise ValueError('Constant baseline covariate')
    x['baseline'] = (x.baseline-x.baseline.mean())/sd
    if np.linalg.matrix_rank(x) < x.shape[1]:
        raise ValueError('Rank-deficient model')
    estimator = sm.GLM(d.post, x, family=sm.families.Poisson()) if poisson else sm.OLS(d.post, x)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        fit = estimator.fit(cov_type='cluster', cov_kwds={'groups': d.fei, 'use_correction': True}, use_t=True)
    if any('separation' in str(w.message).lower() for w in ws):
        raise ValueError('Separation warning; finite contrast not reliable')
    if poisson and not fit.converged:
        raise ValueError('Poisson fit did not converge')
    if not np.isfinite(fit.params.flag) or not np.isfinite(fit.bse.flag) or fit.bse.flag <= 0:
        raise ValueError('Nonfinite/nonpositive coefficient uncertainty')
    return fit, x, [str(w.message) for w in ws]


def fit_one(d, flag, name, sample, binary=False):
    poisson = name.startswith('faers') and not binary
    r = dict(outcome=name, flag=flag, sample=sample, **support(d, flag),
             status='not_estimable', scale='post-report-count ratio' if poisson else
             ('percentage-point difference' if name.endswith('stopping') else 'ER visits per 1,000 switches'))
    if binary:
        r['scale'] = 'percentage-point difference in inspections with outcome increase'
    for k, minimum in [('n', 20), ('n_feis', 10), ('n_present', 5), ('n_absent', 5),
                       ('feis_present', 3), ('feis_absent', 3)]:
        if r[k] < minimum:
            r['reason'] = f'{k}={r[k]} below minimum {minimum}'
            return r
    if poisson and any(d.loc[d[flag].eq(g), 'post'].sum() == 0 for g in [0, 1]):
        r['reason'] = 'Zero post counts in a group; finite ratio not identified'
        return r
    try:
        fit, x, caught = model(d, flag, poisson)
        beta, se = float(fit.params.flag), float(fit.bse.flag)
        df = r['n_feis']-1
        lo, hi = beta-t.ppf(.975, df)*se, beta+t.ppf(.975, df)*se
        r.update(status='estimated', reason='', coefficient=beta, se=se,
                 estimate=float(np.exp(beta)) if poisson else beta,
                 ci_lo=float(np.exp(lo)) if poisson else lo, ci_hi=float(np.exp(hi)) if poisson else hi,
                 p=float(2*t.sf(abs(beta/se), df)), df=df,
                 condition_number=float(np.linalg.cond(x)), warnings=' | '.join(caught),
                 pearson_dispersion=float(fit.pearson_chi2/fit.df_resid) if poisson else np.nan)
        # Sensitivity to influential facilities; report every main fitted contrast.
        if sample in ['all_eligible', 'binary_rise_sensitivity']:
            omitted, failures = [], 0
            for fei in sorted(d.fei.unique()):
                dd = d.loc[d.fei.ne(fei)].copy()
                try:
                    f, _, _ = model(dd, flag, poisson)
                    omitted.append(float(f.params.flag))
                except (ValueError, np.linalg.LinAlgError, ZeroDivisionError):
                    failures += 1
            r.update(loo_failures=failures, loo_fits=len(omitted),
                     loo_beta_min=min(omitted) if omitted else np.nan,
                     loo_beta_max=max(omitted) if omitted else np.nan,
                     loo_same_sign=float(np.mean(np.sign(omitted)==np.sign(beta))) if omitted else np.nan)
    except (ValueError, np.linalg.LinAlgError, ZeroDivisionError) as e:
        r['reason'] = str(e)
    return r


def corrections(results):
    results = results.copy()
    for sample in results['sample'].unique():
        for family, outcomes, flags in [('all24', MAIN, list(FLAGS)),
                                        ('di4', MAIN, ['data_integrity']),
                                        ('other20', MAIN, [f for f in FLAGS if f != 'data_integrity']),
                                        ('mdcr12', ['mdcr_stopping', 'mdcr_er'], list(FLAGS))]:
            mask = results['sample'].eq(sample) & results.outcome.isin(outcomes) & results.flag.isin(flags)
            assert mask.sum() == len(outcomes)*len(flags)
            results.loc[mask, 'p_holm_'+family] = multipletests(results.loc[mask, 'p'].fillna(1), method='holm')[1]
    return results


def report(results, groups, flow):
    flow_table = ['| '+' | '.join(flow.columns)+' |', '| '+' | '.join(['---']*len(flow.columns))+' |']
    for row in flow.itertuples(index=False, name=None):
        flow_table.append('| '+' | '.join('' if pd.isna(x) else str(x) for x in row)+' |')
    lines = ['# Within-VAI flag/outcome associations', '',
             'Exploratory extension, 20 October 2026. All included inspections actually received VAI.', '',
             'Data integrity was chosen before running this extension. Other flags and all four main outcomes are retained, not selected by significance.', '',
             '**Finding:** the tested flag-defined groups do not show statistically supported outcome differences in the main models. Data-integrity estimates point toward higher FAERS reporting, but their intervals include no difference. This is insufficient evidence for a worse-outcome VAI subgroup, not evidence that such a subgroup cannot exist.', '',
             '## Eligibility', '', '\n'.join(flow_table), '',
             '`linked` and `linked_full_window` apply to FAERS; `adequate_switches` applies to claims and requires at least 300 switches in both windows. All exclusions are determined before fitting flag comparisons. CCAE has 33 eligible inspections; MDCR has 16 and does not meet the pre-recorded 20-inspection minimum for adjusted models.', '',
             '## Main data-integrity contrast: present versus absent', '',
             'FAERS estimates are baseline/year-adjusted post-report-count ratios; claims estimates are baseline/year-adjusted differences. All intervals use facility-clustered uncertainty.', '',
             '| Outcome | Inspections / facilities | Present / absent | Estimate (95% CI) | Raw p | Holm across 4 |',
             '| --- | ---: | ---: | --- | ---: | ---: |']
    main = results[results['sample'].eq('all_eligible') & results.outcome.isin(MAIN)]
    for r in main[main.flag.eq('data_integrity')].itertuples():
        val = f'{r.estimate:.3f} ({r.ci_lo:.3f}, {r.ci_hi:.3f})' if r.status == 'estimated' else 'Not estimable: '+r.reason
        lines.append(f'| {NAMES[r.outcome]} | {r.n} / {r.n_feis} | {r.n_present} / {r.n_absent} | {val} | {r.p:.4g} | {r.p_holm_di4:.4g} |')
    lines += ['', '## All main comparisons', '',
              '| Outcome | Flag | Estimate (95% CI) | Raw p | Holm across 24 | Status |',
              '| --- | --- | --- | ---: | ---: | --- |']
    for r in main.itertuples():
        val = f'{r.estimate:.3f} ({r.ci_lo:.3f}, {r.ci_hi:.3f})' if r.status == 'estimated' else ''
        pvalue = f'{r.p:.4g}' if np.isfinite(r.p) else 'Not estimated'
        status = r.status if r.status == 'estimated' else r.reason
        lines.append(f'| {NAMES[r.outcome]} | {FLAGS[r.flag][1]} | {val} | {pvalue} | {r.p_holm_all24:.4g} | {status} |')
    lines += ['', '## Raw data-integrity group summaries', '',
              'These are unadjusted inspection-level summaries. Large differences in raw report counts can reflect facility size or reporting propensity. The adjusted estimates above account for the corresponding baseline outcome and inspection year.', '',
              '| Outcome | Flag present | Inspections | Pre mean | Post mean | Inspections with increase |',
              '| --- | --- | ---: | ---: | ---: | ---: |']
    for r in groups[groups.flag.eq('data_integrity') & groups.outcome.isin(MAIN)].itertuples():
        lines.append(f'| {NAMES[r.outcome]} | {"Yes" if r.present else "No"} | {r.n} | {r.pre_mean:.2f} | {r.post_mean:.2f} | {100*r.fraction_increased:.1f}% |')
    lines += ['', '## Existing binary-rise endpoint: data-integrity sensitivity', '',
              'Added after the first main-model run to align with the manuscript\'s existing `post > pre` endpoint. These are adjusted percentage-point differences in the fraction of inspections with an increase, not patient risks.', '',
              '| Outcome | Difference (95% CI) | Raw p | Holm across 4 |',
              '| --- | --- | ---: | ---: |']
    binary = results[results['sample'].eq('binary_rise_sensitivity') & results.outcome.isin(MAIN)]
    for r in binary[binary.flag.eq('data_integrity')].itertuples():
        val = f'{r.estimate:.2f} ({r.ci_lo:.2f}, {r.ci_hi:.2f})' if r.status == 'estimated' else 'Not estimable: '+r.reason
        lines.append(f'| {NAMES[r.outcome]} | {val} | {r.p:.4g} | {r.p_holm_di4:.4g} |')
    lines += ['', '## Summary of all fitted tests', '']
    for sample in results['sample'].unique():
        rr = results[results['sample'].eq(sample) & results.outcome.isin(MAIN)]
        lines.append(f'- {sample}: {rr.status.eq("estimated").sum()} of 24 main-outcome contrasts estimated; '
                     f'{rr.p.lt(.05).sum()} raw p < 0.05; {rr.p_holm_all24.lt(.05).sum()} Holm-adjusted p < 0.05.')
    lines += ['', '## Sensitivity details and diagnostics', '']
    for r in results[results['sample'].eq('earliest_per_facility') & results.outcome.isin(MAIN) & results.flag.eq('data_integrity')].itertuples():
        if r.status == 'estimated':
            lines.append(f'- Data integrity, earliest inspection per facility, {NAMES[r.outcome]}: {r.estimate:.3f} ({r.ci_lo:.3f}, {r.ci_hi:.3f}); p={r.p:.4g}.')
    significant = results[results['sample'].eq('earliest_per_facility') & results.outcome.isin(MAIN) & results.p.lt(.05)]
    for r in significant.itertuples():
        lines.append(f'- Earliest-inspection sensitivity only: {FLAGS[r.flag][1]}, {NAMES[r.outcome]}, '
                     f'{r.estimate:.3f} ({r.ci_lo:.3f}, {r.ci_hi:.3f}); raw p={r.p:.4g}, Holm across 24 p={r.p_holm_all24:.4g}. This is not a replacement for the main estimate.')
    for r in main[main.flag.eq('data_integrity') & main.outcome.str.startswith('faers')].itertuples():
        lines.append(f'- {NAMES[r.outcome]} data-integrity model: Pearson dispersion {r.pearson_dispersion:.1f}; '
                     f'leave-one-facility-out log-coefficient range {r.loo_beta_min:.3f} to {r.loo_beta_max:.3f}, '
                     f'same sign in {int(r.loo_fits)} of {int(r.loo_fits)} fits.' if r.loo_same_sign == 1 else
                     f'- {NAMES[r.outcome]}: see leave-one-facility-out sign and dispersion diagnostics in the CSV.')
    lines += ['', '## Interpretation limits', '',
              '- Groups are defined by presence of a coded finding, not discovered natural clusters.',
              '- Covariate adjustment and clustered errors do not establish causality, correct for reporting propensity or supply an exposed-patient denominator.',
              '- Flags may concern operations unrelated to the products linked to FAERS or claims. MarketScan pre/post inspection measures are a distinct exploratory design from the manuscript\'s product-cell score analysis.',
              '- FAERS baseline eligibility is report-type specific, including the inspection quarter; the pre and post outcomes exclude that quarter.',
              '- Facilities can contribute inspections to both exposure groups. Intervals account for within-facility dependence; earliest-inspection results address repeated windows separately.',
              '- Small groups, wide intervals, excess count dispersion and leave-one-facility-out instability must be considered alongside p values.',
              '- No fitted test is redefined, dropped, or promoted from sensitivity to main because of its result.', '',
              '## Files and reproduction', '',
              '`association_results.csv`: every main/sensitivity coefficient, support check, correction and diagnostic. `group_summaries.csv`: raw pre/post means, medians, changes and increase fractions. `eligible_inspections.csv`: row-level analysis inputs, without narrative text. `input_manifest.json`: specification, source hashes and software versions. `association_forest.png`: all main comparisons.', '',
              '```sh', ".venv/bin/python 'Analysis/Text Analysis/vai_signal_validation/14_within_vai_associations.py'", '```', '',
              'The planned design is in `../../within_vai_specification.md`. Existing analysis outputs are not overwritten.']
    (OUT/'RESULTS.md').write_text('\n'.join(lines)+'\n')


def plot(results):
    os.environ.setdefault('MPLCONFIGDIR', '/private/tmp/483_matplotlib')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                         'axes.spines.top': False, 'axes.spines.right': False})
    fig, axes = plt.subplots(2, 2, figsize=(14, 8.5))
    y = np.arange(len(FLAGS))
    for ax, outcome in zip(axes.flat, MAIN):
        dd = results[results['sample'].eq('all_eligible') & results.outcome.eq(outcome)].set_index('flag')
        poisson = outcome.startswith('faers')
        ax.axvline(1 if poisson else 0, color='#9ba3ab', lw=1, ls='--')
        for i, flag in enumerate(FLAGS):
            r = dd.loc[flag]
            if r.status == 'estimated':
                color = '#24669a' if flag == 'data_integrity' else '#707b84'
                ax.errorbar(r.estimate, i, xerr=[[r.estimate-r.ci_lo], [r.ci_hi-r.estimate]],
                            fmt='o', color=color, capsize=3, ms=6)
            else:
                ax.text(.98, i, 'Insufficient group size', transform=ax.get_yaxis_transform(),
                        ha='right', va='center', color='#707b84', fontsize=9)
        if poisson:
            ax.set_xscale('log')
            ax.set_xlim(.45, 2.4)
            ax.set_xticks([.5, .75, 1, 1.5, 2], labels=['0.5', '0.75', '1', '1.5', '2'])
            ax.minorticks_off()
        ax.set(yticks=y, yticklabels=[v[1] for v in FLAGS.values()], ylim=(5.5, -.5))
        ax.grid(axis='x', alpha=.13)
        ax.set_title(f'{NAMES[outcome]}\n{int(dd.iloc[0].n)} VAI inspections; {int(dd.iloc[0].n_feis)} facilities',
                     loc='left', fontsize=11, fontweight='bold', pad=12)
        unit = 'Adjusted post-report-count ratio' if poisson else (
            'Adjusted excess-stopping difference (percentage points)' if outcome.endswith('stopping')
            else 'Adjusted net ER difference (visits per 1,000 switches)')
        ax.set_xlabel(unit, fontsize=9)
    fig.suptitle('Within-VAI flag/outcome comparisons', x=.015, ha='left', fontsize=15, fontweight='bold')
    fig.text(.015, .015, 'Presence versus absence of each flag; baseline/year adjustment; facility-clustered 95% intervals.\n'
             'Blue: data-integrity contrast selected before this run. All comparisons are exploratory; no causal or incidence interpretation.', fontsize=10)
    fig.subplots_adjust(left=.19, right=.98, top=.86, bottom=.14, hspace=.70, wspace=.65)
    fig.savefig(OUT/'association_forest.png', dpi=180, bbox_inches='tight')
    plt.close(fig)


def main():
    paths = [OBS, INSP, TS, MS, PANEL, MAP, *FAERS.values(), Path(__file__), HERE/'within_vai_specification.md']
    before = {str(p.relative_to(ROOT)): digest(p) for p in paths}
    d = inspections()
    samples, flow = build_samples(d)
    result, groups = [], []
    for name, full in samples.items():
        full = full.sort_values(KEY).reset_index(drop=True)
        for flag in FLAGS:
            for present, g in full.groupby(flag):
                change = g.post-g.pre
                groups.append(dict(outcome=name, flag=flag, present=int(present), n=len(g), n_feis=g.fei.nunique(),
                                   pre_mean=g.pre.mean(), post_mean=g.post.mean(), pre_median=g.pre.median(),
                                   post_median=g.post.median(), mean_change=change.mean(), median_change=change.median(),
                                   fraction_increased=change.gt(0).mean()))
            for label, sub in [('all_eligible', full),
                               ('earliest_per_facility', full.drop_duplicates('fei', keep='first'))]:
                result.append(fit_one(sub.copy(), flag, name, label))
            binary = full.copy()
            binary['post'] = 100*full.post.gt(full.pre).astype(float)
            if name.startswith('faers'):
                binary['pre'] = np.log1p(full.pre)
            result.append(fit_one(binary, flag, name, 'binary_rise_sensitivity', binary=True))
    results = pd.DataFrame(result)
    if 'p' not in results:
        results['p'] = np.nan
    results = corrections(results)
    OUT.mkdir(exist_ok=True, parents=True)
    results.to_csv(OUT/'association_results.csv', index=False)
    groups = pd.DataFrame(groups)
    groups.to_csv(OUT/'group_summaries.csv', index=False)
    flow.to_csv(OUT/'sample_flow.csv', index=False)
    columns = KEY+['outcome', 'pre', 'post', 'year', 'n_observations']+list(FLAGS)
    pd.concat([s[columns] for s in samples.values()]).to_csv(OUT/'eligible_inspections.csv', index=False)
    assert before == {str(p.relative_to(ROOT)): digest(p) for p in paths}, 'Source file changed during run'
    import scipy, statsmodels
    (OUT/'input_manifest.json').write_text(json.dumps(dict(inputs=before, versions={
        'numpy': np.__version__, 'pandas': pd.__version__, 'scipy': scipy.__version__,
        'statsmodels': statsmodels.__version__}, design='within_vai_specification.md',
        main_outcomes=MAIN, flags=list(FLAGS), total_planned_main_tests=24), indent=2)+'\n')
    report(results, groups, flow)
    plot(results)
    print(flow.to_string(index=False))
    print(results.loc[results['sample'].eq('all_eligible') & results.flag.eq('data_integrity'),
                      ['outcome', 'n', 'n_feis', 'n_present', 'n_absent', 'status', 'estimate', 'ci_lo', 'ci_hi', 'p', 'p_holm_di4']].to_string(index=False))
    print('Saved all results to', OUT.relative_to(ROOT))


if __name__ == '__main__':
    main()
