# Publication readiness for npj Digital Medicine

20 October 2026. This is an assessment of the current evidence, not a publication-probability estimate.

## Positioning

The primary contribution is validated measurement of drug-manufacturing inspection narratives, with cross-model portability limits and descriptive information beyond the inspection classification. The outcome analyses establish boundaries and generate one post hoc product-defect hypothesis. They do not demonstrate clinical utility or a manufacturing-caused patient-harm effect.

Li et al. (2026; DOI 10.1038/s41746-026-02353-7) is a strong regulatory-science precedent. It uses multiple human annotators, a human-scored keyword comparison and several regulatory applications; its Cox application is explicitly exploratory. Matching its prose or agreement headline does not establish equivalent validation or acceptance prospects. Our domain, observation unit, coverage and outcome attribution differ.

The journal's scope includes AI/informatics and regulation, while cautioning against routine off-the-shelf applications and small preliminary studies. The submission should make the measurement contribution, usability and limits clear. An ambitious but defensible submission is possible; acceptance cannot be inferred from a single published comparator. Sources are recorded in the reference audit.

## Completed presentation work

- Article organization: Introduction, Results, Discussion, Methods and required back matter.
- Eleven-word title without punctuation; unstructured abstract under 150 words.
- Numbered Nature-style citations and a broader, claim-specific bibliography, including work outside npj.
- Four reproducible vector figures and three main tables, with full results in a separate supplement.
- Methods remain in the main manuscript, with procedural descriptions removed from standalone supplementary sections. Table legends retain the definitions necessary to interpret reported results.
- Scope, multiplicity, partition intervals, null checks, post hoc selection and attribution limits remain explicit.
- Existing original result files and analysis scripts preserved. No model refitting or LLM API calls.

## Evidence priorities requiring further work

1. **Independent second-reader annotation under frozen rules.** Current test-retest is not interrater reliability. This is the highest-priority addition to strengthen extraction validity.
2. **Keyword versus LLM accuracy on the same held-out human labels.** Method agreement and different positive rates do not establish semantic superiority. This remains an explicit TODO.
3. **External or temporal evaluation on new inspections.** Required before treating product-defect discrimination as a confirmed finding. Partition resampling is not external validation.
4. **Reference-label error and rare-class evaluation.** Report class-specific precision/recall and calibration when sufficient independent labels exist. Pooled agreement can hide prevalence effects. Error-corrected downstream inference is future work, not a method already implemented.
5. **Shareable instrument and reproducibility package.** Confirm permission to release prompts/schema, labeling rules, held-out labels or approved derivatives, environment and frozen input manifests. A licensed corpus limits reproducibility even with public code.

These additions were not performed within the approved manuscript-only revision. No new labels or analysis results were invented.

## Author decisions and declarations

- Confirm final authors, complete affiliations and individual contributions.
- Confirm the ethics review/exemption and data-use permissions for deidentified claims-derived and laboratory data.
- Obtain financial and nonfinancial competing-interest statements and funding/funder-role information.
- Confirm acknowledgement consent and data-sharing terms.
- Resolve the preserved Cox lower-limit rounding discrepancy: the existing narrative uses 0.88, whereas the result CSV gives 0.874611. The source-driven table remains unchanged.
- Verify the annotation-date interval and retrieve row-level replicate outputs for the existing PENDING reproducibility intervals.
- Finalize the reporting summary, relevant reporting checklist and cover letter after the remaining information is supplied. No assertion of full checklist compliance is made.

The working PDFs retain visible unresolved items. They are intended for author review, not immediate submission.
