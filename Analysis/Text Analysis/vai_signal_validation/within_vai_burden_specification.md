# Within-VAI flag burden: exploratory extension

Recorded 20 October 2026 after reviewing the presence/absence results and before
fitting the burden models. This is another exploratory analysis of the same data,
not confirmation or independent validation.

- Retain the exact-date VAI cohorts, all six existing observation flags, four main
  outcomes and claims sensitivity cohort from `within_vai_specification.md`.
- Replace binary flag presence with the fraction of the inspection's observations
  carrying that flag, calculated from original integer counts rather than the
  rounded step02 shares. This retains intensity information lost by any/none.
  Express coefficients per 10-percentage-point increase in this share.
- Carry forward data integrity as the focal flag, and report every other flag.
  No cutpoints, lags, interactions, subsets or outcomes are selected by p value.
- Main adjustment is unchanged: pre-outcome and inspection year. Sensitivity adds
  log(1 + the number of observations), to account for inspection-document length.
- Retain the original support requirements: at least 20 inspections, 10 facilities,
  and at least five inspections and three facilities with and without the flag.
  Additionally require at least three distinct nonzero shares so that intensity
  is meaningfully represented. Report nonestimable cases without substituting
  another target or relaxing sample-size rules.
- Reuse Poisson pseudo-maximum likelihood for FAERS, OLS for claims, clustered
  finite-sample covariance and Student-t intervals (facilities minus one df).
  Fit each flag separately, with no causal or exposed-patient incidence claim.
- Report raw p values, Holm across the 24 new main tests, Holm across both the
  24 presence/absence and 24 burden main tests, and Holm across the eight focal
  data-integrity main tests (two representations times four outcomes). Include
  every planned but nonestimable test as p=1 in the correction family.
- Length adjustment and MDCR are separately labeled sensitivity families, never
  replacements for main models. Report diagnostic warning/convergence, group
  sizes, nonzero-share ranges, Pearson dispersion and all coefficient intervals.
- Reuse validated cohort construction without rerunning or overwriting earlier
  analyses. Save outputs in `outputs/20261020_within_vai_burden/`, with source
  hashes and an explicit reference to the earlier presence/absence analysis.

The six burden variables are six measured dimensions. A positive association
would not show that VAI inspections naturally form two clusters.
