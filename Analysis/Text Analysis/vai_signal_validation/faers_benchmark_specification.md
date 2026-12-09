# Exploratory FAERS benchmark extension, 21 October 2026

Recorded before fitting this extension; earlier FAERS results have already been examined.
This is a post hoc sensitivity study, not independent or prospective confirmation.

- Retain the existing case-count definitions, exact-date Drug Quality Assurance grades,
  complete four-quarter windows and baseline-report eligibility. Reconstruct product-defect
  panels from retained quarterly counts without changing the production panels.
- Compare serious/all-system, product-defect/all-system and product-defect/product-system
  tasks. Use known NAI/VAI/OAI only, with three unordered indicator columns; never code
  a missing grade as non-OAI. Score text, FDA classification and text plus FDA on identical
  rows and facility-grouped partitions. Include a paired all-system comparison on the
  product-system sample to isolate the observation filter from sample selection.
- Reuse the original 100 partitions, seed 42+r, five folds, mean held-out fold AUC.
  Report every fit and skipped fold; partition percentiles are not confidence intervals.
- Retain LR (standardized, C=1) and RF (300 trees, depth 4, leaf 5). Add two fixed
  sensitivity algorithms: standardized RBF SVM (C=1, gamma=scale, decision scores)
  and gradient boosting (100 trees, learning rate .05, depth 2, leaf 5).
  No tuning or choosing the best algorithm on these held-out results. RF is the
  fixed nonlinear illustration in the main figure across both reporting definitions;
  every algorithm and combined-feature result is retained in the supplement.
- Country is facility location from the Rx Inspector mapping, not reporter country.
  Retain only unambiguous facility-country mappings. Tabulate support for every country;
  score country-specific RF comparisons only with >=20 inspections, >=10 facilities,
  and >=5 rises and >=5 non-rises. Use 20 grouped partitions and require >=4 usable folds
  per partition. These diagnostics are exploratory and do not establish differences
  between countries. Also evaluate leave-one-country-out RF transport where each
  side has >=10 facilities and >=5 observations per outcome class.
- Ingredient analysis must use ingredient-specific reports, not assign all reports at
  a multiproduct facility to one drug. Map applications only when all nonmissing
  normalized prod_ai entries in the source agree; no modal or first-token matching.
  Sum quarterly case-application counts within each ingredient/facility and apply the
  same windows and baseline eligibility. Tabulate all ingredients; run the same
  20-partition RF diagnostics only at the above support threshold. Omit ambiguous
  applications from this diagnostic, documenting the omission. Multiple ingredients
  per inspection are permitted in separate subgroup analyses, not pooled as independent
  inspections. Drug results do not identify the product discussed in an observation.
- Save rows, all results, support, input hashes and settings under a new dated output
  directory; preserve all existing production and analysis outputs. Do not use these
  diagnostics to select a favorable country, drug, algorithm or outcome for the paper.
