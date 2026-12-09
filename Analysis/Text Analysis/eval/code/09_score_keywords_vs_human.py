"""Post hoc paired keyword/model comparison on the existing 50 held-out rows.

Reuses the frozen lexical patterns from 05 and the primary, unassisted human
labels, matching and sample weights from 08. Does not call models or modify
earlier results. Run with python3 from any directory.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


baseline = load('keyword_baseline', '05_semantic_lift_vs_regex.py')
scoring = load('round2_scoring', '08_score_round2.py')
OUT = HERE.parent / 'results_and_notes'


def boolean(series):
    normalized = series.map(scoring.norm)
    assert normalized.isin(['true', 'false']).all(), 'Missing/invalid Boolean label'
    return normalized.eq('true').to_numpy()


def main():
    key = pd.read_csv(scoring.KEY_CSV)
    key.insp_date = pd.to_datetime(key.insp_date).dt.strftime('%Y-%m-%d')
    labels = scoring.read_labels(scoring.R2_OWN)
    assert labels.row_id.equals(key.row_id)
    assert labels[scoring.JOIN].equals(key[scoring.JOIN])
    labels = labels.merge(key[['row_id', 'source', 'stratum']], on='row_id', validate='one_to_one')
    labels = labels.loc[labels.source.eq('new')].reset_index(drop=True)
    assert len(labels) == 50
    obs = pd.read_csv(baseline.REDICA_OBS_CSV)
    models = {'Claude': pd.read_csv(scoring.CLAUDE), 'GPT': pd.read_csv(scoring.GPT)}
    for frame in [obs, *models.values()]:
        frame.insp_date = pd.to_datetime(frame.insp_date).dt.strftime('%Y-%m-%d')
        assert not frame[scoring.JOIN].isna().any().any()
        assert not frame.duplicated(scoring.JOIN).any()
    # Membership of every held-out key is checked before any scoring.
    paired = labels.merge(obs[scoring.JOIN + ['obs_text']], on=scoring.JOIN,
                          how='left', validate='one_to_one', indicator=True)
    assert paired._merge.eq('both').all()
    paired = paired.drop(columns='_merge')
    for name, model in models.items():
        cols = sorted({c for _, _, columns in baseline.COMPARISONS for c in columns})
        paired = paired.merge(model[scoring.JOIN + cols].rename(columns={c: name+'_'+c for c in cols}),
                              on=scoring.JOIN, how='left', validate='one_to_one', indicator=True)
        assert paired._merge.eq('both').all()
        paired = paired.drop(columns='_merge')
    weights, _, sizes, counts = scoring.post_strat_weights(
        models['Claude'], scoring.read_labels(scoring.R1), labels)
    weights = weights.to_numpy()
    assert np.isfinite(weights).all() and (weights > 0).all()
    rng = np.random.default_rng(20261020)
    # Ordinary paired observation bootstrap: exploratory intervals, not a
    # design-based survey variance estimate. Same resamples for every method.
    boot = rng.integers(0, 50, size=(10000, 50))
    rows, contrasts = [], []
    boolmap = {mc: hc for _, mc, hc, kind in scoring.FIELDS if kind == 'bool'}
    for concept, pattern, columns in baseline.COMPARISONS:
        human = np.logical_or.reduce([boolean(paired[boolmap[c]]) for c in columns])
        predictions = {'Keyword': paired.obs_text.fillna('').astype(str).map(
            lambda text: bool(baseline.COMPILED[pattern].search(text))).to_numpy()}
        for name in models:
            predictions[name] = np.logical_or.reduce([boolean(paired[name+'_'+c]) for c in columns])
        for name, pred in predictions.items():
            hit = pred == human
            tp, tn = int((pred & human).sum()), int((~pred & ~human).sum())
            fp, fn = int((pred & ~human).sum()), int((~pred & human).sum())
            lo, hi = scoring.wilson(int(hit.sum()), len(hit))
            rows.append(dict(concept=concept, method=name, n=50,
                             human_positive=int(human.sum()), agree=int(hit.sum()),
                             agreement=float(hit.mean()), ci_lo=lo, ci_hi=hi,
                             weighted_agreement=float(np.average(hit, weights=weights)),
                             tp=tp, tn=tn, fp=fp, fn=fn,
                             sensitivity=tp/(tp+fn) if tp+fn else np.nan,
                             specificity=tn/(tn+fp) if tn+fp else np.nan))
        keyword_hit = predictions['Keyword'] == human
        for name in models:
            model_hit = predictions[name] == human
            diff = model_hit.astype(float) - keyword_hit.astype(float)
            ci = np.quantile(diff[boot].mean(axis=1), [.025, .975])
            contrasts.append(dict(concept=concept, model=name, n=50,
                                  both_match=int((model_hit & keyword_hit).sum()),
                                  model_only_match=int((model_hit & ~keyword_hit).sum()),
                                  keyword_only_match=int((~model_hit & keyword_hit).sum()),
                                  neither_match=int((~model_hit & ~keyword_hit).sum()),
                                  difference=float(diff.mean()), ci_lo=float(ci[0]), ci_hi=float(ci[1]),
                                  weighted_difference=float(np.average(diff, weights=weights))))
    metrics, delta = pd.DataFrame(rows), pd.DataFrame(contrasts)
    # Reproduce the pre-existing held-out model/human results independently.
    retained = pd.read_csv(OUT/'round2_agreement_claude_vs_gpt.csv')
    for _, row in metrics.query("method != 'Keyword'").iterrows():
        if row.concept == 'Contamination (confirmed or risk)':
            continue
        cols = next(c for label, _, c in baseline.COMPARISONS if label == row.concept)
        field = cols[0].replace('_llm', '')
        name = {'Claude': 'claude_sonnet5', 'GPT': 'gpt5_mini'}[row.method]
        old = retained.loc[retained.field.eq(field) & retained.model.eq(name)].iloc[0]
        assert int(old.agree) == row.agree and int(old.n) == row.n
    metrics.to_csv(OUT/'round2_keyword_human_metrics.csv', index=False)
    delta.to_csv(OUT/'round2_keyword_human_paired.csv', index=False)
    sources = [Path(__file__), HERE/'05_semantic_lift_vs_regex.py', HERE/'08_score_round2.py',
               HERE/'human_eval_02_score.py', scoring.KEY_CSV, scoring.R2_OWN, scoring.R1,
               baseline.REDICA_OBS_CSV, scoring.CLAUDE, scoring.GPT,
               OUT/'round2_agreement_claude_vs_gpt.csv']
    manifest = dict(design='Post hoc, paired, primary human labels; 50 new rows only; no rule tuning',
                    comparisons='Five individual binary concepts plus confirmed-or-risk contamination union; not all 11 fields',
                    intervals='Wilson per-method; 10,000 paired observation bootstrap resamples for unweighted differences',
                    seed=20261020, weighting='Existing exclusive strata; 1,017-row non-development pool',
                    strata={str(s):dict(pool=int(sizes[s]), sample=int(counts[s])) for s in sizes.index},
                    inputs={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources})
    (OUT/'round2_keyword_human_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(metrics.pivot(index='concept', columns='method', values='agreement').to_string())
    print(delta.to_string(index=False))


if __name__ == '__main__':
    main()
