# Publication assessment after the pipeline audit

21 October 2026. This is an assessment of evidence and fit, not an acceptance
probability. The main Discussion was subsequently revised around usefulness and literature; the assessment below still describes the evidence, with current-data priorities appended.

**Judgment:** this is a potentially publishable regulatory-measurement study,
but I would not yet call it a strong, submission-ready npj Digital Medicine
Article. The product-defect result is a useful exploratory example. A higher
SVM AUC does not close the annotation, external-validation or novelty gaps.

## Comparators

| Study | Contribution and evidence | Implication for this manuscript |
|---|---|---|
| Pazhayattil, Ingram and Sayeed, 2020 | Describes FDA inspection/citation trends using 2014–2018 annual totals and CFR subparts, with domestic/foreign summaries. It also recognizes that classifications depend on evidence beyond the 483. | Our observation-level coding, held-out evaluation and within-classification profiles extend the descriptive resolution. We have not yet quantified incremental value over citation-only predictors. [Primary paper](https://doi.org/10.1007/s43441-019-00015-3). |
| Li and colleagues, 2026, npj Digital Medicine | Validates regulatory extraction using existing and newly annotated device summaries and adverse-event reports, a team including regulatory experts, dual-annotated subsets, keyword comparisons and several applications. Its safety-risk application is explicitly exploratory. | This is a direct precedent for a measurement-first regulatory paper. Our single-reader validation and narrower corpus provide weaker independent support. Similar aggregate agreement percentages do not establish equivalent evidence. [Primary paper](https://www.nature.com/articles/s41746-026-02353-7). |
| Hein and colleagues, 2025, npj Digital Medicine | Combines task specification and iterative error analysis with large institutional validation and portability checks in public breast/prostate datasets. Its reference standard also has limitations; it does not claim exhaustive static held-out validation of every field. | Clear definitions and error analysis can be contributions, but the larger validation and portability evidence set a demanding comparison. Our exact-match agreement is not directly comparable with its task-specific F1 scores. [Primary paper](https://www.nature.com/articles/s41746-025-01686-z). |

The journal covers innovative AI/informatics and regulation, but its stated
scope is cautious about routine applications of existing tools, purely
observational studies and small preliminary work. That creates an editorial
risk if this is framed merely as applying a language model to another
document type. The direct regulatory precedent does not guarantee that a
second, narrower study will clear that bar. [Journal scope](https://www.nature.com/npjdigitalmed/aims).

## What is supported now

- A specified coding instrument can convert licensed Form 483 observation
  text into reproducible, inspection-level measurements, with field-specific
  agreement and clear limits on inferred labels.
- A final FDA category does not uniquely identify the coded severity or
  data-integrity profile within this corpus. This is useful descriptive
  information and does not imply regulatory error.
- Product-system features show exploratory discrimination of product-defect
  reporting increases. All four algorithms show the pattern on the same
  86-inspection sample. SVM has the highest observed median AUC, 0.702;
  RF yields 0.628. The corresponding three-category FDA AUCs are 0.492
  and 0.469. These are split-resampling results, not external validation.
- The absence of robust general-serious-report, claims or laboratory
  corroboration is scientifically interpretable. A paper need not produce
  a positive result for every outcome to be publishable.

## What is not established

- An independently adjudicated ground truth for all fields or a second-reader
  interrater benchmark. One annotator's repeated labels cannot supply this.
- A validated prediction system, a manufacturing-caused patient-harm effect,
  or a confirmed high-risk VAI subgroup.
- Out-of-sample model superiority after accounting for the earlier choice
  of outcome, text restriction and comparison strategy. Choosing SVM as the
  sole headline after seeing the table would not repair this design gap.
- Incremental predictive or descriptive value over the readily available
  regulatory citations themselves. The existing comparator is the final
  inspection classification, which answers a different regulatory question.

## Highest-value work before a journal submission

1. Add an independent second reader and adjudication under frozen rules,
   preferably including new inspections/facilities. Prioritize the severity
   boundary and positive cases of sparse flags. Report detection/error
   metrics alongside exact agreement.
2. Freeze the FAERS outcome, product-system restriction, model-selection
   procedure, linkage rules and evaluation population before testing new
   inspections. If internal model selection is needed, separate selection
   from evaluation; repeated CV of a selected analysis is not a substitute
   for an untouched evaluation set.
3. Add a citation-only benchmark to directly test what case-specific
   narrative coding contributes. This would strengthen the distinction
   from the citation-count predecessor more than simply testing more
   algorithms.
4. Complete the permitted reproducibility package: prompt/run identity,
   provider snapshot settings, codebook, usable label examples, environment
   versions, fold assignments and source manifests. Resolve sharing terms
   and remaining author/ethics declarations.

For the current advisor draft, retain the measurement-first contribution,
the descriptive grade comparison and one clearly labeled exploratory
product-defect application. The audited numbers are suitable for that
discussion. Treat npj Digital Medicine as an ambitious target that needs
these additions, rather than an assured destination or a reason to enlarge
the outcome claims.

## Update under current resource constraints

Additional inspection text and an independent second reviewer are currently unavailable. These constraints do not prevent a stronger paper: a focused citation comparison where linkage is defensible, feature-ablation tests on the existing fixed cohort, existing-label disagreement analysis, and internal model-selection checks can be completed with retained data. They answer different questions and should not be presented as substitutes for external validation or independent annotation.

SVM is now the common Figure 5 illustration across all three outcomes. Selection after inspecting the four-model results is disclosed, and all four remain in Table 1. The observed 0.702 is therefore an exploratory displayed estimate. The full citation-download diagnostic found exact FEI/date candidate coverage for only 41 of the 86 outcome inspections; missing rows must not be coded as zero citations. Before a citation-only model, verify date/program alignment and compare all predictor sets on the same covered cohort. See `20261021_discussion_and_current_data_priorities.md` for specific feasible steps.
