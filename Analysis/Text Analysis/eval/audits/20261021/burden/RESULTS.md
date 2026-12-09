# Within-VAI flag-burden associations

Exploratory extension recorded before fitting these models, after seeing the presence/absence results.

Burden is the fraction of an inspection's observations carrying a flag. Estimates are per 10-percentage-point increase in burden. This tests graded associations, not two natural VAI clusters.

FAERS estimates are adjusted post-report-count ratios; CCAE stopping estimates are percentage-point differences; CCAE ER estimates are differences in visits per 1,000 switches. All models adjust for the corresponding baseline outcome and year, with facility-clustered Student-t intervals.

| Outcome | Flag | Inspections / facilities | Estimate (95% CI) | Raw p | Holm, 24 new | Holm, 48 including presence |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Serious FAERS reports | Data integrity | 100 / 67 | 1.033 (1.007, 1.060) | 0.01432 | 0.3438 | 0.6875 |
| Serious FAERS reports | Confirmed contamination | 100 / 67 | 0.990 (0.943, 1.038) | 0.6652 | 1 | 1 |
| Serious FAERS reports | Contamination-control risk | 100 / 67 | 1.011 (0.980, 1.042) | 0.496 | 1 | 1 |
| Serious FAERS reports | Patient risk | 100 / 67 | 0.972 (0.917, 1.030) | 0.3246 | 1 | 1 |
| Serious FAERS reports | Investigation failure | 100 / 67 | 0.989 (0.941, 1.038) | 0.6415 | 1 | 1 |
| Serious FAERS reports | Explicit repeat finding | 100 / 67 | 1.049 (0.919, 1.197) | 0.4735 | 1 | 1 |
| Product-defect FAERS reports | Data integrity | 76 / 52 | 1.077 (0.995, 1.165) | 0.06474 | 1 | 1 |
| Product-defect FAERS reports | Confirmed contamination | 76 / 52 | 0.895 (0.749, 1.070) | 0.2184 | 1 | 1 |
| Product-defect FAERS reports | Contamination-control risk | 76 / 52 | 1.033 (0.979, 1.091) | 0.2303 | 1 | 1 |
| Product-defect FAERS reports | Patient risk | 76 / 52 | 0.931 (0.855, 1.014) | 0.09991 | 1 | 1 |
| Product-defect FAERS reports | Investigation failure | 76 / 52 | 1.000 (0.962, 1.040) | 0.9958 | 1 | 1 |
| Product-defect FAERS reports | Explicit repeat finding | 76 / 52 | 0.992 (0.854, 1.153) | 0.9181 | 1 | 1 |
| CCAE excess stopping | Data integrity | 33 / 26 | -0.084 (-0.405, 0.237) | 0.596 | 1 | 1 |
| CCAE excess stopping | Confirmed contamination | 33 / 26 | n_present=3 below minimum 5 | Not estimated | 1 | 1 |
| CCAE excess stopping | Contamination-control risk | 33 / 26 | -0.027 (-0.177, 0.122) | 0.7115 | 1 | 1 |
| CCAE excess stopping | Patient risk | 33 / 26 | -0.035 (-0.256, 0.185) | 0.7453 | 1 | 1 |
| CCAE excess stopping | Investigation failure | 33 / 26 | 0.041 (-0.095, 0.178) | 0.5372 | 1 | 1 |
| CCAE excess stopping | Explicit repeat finding | 33 / 26 | n_present=4 below minimum 5 | Not estimated | 1 | 1 |
| CCAE net ER visits | Data integrity | 33 / 26 | -0.170 (-1.937, 1.597) | 0.8444 | 1 | 1 |
| CCAE net ER visits | Confirmed contamination | 33 / 26 | n_present=3 below minimum 5 | Not estimated | 1 | 1 |
| CCAE net ER visits | Contamination-control risk | 33 / 26 | -0.653 (-1.868, 0.562) | 0.2788 | 1 | 1 |
| CCAE net ER visits | Patient risk | 33 / 26 | 0.277 (-1.730, 2.283) | 0.7789 | 1 | 1 |
| CCAE net ER visits | Investigation failure | 33 / 26 | -0.431 (-1.849, 0.988) | 0.5375 | 1 | 1 |
| CCAE net ER visits | Explicit repeat finding | 33 / 26 | n_present=4 below minimum 5 | Not estimated | 1 | 1 |

## Focal data-integrity comparison and length sensitivity

| Outcome | Main estimate (95% CI) | Main raw p | Holm, 8 data-integrity tests | With length adjustment (95% CI) |
| --- | --- | ---: | ---: | --- |
| Serious FAERS reports | 1.033 (1.007, 1.060) | 0.01432 | 0.1146 | 1.029 (1.002, 1.057) |
| Product-defect FAERS reports | 1.077 (0.995, 1.165) | 0.06474 | 0.4532 | 1.068 (0.970, 1.176) |
| CCAE excess stopping | -0.084 (-0.405, 0.237) | 0.596 | 1 | -0.113 (-0.434, 0.207) |
| CCAE net ER visits | -0.170 (-1.937, 1.597) | 0.8444 | 1 | -0.297 (-2.019, 1.426) |

## Nominal associations and influence diagnostics

Nominal means raw p < 0.05 before correcting for the analyses tried. It is not independent confirmation.

- Data integrity, Serious FAERS reports: estimate 1.0328 (95% CI 1.0067, 1.0597) per 10-percentage-point higher share; raw p=0.01432, Holm across 24 new tests=0.3438, Holm across 48 presence/burden tests=0.6875.
- Data integrity, Serious FAERS reports: leave-one-facility-out coefficient range 0.0259 to 0.0375; same sign in 100.0% of 67 estimable omissions (0 failures). Coefficients are log ratios for FAERS, original outcome units for claims.
- Data integrity, Product-defect FAERS reports: leave-one-facility-out coefficient range 0.0412 to 0.0915; same sign in 100.0% of 52 estimable omissions (0 failures). Coefficients are log ratios for FAERS, original outcome units for claims.
- Data integrity, CCAE excess stopping: leave-one-facility-out coefficient range -0.1234 to 0.1312; same sign in 96.2% of 26 estimable omissions (0 failures). Coefficients are log ratios for FAERS, original outcome units for claims.
- Data integrity, CCAE net ER visits: leave-one-facility-out coefficient range -0.9560 to 0.1519; same sign in 80.8% of 26 estimable omissions (0 failures). Coefficients are log ratios for FAERS, original outcome units for claims.

## Complete test-family summary

- baseline_year: 20 of 24 contrasts estimable; 1 raw p < 0.05; 0 Holm-adjusted p < 0.05.
- plus_length: 20 of 24 contrasts estimable; 1 raw p < 0.05; 0 Holm-adjusted p < 0.05.

**Conclusion:** No burden association survives correction across presence and burden tests.

## Limits and provenance

- This is a further exploratory use of the same sample, not independent validation. All planned tests, small-group exclusions, null and reversed effects are retained.
- A linear log-mean/count or linear claims relationship is assumed; six burden variables are fitted separately. Outcome- or cutoff-search is not performed.
- FAERS has no exposed-patient denominator. Claims links and facility-level aggregation do not identify the medication batch received by a patient.
- MDCR has only 16 eligible VAI inspections and remains below the previously recorded fitting minimum.
- The complete models, including additional length adjustment, are in `association_results.csv`. Input hashes and software versions are in `input_manifest.json`.

```sh
.venv/bin/python 'Analysis/Text Analysis/vai_signal_validation/15_within_vai_burden_associations.py'
```
