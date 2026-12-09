"""Derive the missing severity recoding from retained outputs; no model calls."""
from pathlib import Path

import pandas as pd


HERE = Path(__file__).resolve().parent
TEXT = HERE.parents[1] / 'Analysis/Text Analysis'
SEVERITY_SOURCES = (
    TEXT / 'step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2.csv',
    TEXT / 'step01_redica_483_obs_llm_signals_openai_v2.csv',
)


def two_group_severity_agreement() -> dict:
    """Critical/Major versus Moderate/Minor; match observations before scoring."""
    keys = ['fei', 'insp_date', 'obs_num']
    columns = keys + ['severity_tier']
    frames = [pd.read_csv(path, usecols=columns) for path in SEVERITY_SOURCES]
    for frame in frames:
        assert not frame[keys].isna().any().any(), 'Missing observation key'
        assert not frame.duplicated(keys).any(), 'Nonunique observation key'
        assert frame.severity_tier.isin(['Critical', 'Major', 'Moderate', 'Minor']).all(), \
            'Missing or unrecognized severity tier'
    paired = frames[0].merge(frames[1], on=keys, how='outer',
                             suffixes=('_claude', '_gpt'), indicator=True,
                             validate='one_to_one')
    assert paired['_merge'].eq('both').all(), 'Unmatched provider observation'
    assert len(paired) == 1067, 'Unexpected full-corpus denominator'
    a = paired.severity_tier_claude.isin(['Critical', 'Major'])
    b = paired.severity_tier_gpt.isin(['Critical', 'Major'])
    n = len(paired)
    agree = int(a.eq(b).sum())
    observed = agree / n
    chance = float(a.mean()*b.mean() + (1-a.mean())*(1-b.mean()))
    return {
        'field': 'severity_tier_critmajor',
        'definition': 'Critical or Major versus Moderate or Minor',
        'n': n, 'agree': agree, 'agreement': observed,
        'kappa': (observed-chance)/(1-chance),
        'counts': {
            'both_critical_or_major': int((a & b).sum()),
            'claude_critical_or_major_only': int((a & ~b).sum()),
            'gpt_critical_or_major_only': int((~a & b).sum()),
            'both_moderate_or_minor': int((~a & ~b).sum()),
        },
    }
