# Manuscript numerical and pipeline audit

21 October 2026. This records the initial full pipeline audit. The Discussion and outcome illustration were subsequently revised; see the update below.

The main reported results reproduce. This is a computational/provenance audit,
not certification that model labels are biological truth or that associations
are causal. Several limitations cannot be resolved by rerunning code.

## Scope and evidence

The source inventory covers 44 Python files in `Analysis/Text Analysis`: 31
current/research-support files and 13 legacy files. The legacy files are
catalogued separately and do not supply current manuscript estimates.
The review followed raw ingestion, the extraction definitions/delivery/checks,
aggregation, annotation sampling/scoring, grade comparisons, FAERS linkage,
outcome construction, model validation, claims and laboratory analyses, and
the manuscript figure/table builders. Reported computational branches were
replayed into `Analysis/Text Analysis/eval/audits/20261021/`.

Live extraction APIs were not called. Their retained outputs were matched
to source observations and checked for valid status, model IDs, uniqueness,
schema categories and contamination exclusivity. Historical prompt identity
cannot be independently reconstructed from a current source snapshot alone.

| Evidence | Check and result |
|---|---|
| Raw Redica corpus | Rebuilt both step00 files from the observation/site/event workbooks; matched retained outputs. 1,067 observations, 246 inspections, 98 facilities; 16 January 2018–21 April 2026. |
| Selection and grades | Rebuilt exact-date Drug Quality Assurance classifications and exclusions. Retained 985 observations, 213 inspections, 93 facilities; 160 known classifications at 87 facilities. |
| Extraction outputs | Both retained files contain 1,067 unique observation keys and the stated model names. All rows have scored status; contamination flags satisfy the enforced exclusivity rule. These checks do not independently validate the labels' meaning. |
| Aggregation | Rebuilt the all-system and product-system outputs, 213 and 180 inspections. Independently reconstructed all 17 modeled features, including strict-earlier-date template repeats. |
| Human validation | Replayed primary and assisted-label sensitivities, 50 new observations, 20 hidden repeats, exact matches, recodings, weighting and bootstrap/Wilson intervals. Reproduced 79.5% Claude agreement, 76.2% GPT agreement and 86.4% annotator repeat agreement. |
| Cross-model and keywords | Reproduced full-corpus agreement, development-set tables, human-reference keyword metrics and paired differences. Verified the five individual lexical concepts and contamination union; there is no 11-field keyword benchmark. |
| Grade profiles | Independently reproduced the complete 17-feature means, variance shares and Kruskal–Wallis values. Confirmed 49 of 125 VAI inspections at/above the OAI severity median and 61 with a data-integrity finding. |
| FAERS source linkage | Rebuilt serious and all four product-defect variants from the case/report source and complete ANDA–FEI mapping. Reproduced the application/facility quarterly counts and flow counts. Confirmed the term rule, 85 of 186 candidate terms, and 88,019 product-problem report versions. |
| Model-panel alignment | Every one of the 17 features in both saved prediction panels matches its corresponding inspection aggregation. |
| Main predictive benchmark | Refit all four algorithms, all three predictor sets, all four analysis tasks and all 100 facility-grouped partitions. All 4,800 model–partition summaries reproduce, with all five folds usable. |
| Main model table | All eight FDA/text AUC estimates and partition intervals match the audited benchmark. Product-system sample is 86 inspections at 53 facilities. RF text/FDA: 0.628/0.469; SVM text/FDA: 0.702/0.492. |
| Within-VAI associations | Refit presence and burden models, support restrictions, corrections and influence checks. Existing estimates and analysis rows reproduce, including the serious-report burden ratio and Holm-adjusted p=0.114587. |
| Reporting-volume correlations | Reproduced all 192 unadjusted and partial Spearman rows. These remain descriptive comparisons; the historical rank-correlation tests do not model repeated-facility covariance. |
| Claims | Rebuilt the inspection-window outcome panel from manufacturer records/crosswalks. Reproduced product-cell, all-feature, numerator, robustness and quality-score outputs. |
| Laboratory scores | Reconstructed samples, mappings, components, cohorts, associations and predictions. All retained outputs reproduce with the original environment. See version dependence below. |
| Cox reporting-time analysis | Reproduced the complete table using the existing lifelines 0.30.0 environment. The workspace environment initially lacked lifelines; no dependency was silently substituted. |
| Figures and tables | Regenerated every active asset from the retained source files. Displayed estimates follow the audited outputs. Figure 1's example is checked against an actual observation; Figures 2–5 use the appropriate validation/corpus/cohort sources. Complete supplementary exhibits remain in the separately retained supplement. |

## Corrections and qualifications made

1. **Deduplication population clarified.** The earlier 65,781/554,509 (11.9%)
   statement is correct for all mapped corpus applications, including those
   later excluded by the single-facility restriction. The manuscript now
   reports the actual eligible population: 330,777 report-version–ANDA pairs,
   293,507 case–ANDA pairs and 37,270 removed later versions (11.3%). No
   outcome counts, fitted models or AUCs changed.
2. **Laboratory version dependence documented.** The retained laboratory
   predictions reproduce with scikit-learn 1.6.1, pandas 2.3.1 and NumPy 2.0.2.
   The workspace uses scikit-learn 1.9.0 and changes GroupKFold assignments.
   Exporting the saved folds reproduces ridge, but RF still varies between
   estimator versions. Exact RF reproduction therefore requires the original
   environment, not just the same seed. Both environment inventories, an
   exact package-version list and the original fold assignments are saved.
   The numerical conclusion remains that the total laboratory score provides
   no robust predictive gain. The production results were not overwritten.
3. **Cox rounding TODO resolved.** The source lower bound is 0.874611. It is
   0.875 to three decimal places, as in the generated table, or 0.87 to two
   decimals. The old unresolved note asking whether to preserve 0.88 has
   been removed from the complete supplement after verification.
4. **Old permutation reference relabeled.** The 200-shuffle within-VAI probe
   permutes individual inspection labels rather than whole facility blocks.
   Its AUC 0.385 and tail fraction 0.925 (displayed as 0.93) reproduce
   with scikit-learn 1.6.1. With 1.9.0, the same source gives AUC 0.465
   and tail fraction 0.705; the newer grouped-fold assignment changes the
   result. This is a descriptive historical reference, not a
   facility-cluster-valid permutation p value. The complete supplement and
   Methods now qualify its interpretation; it is not a confirmatory claim.
5. **RF/SVM display rationale made explicit.** RF is the consistent reference
   illustration across outcomes, not a claim that it is the best-performing
   algorithm. SVM has the highest observed product-system AUC in Table 1.
   Ranking algorithms on this exploratory dataset does not establish that
   the ranking will persist on new inspections.
6. **Post hoc wording simplified.** The text now explains that the reporting
   outcome and restriction were chosen after earlier results were examined,
   and calls for evaluation with the choices fixed on new inspections.

## Remaining limits, not numerical errors

- The human reference is one annotator. Twenty hidden repeats measure
  within-annotator consistency, not independent interrater validity.
- The 550 held-out labels come from 50 observations; they are not 550
  independently sampled documents. Pooled intervals resample observations.
- Some aggregate three-run extraction reproducibility values lack the
  complete retained row-level runs needed for the requested intervals.
  Existing PENDING markers remain; these historical summaries were not
  independently replayed through live APIs.
- Historical extraction rows do not include a prompt-content hash and
  provider snapshot manifest. Current-source prompt exports are useful
  documentation but do not prove historical prompt identity. The frozen-run
  manifest and release TODOs remain open.
- Percentiles across repeated CV partitions measure split sensitivity, not
  population sampling uncertainty. AUC 0.702 does not by itself establish
  clinical utility, prospective performance or an independently verified
  manufacturing harm association.
- The product-defect outcome includes any seriousness. Comparing it with
  serious reports uses overlapping definitions and different eligible
  samples; it is not a formal specificity test.
- Low between-grade variance shares describe selected coded features, not
  FDA grading accuracy or the information content of the full EIR.
- Licensed text coverage, application-to-facility linkage and reporting
  counts without exposure denominators constrain inference.

## Audit records

`Analysis/Text Analysis/eval/audits/20261021/` contains the code inventory,
isolated recomputations, `checks.json`, initial downstream diagnostics and
`downstream_checks_resolved.json`, original/workspace environment versions,
saved laboratory folds, legacy-probe environment diagnostics, and executable replay helpers. Initial failed
checks are retained as an audit trail rather than deleted; the resolved
record explains the dependency/environment remedies.

The original 978 source/data hashes remain unchanged. Advisor-facing
supplement content is intentionally represented by placeholders. The full
working supplement is retained as `output/pdf/supplementary_information_complete.pdf`
and `supplementary_information.tex`; the placeholders do not replace or
alter the underlying results.

## Final artifact verification

The final build produces 26 main pages, one advisor placeholder page and
44 complete supplementary pages, without overflow or unresolved-reference
warnings. Visually inspected every main figure, both main tables, the
changed main-text pages, the advisor supplement, and contact sheets of all
44 complete supplementary pages; inspected the revised S4 qualification
and linkage diagram at larger size. All 978 original source/data hashes
remain unchanged. `final_pdf_manifest.json` records the final PDF hashes,
page counts and placeholder counts. There are 31 supplementary-reference
placeholders in the main PDF, 11 placeholder sections in the advisor
supplement, and no placeholder-number substitutions in the complete supplement.

## Subsequent SVM and Discussion revision

The outcome figure now uses SVM consistently across all three rows. The primary text estimates are 0.702 versus 0.492 for three-category FDA classification, with a paired all-system SVM AUC of 0.502. All six plotted estimates and intervals match the retained benchmark; the four-model table is numerically unchanged. Selection of the SVM display after comparison is explicit. The Discussion was rewritten around measurement usefulness and prior literature, with additional verified citations.

This supersedes the initial audit's description of the RF main illustration and unchanged Discussion. The final PDFs remain 26/1/44 pages and compile without overflow or unresolved references. The current artifact hashes are in `svm_discussion_revision_manifest.json`; the earlier PDF manifest records the preceding advisor build. All 978 original input hashes remain unchanged. The new public-citation coverage diagnostic is documented separately and does not supply a fitted result.
