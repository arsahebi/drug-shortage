# Discussion argument and improvements with current data

21 October 2026. Additional inspection text and an independent second reviewer are unavailable at present.

## What was changed now

- Figure 5 uses SVM throughout, including the three-category FDA comparator, serious reporting, all-system product-defect reporting and product-system product-defect reporting. It does not mix algorithms across rows. The figure was chosen after the four-model comparison; that selection is now explicit in Results, Methods, the table notes and the complete supplement.
- The abstract and Results use the corresponding SVM estimates: product-system text AUC 0.702 (partition interval 0.635–0.774), FDA AUC 0.492 (0.432–0.549), and paired all-system text AUC 0.502. These are existing audited results, not new fits. The four-model table retains all results.
- Rewrote the Discussion to explain the measurement need, contribution beyond citation categories, usefulness within FDA classifications, implications of field-specific reliability, exploratory outcome relevance, and research applications before consolidating the limitations. It avoids repeating the Results statistics.
- Added verified citations to Hein et al. (2025), on task definitions and error review, and FDA's quality-metrics page, on the need for manufacturing-performance information. Advisor supplementary placeholders and the complete retained version remain in place.

## The Discussion's argument

1. Manufacturing-quality research needs information about specific failures, alongside regulatory action categories.
2. Standardized citations identify the regulatory requirement; narratives add the documented conditions and explicit recurrence. Coding permits systematic comparisons of that evidence.
3. Inspections sharing VAI can therefore be studied as different profiles of findings. The purpose is to describe those differences, while respecting that FDA's regulatory decision uses additional evidence.
4. Reliability determines which coded concepts are suitable for a particular research use. Supporting text, clear definitions and error review matter as much as aggregate agreement.
5. The exploratory product-defect result motivates studying alignment between manufacturing content and outcome definitions. It does not establish patient-harm prediction.
6. The immediate value is making inspection evidence usable for retrospective research and expert review. Operational benefits and broader validity still require evaluation.

## Feasible next analyses, using only retained data

| Priority | Work | What it answers | Practical limit/status |
|---|---|---|---|
| 1 | Compare citation-only predictors, citation plus LLM-derived signals, and FDA classification on a common citation-covered sample. Use predefined CFR/subpart counts without choosing categories using all outcome labels. | Does narrative coding add measurable information beyond the public regulatory citations? | Coverage diagnostic completed; benchmark not fitted. Exact FEI/date candidate records exist for 41/86 outcome inspections, so first reconcile dates/programs and document exclusions. Keep missing records missing. A selected 41-inspection analysis cannot be generalized to all 86. |
| 2 | Grouped feature ablation on the fixed 86-inspection cohort: remove severity, inferred causes or factual flags as predefined groups while retaining the original outcome/filter. | Does the observed signal depend on less reliable judgments, or persist in more directly documented findings? | Feasible without new text or labels. Keep every predefined comparison visible; a favorable ablation is exploratory and must not silently replace the original result. |
| 3 | Select among the four existing fixed algorithms inside inner facility-grouped folds and evaluate only in outer facility-grouped folds. Keep the outcome/filter fixed. | How much does selecting the displayed algorithm affect internal discrimination? | Feasible. This separates algorithm selection from evaluation but cannot undo the earlier outcome/filter selection or create independent external validation. |
| 4 | Review existing held-out disagreements and retained quotes; summarize positive-case errors, severity-boundary errors and ambiguous task definitions. | Which coding mistakes matter for interpreting inspection profiles? | Existing labels permit error analysis, not a new independent reference standard. Preserve the original labels, prompts and held-out metrics; do not revise them using these cases and call the result newly held out. |
| 5 | Preserve exact software versions, source hashes, fold membership and all comparisons alongside the codebook and provider configurations. | Can another researcher reconstruct the measurement and evaluation? | Much is already saved in the audit. Historical missing run-level outputs or provider/prompt manifests cannot be reconstructed by inventing metadata. |

The first three analyses should be specified before fitting, including feature groups, cohort rules, algorithms and interpretation. They can improve novelty and internal robustness without increasing the number of documents. None requires new LLM calls. None supplies independent human agreement or new-inspection validation.

## Citation-coverage diagnostic

`Analysis/Text Analysis/eval/audits/20261021/check_public_citation_coverage.py` scanned all 280,705 rows of the complete local FDA citation download, rather than only the project-FEI-filtered derivative. It matched on facility identifier and exact inspection end/Form 483 date, with no tolerance or invented zero-citation rows.

| Population | Inspections | Exact-date candidates |
|---|---:|---:|
| Complete text corpus | 246 | 101 |
| Drug-quality eligible | 213 | 88 |
| Known classification | 160 | 82 |
| Product-defect model panel | 86 | 41 |

Candidate coverage is a linkage diagnostic. It does not certify equivalent program coverage or complete citation capture. The JSON retains source hashes and the coverage CSV retains all corpus inspection keys. The primary manuscript is not expanded with these preliminary diagnostic counts.

## Verified literature supporting the revision

- [FDA, Quality Metrics for Drug Manufacturing](https://www.fda.gov/drugs/pharmaceutical-quality-resources/quality-metrics-drug-manufacturing): distinguishes minimum CGMP compliance from sustainable manufacturing performance and describes research/policy relevance of quality metrics. Our text profiles are not presented as QMM assessments.
- [Hein et al., 2025](https://www.nature.com/articles/s41746-025-01686-z): supports explicit extraction objectives and systematic error review. Its performance scores are not treated as interchangeable with ours.
- [Li et al., 2026](https://www.nature.com/articles/s41746-026-02353-7): provides a regulatory-extraction precedent and distinguishes exploratory downstream applications from stronger validation. Our Discussion uses it to motivate evaluated extraction rather than claim equivalent evidence.

These changes improve clarity and the link to prior work. They do not change the earlier publication assessment into an acceptance prediction.
