"""Explore flag intensity within VAI; see within_vai_burden_specification.md."""
from __future__ import annotations

import hashlib
import importlib.util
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
spec = importlib.util.spec_from_file_location('within_vai', HERE/'14_within_vai_associations.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
OUT = base.OLD/'20261020_within_vai_burden'
OLD_RESULTS = base.OUT/'association_results.csv'


def fit(d, flag, outcome, adjustment):
    r = dict(outcome=outcome, flag=flag, adjustment=adjustment,
             **base.support(d, flag), status='not_estimable', reason='',
             scale='count ratio per 10 percentage points' if outcome.startswith('faers') else
             'outcome difference per 10 percentage points')
    shares = d[flag+'_count']/d.n_observations
    r.update(share_mean=float(shares.mean()), share_min=float(shares.min()), share_max=float(shares.max()),
             unique_positive_shares=int(shares[shares.gt(0)].nunique()))
    for name, minimum in [('n', 20), ('n_feis', 10), ('n_present', 5), ('n_absent', 5),
                          ('feis_present', 3), ('feis_absent', 3), ('unique_positive_shares', 3)]:
        if r[name] < minimum:
            r['reason'] = f'{name}={r[name]} below minimum {minimum}'
            return r
    poisson = outcome.startswith('faers')
    x = pd.DataFrame({'const': 1., 'burden': shares/.1,
                      'baseline': np.log1p(d.pre) if poisson else d.pre,
                      'year': d.year-d.year.mean()}, index=d.index)
    if adjustment == 'plus_length':
        x['length'] = np.log1p(d.n_observations)
    for col in ['baseline']+(['length'] if 'length' in x else []):
        sd = x[col].std()
        if not np.isfinite(sd) or sd <= 0:
            r['reason'] = f'Constant {col}'
            return r
        x[col] = (x[col]-x[col].mean())/sd
    if np.linalg.matrix_rank(x) < x.shape[1]:
        r['reason'] = 'Rank-deficient design'
        return r
    try:
        estimator = sm.GLM(d.post, x, family=sm.families.Poisson()) if poisson else sm.OLS(d.post, x)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            model = estimator.fit(cov_type='cluster', cov_kwds={'groups': d.fei, 'use_correction': True}, use_t=True)
        if any('separation' in str(w.message).lower() for w in caught):
            raise ValueError('Separation warning')
        if poisson and not model.converged:
            raise ValueError('Nonconvergence')
        beta, se = float(model.params.burden), float(model.bse.burden)
        if not np.isfinite(beta) or not np.isfinite(se) or se <= 0:
            raise ValueError('Invalid coefficient or uncertainty')
        df = r['n_feis']-1
        lo, hi = beta-t.ppf(.975, df)*se, beta+t.ppf(.975, df)*se
        r.update(status='estimated', coefficient=beta, se=se, df=df,
                 estimate=float(np.exp(beta)) if poisson else beta,
                 ci_lo=float(np.exp(lo)) if poisson else lo, ci_hi=float(np.exp(hi)) if poisson else hi,
                 p=float(2*t.sf(abs(beta/se), df)), condition_number=float(np.linalg.cond(x)),
                 dispersion=float(model.pearson_chi2/model.df_resid) if poisson else np.nan,
                 warnings=' | '.join(str(w.message) for w in caught))
    except (ValueError, np.linalg.LinAlgError, ZeroDivisionError) as e:
        r['reason'] = str(e)
    return r


def adjust(d, old):
    for adjustment in ['baseline_year', 'plus_length']:
        for outcomes, suffix in [(base.MAIN, '24'), (['mdcr_stopping', 'mdcr_er'], 'mdcr12')]:
            mask = d.adjustment.eq(adjustment) & d.outcome.isin(outcomes)
            assert mask.sum() == 6*len(outcomes)
            d.loc[mask, 'p_holm_'+suffix] = multipletests(d.loc[mask, 'p'].fillna(1), method='holm')[1]
    main = d.adjustment.eq('baseline_year') & d.outcome.isin(base.MAIN)
    previous = old[old['sample'].eq('all_eligible') & old.outcome.isin(base.MAIN)]
    assert len(previous) == 24 and main.sum() == 24
    together = np.r_[previous.p.fillna(1).to_numpy(), d.loc[main, 'p'].fillna(1).to_numpy()]
    d.loc[main, 'p_holm_presence_and_burden48'] = multipletests(together, method='holm')[1][24:]
    focal = main & d.flag.eq('data_integrity')
    previous_di = previous[previous.flag.eq('data_integrity')]
    together = np.r_[previous_di.p.fillna(1).to_numpy(), d.loc[focal, 'p'].fillna(1).to_numpy()]
    d.loc[focal, 'p_holm_di8'] = multipletests(together, method='holm')[1][4:]
    return d


def report(d):
    main = d[d.adjustment.eq('baseline_year') & d.outcome.isin(base.MAIN)]
    lines = ['# Within-VAI flag-burden associations', '',
             'Exploratory extension recorded before fitting these models, after seeing the presence/absence results.', '',
             'Burden is the fraction of an inspection\'s observations carrying a flag. Estimates are per 10-percentage-point increase in burden. This tests graded associations, not two natural VAI clusters.', '',
             'FAERS estimates are adjusted post-report-count ratios; CCAE stopping estimates are percentage-point differences; CCAE ER estimates are differences in visits per 1,000 switches. All models adjust for the corresponding baseline outcome and year, with facility-clustered Student-t intervals.', '',
             '| Outcome | Flag | Inspections / facilities | Estimate (95% CI) | Raw p | Holm, 24 new | Holm, 48 including presence |',
             '| --- | --- | ---: | --- | ---: | ---: | ---: |']
    for r in main.itertuples():
        val = f'{r.estimate:.3f} ({r.ci_lo:.3f}, {r.ci_hi:.3f})' if r.status == 'estimated' else r.reason
        p = f'{r.p:.4g}' if np.isfinite(r.p) else 'Not estimated'
        lines.append(f'| {base.NAMES[r.outcome]} | {base.FLAGS[r.flag][1]} | {r.n} / {r.n_feis} | {val} | {p} | {r.p_holm_24:.4g} | {r.p_holm_presence_and_burden48:.4g} |')
    lines += ['', '## Focal data-integrity comparison and length sensitivity', '',
              '| Outcome | Main estimate (95% CI) | Main raw p | Holm, 8 data-integrity tests | With length adjustment (95% CI) |',
              '| --- | --- | ---: | ---: | --- |']
    for r in main[main.flag.eq('data_integrity')].itertuples():
        s = d[d.outcome.eq(r.outcome) & d.flag.eq('data_integrity') & d.adjustment.eq('plus_length')].iloc[0]
        val = f'{s.estimate:.3f} ({s.ci_lo:.3f}, {s.ci_hi:.3f})' if s.status == 'estimated' else s.reason
        lines.append(f'| {base.NAMES[r.outcome]} | {r.estimate:.3f} ({r.ci_lo:.3f}, {r.ci_hi:.3f}) | {r.p:.4g} | {r.p_holm_di8:.4g} | {val} |')
    lines += ['', '## Nominal associations and influence diagnostics', '',
              'Nominal means raw p < 0.05 before correcting for the analyses tried. It is not independent confirmation.', '']
    for r in main[main.p.lt(.05)].itertuples():
        lines.append(f'- {base.FLAGS[r.flag][1]}, {base.NAMES[r.outcome]}: estimate {r.estimate:.4f} '
                     f'(95% CI {r.ci_lo:.4f}, {r.ci_hi:.4f}) per 10-percentage-point higher share; '
                     f'raw p={r.p:.4g}, Holm across 24 new tests={r.p_holm_24:.4g}, '
                     f'Holm across 48 presence/burden tests={r.p_holm_presence_and_burden48:.4g}.')
    for r in main[main.flag.eq('data_integrity')].itertuples():
        lines.append(f'- Data integrity, {base.NAMES[r.outcome]}: leave-one-facility-out coefficient range '
                     f'{r.loo_beta_min:.4f} to {r.loo_beta_max:.4f}; same sign in '
                     f'{100*r.loo_same_sign:.1f}% of {int(r.loo_fits)} estimable omissions '
                     f'({int(r.loo_failures)} failures). Coefficients are log ratios for FAERS, original outcome units for claims.')
    lines += ['', '## Complete test-family summary', '']
    for adjustment in ['baseline_year', 'plus_length']:
        s = d[d.adjustment.eq(adjustment) & d.outcome.isin(base.MAIN)]
        lines.append(f'- {adjustment}: {s.status.eq("estimated").sum()} of 24 contrasts estimable; '
                     f'{s.p.lt(.05).sum()} raw p < 0.05; {s.p_holm_24.lt(.05).sum()} Holm-adjusted p < 0.05.')
    significant = main[main.p_holm_presence_and_burden48.lt(.05)]
    lines += ['', '**Conclusion:** '+('No burden association survives correction across presence and burden tests.' if significant.empty else
                                    'Some burden associations survive correction across presence and burden tests; inspect all effect estimates and sensitivities before interpretation.'), '',
              '## Limits and provenance', '',
              '- This is a further exploratory use of the same sample, not independent validation. All planned tests, small-group exclusions, null and reversed effects are retained.',
              '- A linear log-mean/count or linear claims relationship is assumed; six burden variables are fitted separately. Outcome- or cutoff-search is not performed.',
              '- FAERS has no exposed-patient denominator. Claims links and facility-level aggregation do not identify the medication batch received by a patient.',
              '- MDCR has only 16 eligible VAI inspections and remains below the previously recorded fitting minimum.',
              '- The complete models, including additional length adjustment, are in `association_results.csv`. Input hashes and software versions are in `input_manifest.json`.', '',
              '```sh', ".venv/bin/python 'Analysis/Text Analysis/vai_signal_validation/15_within_vai_burden_associations.py'", '```']
    (OUT/'RESULTS.md').write_text('\n'.join(lines)+'\n')


def plot(results, samples):
    """Display the focal association with pointwise and multiplicity caveats."""
    os.environ.setdefault('MPLCONFIGDIR', '/private/tmp/483_matplotlib')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    for ax, outcome in zip(axes, ['faers_serious', 'faers_defect']):
        rows = results[results.flag.eq('data_integrity') & results.outcome.eq(outcome)]
        r = rows[rows.adjustment.eq('baseline_year')].iloc[0]
        s = rows[rows.adjustment.eq('plus_length')].iloc[0]
        observed = samples[outcome].data_integrity_count/samples[outcome].n_observations
        share = np.linspace(0, observed.max(), 150)
        units = share/.1
        critical = t.ppf(.975, r.df)
        ax.fill_between(100*share, np.exp((r.coefficient-critical*r.se)*units),
                        np.exp((r.coefficient+critical*r.se)*units), color='#24669a', alpha=.17)
        ax.plot(100*share, np.exp(r.coefficient*units), color='#24669a', lw=2,
                label='Baseline + year adjustment')
        ax.plot(100*share, np.exp(s.coefficient*units), color='#707b84', ls='--', lw=1.5,
                label='Also adjust observation count')
        ax.axhline(1, color='#9ba3ab', ls=':', lw=1)
        ax.plot(100*observed, np.full(len(observed), .025), '|', color='#707b84', alpha=.4,
                transform=ax.get_xaxis_transform(), markersize=7)
        ax.set(xlabel='Observations flagged for data integrity (%)',
               ylabel='Adjusted report-count ratio versus 0% flagged', xlim=(0, 100*observed.max()))
        ax.set_title(f'{base.NAMES[outcome]}\n{int(r.n)} VAI inspections; {int(r.n_feis)} facilities', loc='left', fontsize=11)
        ax.text(.04, .95, f'Per 10 points: {r.estimate:.3f} ({r.ci_lo:.3f}, {r.ci_hi:.3f})\n'
                f'Raw p={r.p:.3f}; Holm (8 focal tests)={r.p_holm_di8:.3f}',
                transform=ax.transAxes, va='top', fontsize=9,
                bbox=dict(facecolor='white', edgecolor='none', alpha=.85))
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(alpha=.13)
    axes[0].legend(frameon=False, fontsize=8, loc='lower right')
    fig.suptitle('Exploratory data-integrity burden within VAI', x=.015, ha='left', fontsize=14, fontweight='bold')
    fig.text(.015, .015, 'Shading: pointwise 95% intervals, not multiplicity-adjusted. Rug marks show observed shares.\n'
             'Curves assume a linear log-count relationship. No association survives the planned multiple-comparison corrections.', fontsize=9)
    fig.subplots_adjust(left=.08, right=.98, top=.79, bottom=.21, wspace=.32)
    fig.savefig(OUT/'data_integrity_burden.png', dpi=180, bbox_inches='tight')
    plt.close(fig)


def main():
    paths = [base.OBS, base.INSP, base.TS, base.MS, base.PANEL, base.MAP, *base.FAERS.values(),
             HERE/'14_within_vai_associations.py', HERE/'within_vai_specification.md',
             Path(__file__), HERE/'within_vai_burden_specification.md', OLD_RESULTS]
    before = {str(p.relative_to(base.ROOT)): base.digest(p) for p in paths}
    old = pd.read_csv(OLD_RESULTS)
    samples, flow = base.build_samples(base.inspections())
    rows = []
    for outcome, d in samples.items():
        for flag in base.FLAGS:
            for adjustment in ['baseline_year', 'plus_length']:
                rows.append(fit(d.copy(), flag, outcome, adjustment))
    results = adjust(pd.DataFrame(rows), old)
    # Inspect influence for all four focal contrasts, not only a small-p outcome.
    focal = results.adjustment.eq('baseline_year') & results.outcome.isin(base.MAIN) & results.flag.eq('data_integrity')
    for idx, row in results.loc[focal].iterrows():
        d = samples[row.outcome]
        omitted = []
        for fei in sorted(d.fei.unique()):
            r = fit(d.loc[d.fei.ne(fei)].copy(), 'data_integrity', row.outcome, 'baseline_year')
            if r['status'] == 'estimated':
                omitted.append(r['coefficient'])
        results.loc[idx, ['loo_fits', 'loo_failures', 'loo_beta_min', 'loo_beta_max', 'loo_same_sign']] = [
            len(omitted), d.fei.nunique()-len(omitted), min(omitted) if omitted else np.nan,
            max(omitted) if omitted else np.nan,
            float(np.mean(np.sign(omitted)==np.sign(row.coefficient))) if omitted else np.nan]
    OUT.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUT/'association_results.csv', index=False)
    flow.to_csv(OUT/'sample_flow.csv', index=False)
    columns = base.KEY+['pre', 'post', 'year', 'n_observations']
    frames = []
    for outcome, d in samples.items():
        s = d[columns].copy()
        s['outcome'] = outcome
        for flag in base.FLAGS:
            s[flag+'_share'] = d[flag+'_count']/d.n_observations
        frames.append(s)
    pd.concat(frames).to_csv(OUT/'eligible_inspections.csv', index=False)
    assert before == {str(p.relative_to(base.ROOT)): base.digest(p) for p in paths}
    import scipy, statsmodels
    (OUT/'input_manifest.json').write_text(json.dumps(dict(inputs=before, versions={
        'numpy': np.__version__, 'pandas': pd.__version__, 'scipy': scipy.__version__,
        'statsmodels': statsmodels.__version__}, scope='exploratory flag burden; six flags; four main outcomes',
        correction_families={'new_main': 24, 'presence_plus_burden': 48, 'focal_data_integrity': 8}), indent=2)+'\n')
    report(results)
    plot(results, samples)
    print(results[results.adjustment.eq('baseline_year') & results.outcome.isin(base.MAIN)]
          [['outcome', 'flag', 'n', 'status', 'estimate', 'ci_lo', 'ci_hi', 'p', 'p_holm_presence_and_burden48']].to_string(index=False))
    print('Saved:', OUT.relative_to(base.ROOT))


if __name__ == '__main__':
    main()
