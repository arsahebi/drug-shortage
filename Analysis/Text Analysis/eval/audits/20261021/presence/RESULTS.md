# Within-VAI flag/outcome associations

Exploratory extension, 20 October 2026. All included inspections actually received VAI.

Data integrity was chosen before running this extension. Other flags and all four main outcomes are retained, not selected by significance.

**Finding:** the tested flag-defined groups do not show statistically supported outcome differences in the main models. Data-integrity estimates point toward higher FAERS reporting, but their intervals include no difference. This is insufficient evidence for a worse-outcome VAI subgroup, not evidence that such a subgroup cannot exist.

## Eligibility

| outcome | vai | linked | linked_full_window | eligible | adequate_switches |
| --- | --- | --- | --- | --- | --- |
| faers_serious | 125 | 114.0 | 110.0 | 100 |  |
| faers_defect | 125 | 114.0 | 110.0 | 76 |  |
| ccae_stopping | 125 |  |  | 33 | 33.0 |
| ccae_er | 125 |  |  | 33 | 33.0 |
| mdcr_stopping | 125 |  |  | 16 | 16.0 |
| mdcr_er | 125 |  |  | 16 | 16.0 |

`linked` and `linked_full_window` apply to FAERS; `adequate_switches` applies to claims and requires at least 300 switches in both windows. All exclusions are determined before fitting flag comparisons. CCAE has 33 eligible inspections; MDCR has 16 and does not meet the pre-recorded 20-inspection minimum for adjusted models.

## Main data-integrity contrast: present versus absent

FAERS estimates are baseline/year-adjusted post-report-count ratios; claims estimates are baseline/year-adjusted differences. All intervals use facility-clustered uncertainty.

| Outcome | Inspections / facilities | Present / absent | Estimate (95% CI) | Raw p | Holm across 4 |
| --- | ---: | ---: | --- | ---: | ---: |
| Serious FAERS reports | 100 / 67 | 48 / 52 | 1.201 (0.954, 1.511) | 0.1172 | 0.4689 |
| Product-defect FAERS reports | 76 / 52 | 36 / 40 | 1.195 (0.860, 1.659) | 0.282 | 0.846 |
| CCAE excess stopping | 33 / 26 | 22 / 11 | 0.360 (-0.780, 1.499) | 0.5216 | 0.9081 |
| CCAE net ER visits | 33 / 26 | 22 / 11 | 4.131 (-7.055, 15.317) | 0.4541 | 0.9081 |

## All main comparisons

| Outcome | Flag | Estimate (95% CI) | Raw p | Holm across 24 | Status |
| --- | --- | --- | ---: | ---: | --- |
| Serious FAERS reports | Data integrity | 1.201 (0.954, 1.511) | 0.1172 | 1 | estimated |
| Serious FAERS reports | Confirmed contamination | 1.178 (0.877, 1.580) | 0.2714 | 1 | estimated |
| Serious FAERS reports | Contamination-control risk | 0.981 (0.785, 1.225) | 0.8635 | 1 | estimated |
| Serious FAERS reports | Patient risk | 1.104 (0.885, 1.378) | 0.3762 | 1 | estimated |
| Serious FAERS reports | Investigation failure | 0.976 (0.721, 1.321) | 0.8732 | 1 | estimated |
| Serious FAERS reports | Explicit repeat finding | 1.253 (0.860, 1.827) | 0.2364 | 1 | estimated |
| Product-defect FAERS reports | Data integrity | 1.195 (0.860, 1.659) | 0.282 | 1 | estimated |
| Product-defect FAERS reports | Confirmed contamination | 0.814 (0.491, 1.350) | 0.4178 | 1 | estimated |
| Product-defect FAERS reports | Contamination-control risk | 1.375 (0.868, 2.179) | 0.1711 | 1 | estimated |
| Product-defect FAERS reports | Patient risk | 0.763 (0.539, 1.078) | 0.1225 | 1 | estimated |
| Product-defect FAERS reports | Investigation failure | 1.328 (0.960, 1.837) | 0.08542 | 1 | estimated |
| Product-defect FAERS reports | Explicit repeat finding | 0.983 (0.643, 1.505) | 0.9374 | 1 | estimated |
| CCAE excess stopping | Data integrity | 0.360 (-0.780, 1.499) | 0.5216 | 1 | estimated |
| CCAE excess stopping | Confirmed contamination |  | Not estimated | 1 | n_present=3 below minimum 5 |
| CCAE excess stopping | Contamination-control risk | 0.009 (-1.620, 1.638) | 0.9907 | 1 | estimated |
| CCAE excess stopping | Patient risk | 0.239 (-0.953, 1.431) | 0.6837 | 1 | estimated |
| CCAE excess stopping | Investigation failure | 0.114 (-1.402, 1.630) | 0.8785 | 1 | estimated |
| CCAE excess stopping | Explicit repeat finding |  | Not estimated | 1 | n_present=4 below minimum 5 |
| CCAE net ER visits | Data integrity | 4.131 (-7.055, 15.317) | 0.4541 | 1 | estimated |
| CCAE net ER visits | Confirmed contamination |  | Not estimated | 1 | n_present=3 below minimum 5 |
| CCAE net ER visits | Contamination-control risk | -3.433 (-10.794, 3.927) | 0.3459 | 1 | estimated |
| CCAE net ER visits | Patient risk | 1.591 (-8.179, 11.360) | 0.7402 | 1 | estimated |
| CCAE net ER visits | Investigation failure | -6.248 (-15.919, 3.424) | 0.1954 | 1 | estimated |
| CCAE net ER visits | Explicit repeat finding |  | Not estimated | 1 | n_present=4 below minimum 5 |

## Raw data-integrity group summaries

These are unadjusted inspection-level summaries. Large differences in raw report counts can reflect facility size or reporting propensity. The adjusted estimates above account for the corresponding baseline outcome and inspection year.

| Outcome | Flag present | Inspections | Pre mean | Post mean | Inspections with increase |
| --- | --- | ---: | ---: | ---: | ---: |
| Serious FAERS reports | No | 52 | 291.33 | 310.50 | 44.2% |
| Serious FAERS reports | Yes | 48 | 458.19 | 558.58 | 62.5% |
| Product-defect FAERS reports | No | 40 | 18.57 | 19.30 | 52.5% |
| Product-defect FAERS reports | Yes | 36 | 21.94 | 27.14 | 58.3% |
| CCAE excess stopping | No | 11 | -1.07 | -0.97 | 45.5% |
| CCAE excess stopping | Yes | 22 | -0.38 | -0.50 | 54.5% |
| CCAE net ER visits | No | 11 | -8.90 | -14.46 | 54.5% |
| CCAE net ER visits | Yes | 22 | -8.56 | -10.44 | 45.5% |

## Existing binary-rise endpoint: data-integrity sensitivity

Added after the first main-model run to align with the manuscript's existing `post > pre` endpoint. These are adjusted percentage-point differences in the fraction of inspections with an increase, not patient risks.

| Outcome | Difference (95% CI) | Raw p | Holm across 4 |
| --- | --- | ---: | ---: |
| Serious FAERS reports | 18.74 (-1.09, 38.56) | 0.06353 | 0.2541 |
| Product-defect FAERS reports | 9.86 (-12.34, 32.05) | 0.3768 | 0.765 |
| CCAE excess stopping | 17.98 (-13.80, 49.75) | 0.255 | 0.765 |
| CCAE net ER visits | -7.89 (-45.17, 29.39) | 0.6665 | 0.765 |

## Summary of all fitted tests

- all_eligible: 20 of 24 main-outcome contrasts estimated; 0 raw p < 0.05; 0 Holm-adjusted p < 0.05.
- earliest_per_facility: 20 of 24 main-outcome contrasts estimated; 1 raw p < 0.05; 0 Holm-adjusted p < 0.05.
- binary_rise_sensitivity: 20 of 24 main-outcome contrasts estimated; 0 raw p < 0.05; 0 Holm-adjusted p < 0.05.

## Sensitivity details and diagnostics

- Data integrity, earliest inspection per facility, Serious FAERS reports: 1.254 (0.876, 1.794); p=0.2117.
- Data integrity, earliest inspection per facility, Product-defect FAERS reports: 1.446 (0.958, 2.182); p=0.07801.
- Data integrity, earliest inspection per facility, CCAE excess stopping: 0.672 (-0.616, 1.960); p=0.2929.
- Data integrity, earliest inspection per facility, CCAE net ER visits: 6.970 (-5.802, 19.741); p=0.2717.
- Earliest-inspection sensitivity only: Investigation failure, Product-defect FAERS reports, 1.583 (1.109, 2.260); raw p=0.01251, Holm across 24 p=0.3002. This is not a replacement for the main estimate.
- Serious FAERS reports data-integrity model: Pearson dispersion 169.2; leave-one-facility-out log-coefficient range 0.109 to 0.229, same sign in 67 of 67 fits.
- Product-defect FAERS reports data-integrity model: Pearson dispersion 10.8; leave-one-facility-out log-coefficient range 0.102 to 0.311, same sign in 52 of 52 fits.

## Interpretation limits

- Groups are defined by presence of a coded finding, not discovered natural clusters.
- Covariate adjustment and clustered errors do not establish causality, correct for reporting propensity or supply an exposed-patient denominator.
- Flags may concern operations unrelated to the products linked to FAERS or claims. MarketScan pre/post inspection measures are a distinct exploratory design from the manuscript's product-cell score analysis.
- FAERS baseline eligibility is report-type specific, including the inspection quarter; the pre and post outcomes exclude that quarter.
- Facilities can contribute inspections to both exposure groups. Intervals account for within-facility dependence; earliest-inspection results address repeated windows separately.
- Small groups, wide intervals, excess count dispersion and leave-one-facility-out instability must be considered alongside p values.
- No fitted test is redefined, dropped, or promoted from sensitivity to main because of its result.

## Files and reproduction

`association_results.csv`: every main/sensitivity coefficient, support check, correction and diagnostic. `group_summaries.csv`: raw pre/post means, medians, changes and increase fractions. `eligible_inspections.csv`: row-level analysis inputs, without narrative text. `input_manifest.json`: specification, source hashes and software versions. `association_forest.png`: all main comparisons.

```sh
.venv/bin/python 'Analysis/Text Analysis/vai_signal_validation/14_within_vai_associations.py'
```

The planned design is in `../../within_vai_specification.md`. Existing analysis outputs are not overwritten.
