# Fixed extracted text signals versus DoD scoring components

This revised analysis uses the same **17 existing text variables** as the FAERS/MarketScan models, read directly from the Claude v2 step02 feature file. It introduces no keyword variables, no new extraction, and no route/product filtering of observations. It supersedes the keyword-screen first pass, preserved in `../20261006_first_pass/`.

## Outcomes and scoring

The scoring workbook contains 302 rows across 13 API worksheets, including separate ampicillin–sulbactam labels. Every scoring row has an NDC represented in the testing workbook. Each original score reconciles exactly to:

`DoD score = 100 + sum(signed source components) = 100 - sum(positive penalty amounts)`.

Source entries such as -10, -30 and -61 are preserved. `--` is zero **recorded scoring penalty**, not a measured zero concentration. A component column absent from an API worksheet is missing, not zero. Scores below zero are retained. The score reconstruction includes dosage, benzene/EtOx and sterility where present, even though the five requested main outcomes are the total score, dissolution, DMF, nitrosamines and toxic elements.

The four component outcomes are positive penalty magnitudes: higher is worse. The overall outcome is the original score: higher is better. Coefficient signs therefore have opposite interpretations for total score versus penalties. The source labels the nitrosamine category as “Nitrosamines,” not an NDMA-specific concentration.

| outcome | source_rows_present | source_rows_with_penalty | distinct_values | minimum | maximum |
| --- | --- | --- | --- | --- | --- |
| DoD_score | 302 | 122 | 11 | -83.000 | 100.000 |
| D_dissolution | 136 | 64 | 4 | -0.000 | 61.000 |
| DMF | 302 | 12 | 4 | -0.000 | 61.000 |
| NDMA_nitrosamines | 302 | 0 | 1 | -0.000 | -0.000 |
| T_toxic | 302 | 47 | 10 | -0.000 | 183.000 |

Nitrosamine penalties are zero in all 302 scoring rows. Their relationship to text cannot be estimated from these files. Nonzero DMF penalties occur only in the metformin worksheet, and the main analysis includes just four connected clusters with a DMF penalty. Toxic-element penalties sum the source's toxic-element columns where several metals are scored separately; original columns remain in `component_raw` and `score_components.csv`. Raw laboratory dissolution values are retained in the sample file but are not dependent variables in this revision.

## Cohort

| cohort | source_samples | prior_text_samples | text_facilities | score_cells | shared_score_units |
| --- | --- | --- | --- | --- | --- |
| all_source_unique | 619 | 292 | 64 | 253 | 111 |
| march_only_unique | 619 | 284 | 74 | 248 | 111 |
| dated_metformin | 68 | 28 | 12 | 28 | 13 |

Facility mapping and time safeguards are carried forward from the first pass. Main linkage requires a singleton in the complete cross-source map before selecting text-covered plants. Latest features must precede known metformin intake dates; otherwise the cutoff is January 1, 2023, based on the documented collection period. This is a provisional facility-level quality association, not proven lot-specific attribution or patient harm.

## Existing fixed variables

- `severity_critmajor_share`
- `contamination_llm_share`
- `data_integrity_llm_share`
- `patient_risk_llm_share`
- `investigation_llm_share`
- `repeat_cross_insp_share`
- `scope_facilitywide_share`
- `cultural_root_cause_share`
- `vc_laboratorycontrolssystem_share`
- `vc_qualitysystem_share`
- `n_laboratorycontrolssystem_obs`
- `n_qualitysystem_obs`
- `joint_labcontrols_qualitysystem`
- `joint_labcontrols_dataintegrity`
- `joint_contamination_labcontrols`
- `joint_qualitysystem_production`
- `multi_domain_insp`

These definitions were not changed. The existing `joint_contamination_labcontrols` label is retained, but its implementation represents laboratory/facilities-system co-occurrence; it should not be reinterpreted as a newly confirmed contamination mechanism.

## Individual associations

Each of the 17 variables is tested separately against each of the five outcomes, adjusting within exact API/form/strength and for inspection age/observation count. Shared scoring units receive one total weight, and connected plant/score-unit clusters determine uncertainty. Effects are outcome points per one SD of the existing feature. No outcome-specific selection of text variables is performed.

All 85 feature/outcome combinations per cohort are reported in `fixed_signal_associations.csv`, including constant and unestimable cases. Holm correction covers the complete 85-test family for each cohort. Models with very sparse positive exposure remain descriptive. These exploratory models reuse previously examined data and are not confirmatory tests.

Main-cohort combinations surviving Holm correction: **0**.

| outcome | feature | status | n_facilities | effect_per_sd | ci_low | ci_high | p_value | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DoD_score | vc_qualitysystem_share | estimated | 62 | -5.209 | -9.147 | -1.271 | 0.010 | 0.891 |
| T_toxic | vc_qualitysystem_share | estimated | 62 | 3.343 | 0.799 | 5.888 | 0.011 | 0.922 |
| DoD_score | patient_risk_llm_share | estimated | 62 | -5.165 | -9.116 | -1.213 | 0.011 | 0.945 |
| DoD_score | repeat_cross_insp_share | estimated | 62 | -5.322 | -9.515 | -1.129 | 0.014 | 1.000 |
| D_dissolution | repeat_cross_insp_share | estimated | 36 | 6.782 | 1.284 | 12.279 | 0.017 | 1.000 |
| D_dissolution | vc_laboratorycontrolssystem_share | estimated | 36 | -6.697 | -12.166 | -1.228 | 0.018 | 1.000 |
| DoD_score | vc_laboratorycontrolssystem_share | estimated | 62 | 4.643 | -0.244 | 9.530 | 0.062 | 1.000 |
| T_toxic | n_qualitysystem_obs | estimated | 62 | 2.701 | -0.376 | 5.777 | 0.084 | 1.000 |
| DoD_score | cultural_root_cause_share | estimated | 62 | -2.939 | -6.733 | 0.855 | 0.126 | 1.000 |
| DMF | repeat_cross_insp_share | estimated | 62 | 0.755 | -0.281 | 1.791 | 0.150 | 1.000 |
| T_toxic | patient_risk_llm_share | estimated | 62 | 1.350 | -0.540 | 3.240 | 0.158 | 1.000 |
| DoD_score | n_qualitysystem_obs | estimated | 62 | -4.606 | -11.253 | 2.041 | 0.170 | 1.000 |

The table shows the smallest nominal p-values for navigation; the full matrix includes every specified combination. Unadjusted findings should not be selected as a new primary hypothesis in this same dataset.

## Joint prediction with all 17 fixed signals

The outcomes retain their numeric values. Ridge regression (fixed alpha 10) and a constrained random forest (300 trees, depth 4, minimum leaf 5) compare the same baseline with and without all 17 existing signals. The baseline contains product, FDA classification, inspection age and observation count. Identical connected groups stay together in each five-fold comparison. Models are not tuned to select a winning endpoint or feature subset.

| outcome | model | status | n_cells | n_facilities | baseline_rmse | baseline_plus_fixed_text_rmse | rmse_difference | difference_ci_low | difference_ci_high | baseline_r2 | baseline_plus_fixed_text_r2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DoD_score | Ridge | estimated | 227 | 62 | 25.755 | 28.043 | 2.289 | -0.213 | 4.679 | -0.132 | -0.342 |
| DoD_score | RF | estimated | 227 | 62 | 26.793 | 26.827 | 0.033 | -2.006 | 2.092 | -0.225 | -0.228 |
| D_dissolution | Ridge | estimated | 127 | 36 | 22.365 | 30.530 | 8.166 | 4.550 | 11.765 | 0.037 | -0.795 |
| D_dissolution | RF | estimated | 127 | 36 | 23.915 | 28.101 | 4.186 | 1.141 | 6.866 | -0.102 | -0.521 |
| DMF | Ridge | estimated | 227 | 62 | 6.725 | 7.425 | 0.700 | 0.396 | 1.819 | -0.021 | -0.244 |
| DMF | RF | estimated | 227 | 62 | 7.627 | 7.805 | 0.178 | -1.750 | 2.099 | -0.313 | -0.375 |
| NDMA_nitrosamines |  | constant_outcome | 227 | 62 |  |  |  |  |  |  |  |
| T_toxic | Ridge | estimated | 227 | 62 | 17.085 | 16.963 | -0.122 | -1.147 | 1.091 | -0.043 | -0.028 |
| T_toxic | RF | estimated | 227 | 62 | 17.646 | 16.974 | -0.673 | -1.618 | 0.388 | -0.113 | -0.029 |

Lower RMSE is better. A negative difference means text improved prediction. Paired intervals bootstrap fixed out-of-fold predictions by connected group; they do not include all training/specification uncertainty. Negative R² means performance worse than the evaluated cohort's weighted overall-mean benchmark. All model predictions and sensitivities are exported.

The fixed signals do not show a reliable predictive gain in this dataset. For the total score, the random forest's RMSE falls from 26.64 to 25.60, but its paired interval includes no improvement; Ridge worsens from 24.97 to 27.26. Neither model improves the component outcomes reliably. Alongside the lack of multiplicity-adjusted associations, these results support reporting this as an exploratory laboratory-quality validation with limited evidence, rather than as demonstrated patient-outcome validation.

## Files and limits

`score_components.csv` preserves individual scoring columns and signs. `samples_fixed_all_source_unique.csv` preserves every sample, source score/component, linkage status and selected existing inspection features. `fixed_signal_cells_all_source_unique.csv` is the analysis panel. `fixed_signal_associations.csv` is the full association matrix. `fixed_signal_prediction.csv` and `fixed_signal_oof_predictions.csv` give paired continuous-outcome prediction results. `fixed_signal_manifest.json` records input hashes and settings.

Repeated NDCs/samples are not independent score measurements. Manufacturing links remain historical/role-sensitive. Dates are partly assumed collection boundaries. Generic facility signals need not concern the tested product. None of these results establishes patient risk or clinical harm.
