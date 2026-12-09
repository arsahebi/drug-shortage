# Measurement framework and prompt documentation audit

20 October 2026.

## Scope

Replaced Figure 1 with a three-panel measurement framework. Added the field rationale, regulatory/adapted distinction, development chronology and an implemented procedure to Methods. Added S8 and archived available prompt/specification constants. Introduction, Results and Discussion are unchanged. No new extraction or outcome analysis was run.

## Source checks

- `Analysis/Text Analysis/project_notes/redica_meeting_202606/20260616_NCSU_Redica_Classification_Comparison.docx` and June meeting narrative: historical consultation context; superseded vendor comparisons were not added to this manuscript.
- `Analysis/Text Analysis/eval/protocols/20260805_v2_prompt_calibration_and_model_comparison.docx`: expert-review record naming Yelena Ionova and documenting FDA-system taxonomy, patient-risk scenarios, contamination split, scope/repeat/investigation wording, scenario/rationale guards and development/model selection. Early estimates are development context, not additional validation.
- `Analysis/Text Analysis/eval/results_and_notes/20260902_human_eval_round1_findings_and_fixes.md`: September development disagreements, systemic-severity exception, exclusivity fix, named market-complaint distribution rule, scope template example, and September 4 amendments for data integrity and classified-area environmental monitoring.
- `round2_test_retest.csv`: amended fields are patient risk, confirmed contamination, contamination-control risk and data integrity.
- `01_extract_observation_signals.py`: AST-decoded provider templates, output schemas and delivery; `_validate` source checked for categorical/Boolean coercion, contamination exclusivity, quote presence with whitespace normalization, and patient-risk rationale/scenario checks. Quote clearing does not remove a label.
- `02_aggregate_fei_features.py` and `vai_signal_validation/02_vai_signal_model.py`: within-inspection denominators, 17 feature names and actual definitions, co-occurrence at inspection rather than observation level, template-based historical repeats. The historical `joint_contamination_labcontrols` column actually means Laboratory Controls + Facilities and Equipment. Existing paper table labels already use that meaning; no numerical result changed.

## Figure example

FEI 3005208599, inspection 2024-01-18, observation 6, Redica RDO100186934. Excerpts are exact source substrings after whitespace normalization. Displayed model outputs are verified against the existing CSV: QualitySystem, Moderate, repeat flag True. They are presented as recorded model labels, not adjudicated truth. The example shows the explicit narrative-repeat field; the selected inspection features separately include a template-matching repeat measure.

## Regulatory sources

- FDA Compliance Program 7356.002, issued 16 September 2022, implementation 17 October 2022: https://www.fda.gov/media/75167/download . Verified six-system drug-manufacturing organization on pages 11-12. Earlier project notes call this QSIT, but the manuscript uses the drug-manufacturing program name rather than the medical-device QSIT label. Bibliography key `FDA7356002`.
- FDA final guidance, December 2018, Data Integrity and Compliance With Drug CGMP: Questions and Answers: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/data-integrity-and-compliance-drug-cgmp-questions-and-answers . Supports the reliability/accuracy construct, not endorsement of every study boundary. Bibliography key `FDADataIntegrity2018`.

The study-specific severity, scope, inferred causes and patient-risk pathways are distinguished explicitly from official FDA ratings and causal/patient-harm determinations.

## Prompt identity and delivery

The exported UTF-8 strings preserve the available decoded source. Their PDF transcription normalizes typography. The exporter uses a restricted AST decoder rather than importing/executing analysis modules. Provider prompts share conceptual definitions but differ in layout, elaboration and delivery. The Anthropic path uses forced tool output; OpenAI uses strict JSON schema. The comparison evaluates complete configurations.

The archive is a current-source snapshot. The extraction rows have model/version identifiers but no prompt-content hash. It therefore cannot establish byte identity with each historical run. The original code/deposition/frozen-manifest TODOs remain. No new manuscript TODO is introduced by this work.

## Verification

All 978 pre-existing analysis/data files in the recorded hash set are unchanged. All prior manuscript TODOs are retained, all 34 cited keys exist, and previous bibliography entries form an unchanged prefix. The prompt source/file hashes resolve. PDF compilation and visual review are recorded in CHANGES.md.
