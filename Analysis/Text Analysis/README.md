# Form 483 text measurement and validation

Updated 20 October 2026. This folder contains extraction, instrument development, human/model evaluation, and downstream association analyses. The active manuscript and its artifact builders are in `Paper/Text Analysis`.

## Current evidence and scope

- Full Redica observation corpus: 1,067 observations from 246 inspections at 98 facilities, 16 January 2018 to 21 April 2026.
- Drug-quality analysis cohort: 985 observations from 213 inspections at 93 facilities. Grades come only from the Drug Quality Assurance label in Redica's event file, matched on facility and exact date; 160 inspections have known grade, and 53 have no grade posted.
- Production extraction: Claude Sonnet 5, fixed v2 schema. GPT-5-mini receives the same schema for model comparison. Development-set agreement must not be presented as held-out validation.
- Held-out round: 50 new observations plus 20 hidden repeats. Use the unassisted Abdel labels as the primary human reference. See `eval/labels_from_abdel/README.md` and `eval/results_and_notes/20261015_round2_validation_provenance.docx`.
- Outcome evidence is exploratory. General serious-report rise and Cox analyses provide no supporting evidence. Product-defect discrimination is a post hoc lead. Unadjusted laboratory-control/report correlations do not survive prior-year reporting-volume control. Claims and laboratory-score results provide no robust supporting evidence.

## Stable locations

| Location | Purpose |
|---|---|
| `00_load_redica_obs.py`, `01_extract_observation_signals.py`, `02_aggregate_fei_features.py` | Inspection eligibility, extraction and aggregation |
| `step00_*`, `step01_*`, `step02_*` | Existing inputs/derived outputs; kept at stable paths |
| `eval/protocols/` | Expert review and instrument-calibration records moved from the paper folder |
| `eval/sent_to_abdel/` | Actual labeling package sent to the annotator |
| `eval/labels_from_abdel/` | Completed annotations and primary-file guidance |
| `eval/validation_data/` | Sampling data and private answer keys; do not include keys in public artifacts |
| `eval/results_and_notes/` | Scored agreement files, findings, provenance and research-review notes |
| `eval/prompt_debug_reruns/` | Historical reproducibility/debugging records |
| `project_notes/redica_meeting_202606/` | Historical Redica collaborator meeting records |
| `vai_signal_validation/` | Inspection-level FAERS, MarketScan and grade-content analyses |
| `valisure_validation/` | Existing fixed-signal laboratory-quality analyses |
| `pre_20260929_rerun_backup/`, `old_not_current_pipeline/` | Historical runs and superseded pipelines |

## Current outputs and source hierarchy

Both current step01 files contain the full 1,067 observations. The current Claude step02 file contains the 213 retained drug-quality inspections; `*_saved_before_dqa.csv` preserves the original 246-inspection version. The GPT step02 file retains its separate comparison scope and is not the production outcome-feature file. Product-system outputs restrict observations before aggregation and can omit inspections with no qualifying observations.

For manuscript numbers, use the source map in `Paper/Text Analysis/planning/20261019_codex_revision_prompt.md` together with the approved October 20 journal revision. The latter changes presentation and folder organization, not analysis definitions. Current Valisure results are in `valisure_validation/outputs/20261019/`; its `RESULTS.md` final prediction paragraph is stale, so use `fixed_signal_prediction.csv` and the current table. No result file was changed during manuscript cleanup.

FAERS covers every single-site ANDA in ProPublica before restriction to corpus facilities. It is not limited to the Valisure product list. MarketScan and Valisure retain their own scopes. Inspections are observational units; neither spontaneous-report counts nor product-cell ranks establish manufacturing-caused patient harm.

## Pipeline commands

These commands run extraction/aggregation and are documented for provenance. They are not required to build the manuscript and should not be run as an incidental document-build step.

```sh
python3 01_extract_observation_signals.py --source redica --provider anthropic --model claude-sonnet-5 --prompt-version v2
python3 01_extract_observation_signals.py --source redica --provider openai --prompt-version v2
python3 02_aggregate_fei_features.py --provider anthropic --model claude-sonnet-5 --prompt-version v2
python3 02_aggregate_fei_features.py --provider openai --prompt-version v2
```

The production Claude model must be explicit; the provider default is not the validated model. Model settings and rules are frozen before held-out evaluation. The raw-PDF extraction branch is historical and is archived under `old_not_current_pipeline/pdf_source_and_superseded/`.

The downstream facility-history dashboard remains in `Analysis/Dashboards/fei_inspection_explorer/`. Existing downstream consumers and paths were not reorganized as part of the manuscript revision.
