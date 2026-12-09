# Measurement-specification snapshot

Exported 20 October 2026 by `../export_measurement_specification.py`, using AST decoding rather than importing the analysis module. No model or API is called. These files document the currently available source. Historical output rows identify model/version but lack a prompt-content hash; this snapshot is not asserted to establish byte identity with every historical run. The manuscript's frozen-reproducibility-manifest TODO remains open.

- `anthropic_v2_fixed.txt`: decoded fixed rules block.
- `anthropic_v2_observation_template.txt`: variable block with unfilled observation/CFR placeholders.
- `openai_v2_expanded_template.txt`: provider template with the patient-risk rule expanded and observation/CFR placeholders unfilled.
- `anthropic_v2_tool.json`, `openai_v2_schema.json`: actual provider output constraints decoded from source.
- `provider_delivery.json`: system strings, configured output limit and delivery descriptions.
- `postprocessing_source_excerpt.py.txt`: source excerpt for coercion/checks, not a standalone runnable program. Regex constants remain in the identified analysis source.
- `prompt_transcription.tex`: readable PDF transcription, with normalized typography. The UTF-8 text files preserve decoded source strings.
- `manifest.json`: SHA-256 hashes of source and exported files.

Models share conceptual field definitions but receive different prompt layouts, elaborations and output formats; their comparison does not isolate model choice under byte-identical input strings. The full prompts include their existing worked examples and calibration instructions.

The research field and 17-feature dictionaries are in `../supplementary_measurement_specification.tex`. The historical `joint_contamination_labcontrols` column means Laboratory Controls + Facilities and Equipment in the implementation. It does not require a confirmed-contamination flag. The paper's existing table labels already use the implemented meaning.
