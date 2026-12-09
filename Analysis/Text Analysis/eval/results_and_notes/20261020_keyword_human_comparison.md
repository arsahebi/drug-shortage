# Post hoc keyword comparison against the human reference

The fixed lexical rules in `05_semantic_lift_vs_regex.py` and retained Claude Sonnet 5/GPT-5-mini v2 outputs were evaluated against the primary unassisted human labels for the same 50 new round-2 observations. The 20 hidden repeats and AI-assisted workbook were excluded. No patterns, model outputs or labels were changed. This is an exploratory addition to the original validation, not a new independent validation set.

| Target | Human-positive count | Keyword agreement | Claude agreement | GPT-5-mini agreement |
| --- | ---: | ---: | ---: | ---: |
| Confirmed contamination | 3 | 62% | 92% | 92% |
| Confirmed or risk contamination | 15 | 74% | 86% | 68% |
| Patient risk | 2 | 78% | 78% | 70% |
| Data integrity | 11 | 78% | 84% | 90% |
| Investigation | 14 | 92% | 86% | 84% |
| Repeat finding | 1 | 96% | 98% | 98% |

Models do not uniformly improve agreement. The contamination vocabulary rule differs in scope from a confirmed-event label. For each model separately, there were 15 confirmed-contamination cases where the model alone matched the annotator, and none where keywords alone matched. The two models did not necessarily assign identical labels to the same cases. Investigation favors keywords. Sparse positive reference labels limit interpretation, especially for repeat finding, patient risk and confirmed contamination. No aggregate score is calculated because the contamination targets overlap and the five categorical fields lack keyword counterparts.

`round2_keyword_human_metrics.csv` retains exact confusion counts, Wilson agreement intervals, sensitivity, specificity and post-stratified agreement. `round2_keyword_human_paired.csv` retains both/only/neither match counts, paired model-minus-keyword differences, 10,000-resample observation-bootstrap intervals and weighted differences. Intervals are exploratory, pointwise and not adjusted for multiplicity. Weighted sensitivities reuse the original exclusive sampling strata, targeting the 1,017 non-development observations; the bootstrap is not a design-based sampling variance estimate.

Reproduce from the project root:

```sh
python3 'Analysis/Text Analysis/eval/code/09_score_keywords_vs_human.py'
```

The script validates one-to-one joins, valid Boolean labels, the 50-row denominator and exact reproduction of the existing per-field model/human match counts. `round2_keyword_human_manifest.json` records input hashes, sample strata, bootstrap seed and scope. Regenerate manuscript tables by importing `generate_manuscript_tables` from `Paper/Text Analysis` and calling `keyword_human()`, or run the full existing table builder. Main Results contains a short reliability paragraph; Supplementary Tables S22-S23 contain the new comparison. The pre-existing full-corpus comparison remains in S20.
