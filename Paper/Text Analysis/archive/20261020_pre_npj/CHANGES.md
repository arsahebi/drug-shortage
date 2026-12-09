# Manuscript revision, 19 October 2026

Followed `20261019_codex_revision_prompt.md`, the October 19 clean results presentation, and the supplied Li et al. (2026) and Pazhayattil et al. (2020) papers. Result CSVs take precedence over slide rounding and stale prose summaries.

## Changes

- Preserved section order and the three claims: validated measurement, descriptive information beyond the grade, and exploratory outcome associations. Stated the post hoc choice of product-defect reports, treated substitution removal as a check, and placed association language beside outcome results.
- Added Figure 1's caption and figure TODO, the 17-signal grade-versus-text table, and S1–S6: inspection exclusions; term inclusion/category counts; product-defect robustness, paired filtering and Cox results; all 64 lag comparisons under both controls; per-ANDA serious-report results; detailed MarketScan and Valisure tables, including all 85 laboratory signal/outcome combinations.
- Extended `generate_manuscript_tables.py` to use current analysis paths and regenerate every included table. Replaced the obsolete generated main-model table with current repeated-partition results. Unused legacy `lag.tex` and `robustness.tex` remain untouched and are not included.
- Added available intervals and denominators, distinguished partition sensitivity from sampling uncertainty, separated linkage from estimation cohorts, and expanded Methods and back matter. Described the misleadingly named `joint_contamination_labcontrols` variable as its implemented laboratory/facilities-system co-occurrence.
- Preserved every original TODO and PENDING item. No analysis code, result file, or bibliography entry was modified. No LLM API was called.

## Numerical verification and discrepancies

Verified the corpus, exclusion categories, grade sample, held-out agreement, and source-driven tables. Read-only reconstruction confirmed the ProPublica linkage flow, 65,781 removed report versions out of 554,509, and the Cox cohort of 2,748 pairs / 78 facilities / 875 events. Important distinctions:

- **Unresolved Cox rounding:** the draft's lower limit is 0.88; the CSV gives 0.8746113448104695, ordinarily 0.87 to two decimals. Preserved 0.88 and added a TODO as instructed; the supplement displays source values to three decimals.
- Verified 88,019 unique report primary IDs in the product-defect reactions file. The presentation's 88,016 is stale. Category totals are overlapping report–term frequencies, not unique reports.
- The historical severity diagnostic (r = −0.842; 54.5% at 1.0) is verified in the archived 246-inspection feature file, not the current 213-inspection file. Added its denominator, 134/246. Median linked ANDAs is 28.5, rounded to the preserved 29.
- Lag files contain Q0, Q+1, Q+2 and Q+4; Methods and the supplement now identify those quarters.
- MarketScan's earlier hypothesis-feature and all-17-feature implementations differ: data-integrity estimates are +11.7 and +12.5, respectively; temporal-replication estimates are +2.0 and +2.5. Kept the original main-text estimates and reported specifications separately.
- Valisure `RESULTS.md` contains an obsolete final prediction paragraph. Used `fixed_signal_prediction.csv`, consistent with its current table: RF RMSE 26.705 → 26.900; ridge 25.584 → 29.277.
- Existing observation-level self-reproducibility intervals remain PENDING. The original four-to-six-week relabeling interval cannot be verified from aggregate CSVs; added a PENDING annotation-date check.

## Every new TODO

1. Insert the pipeline figure after author review.
2. Reconcile the preserved Cox lower confidence limit of 0.88 with the source CSV value 0.874611 before submission.
3. State the ethics review or exemption and data-use approvals for the deidentified MarketScan and laboratory analyses.
4. Confirm author contributions and the final author list.
5. Obtain competing-interest declarations from all authors.
6. Confirm funding sources, grant identifiers and funder roles.

## Validation

Regenerated tables; checked inputs, cross-references, original TODO preservation, and prohibited em dashes; compiled with Tectonic; and inspected rendered pages. The sole remaining compiler warning concerns the cached `lineno.sty` encoding. The manuscript remains a working draft with visible author-action placeholders.
