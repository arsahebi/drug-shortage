# Form 483 manuscript for npj Digital Medicine

The active advisor Article source is `manuscript_483_text_patient_harm.tex`; it uses the short outline in `methods/methods_advisor.tex`. The complete entry point is `manuscript_483_text_patient_harm_complete.tex`, which loads the same Introduction, Results and Discussion plus the unchanged full Methods in `methods/methods_complete.tex`. The complete results supplement source is `supplementary_information.tex`; the advisor placeholder source is `supplementary_information_advisor.tex`. PDFs are in `output/pdf/`. Author-action TODOs and PENDING statements are visible in the working draft; it is not yet cleared for submission.

The latest Discussion revision explains public citation details versus Form 483 narratives, defines the still-unperformed citation-only benchmark, and connects the findings to corrective-action follow-up and product-quality surveillance. Its evidence checks and claim boundaries are in `planning/20261021_discussion_evidence_and_flow.md`.

## Build

From this directory:

```sh
python3 build_manuscript.py --assets
```

This regenerates tables and five main and two supplementary vector figures from existing result files, then builds advisor and complete manuscript PDFs, the advisor placeholder supplement, and the separately retained complete supplement with Tectonic. It does not fit analysis models or call LLM APIs. Without `--assets`, it builds the PDFs from existing generated assets. By default, `supplementary_information.pdf` contains unfinished placeholders and `supplementary_information_complete.pdf` retains all completed content. `--complete-supplement` makes the complete supplement the primary supplementary PDF. The advisor main-text supplementary references remain `[placeholder]`; the complete wrapper restores the real references automatically.

Requirements: Python with pandas, NumPy and Matplotlib; Tectonic with access to its TeX resource cache. Build logs, cross-document labels and a formatting-only `references_npj.bib` derivative are kept in `output/build/`. The shared `references.bib` remains the bibliography source; do not edit the generated derivative. Build intermediates are ignored in Git.

## Where things belong

| Location | Contents |
|---|---|
| This directory | Advisor and complete entry points, supplement, bibliography and artifact builders |
| `methods/` | Brief advisor outline and preserved complete Methods |
| `generated_tables/` | Regenerable manuscript/supplement tables |
| `figures/` | Main and supplementary vector figures, PNG previews and source-hash manifests |
| `output/pdf/` | Current main and supplementary PDFs |
| `reference_papers/` | Underlying papers and background sources; literature notes in `notes/` |
| `planning/` | Revision instructions, journal planning, reference audit, publication readiness and move manifest |
| `archive/` | Earlier drafts, INFORMS materials, unused legacy tables and pre-journal snapshot |
| `../../Analysis/Text Analysis/eval/protocols/` | Expert-review and calibration documents |
| `../../Analysis/Text Analysis/project_notes/redica_meeting_202606/` | Redica meeting records and historical presentations |

The approved October 20 journal-revision scope supersedes the October 19 brief's section order and combined appendix layout. The October 19 brief in `planning/` still governs the evidence hierarchy and original result definitions. Older planning documents contain superseded outcome interpretations and must not supply current numbers.

All analysis scripts and result-file locations remain stable. Data scope, outcome definitions and model results were not changed. Read `planning/20261020_publication_readiness.md` for the remaining validation and author decisions.

## Measurement framework and prompt documentation

Figure 1 now illustrates observation text, recorded extraction, agreement evaluation and inspection-level comparisons. `generate_manuscript_figures.py --figure pipeline` updates that figure alone. The linkage diagram (Supplementary Figure S2) shows the product/facility identifiers, FAERS ANDA–FEI linkage and claims/laboratory outcome links. Its boxes contain short prose descriptions. `--figure framework` updates both explanatory figures; `--figure linkage` updates only the linkage diagram. Existing agreement, grade and outcome asset filenames retain their historical numbering; displayed figure numbers follow the manuscript order.

Methods describes the field rationale and implemented procedure. Supplementary Information S8 includes the 11-field dictionary, the 17-feature dictionary, development/provenance notes and readable prompt wording. `measurement_specification/` contains UTF-8 prompt templates, provider schemas, delivery descriptions, source excerpts and hashes. These are current-source snapshots; historical run hashes remain part of the frozen-manifest TODO. The existing build script refreshes the specification via `export_measurement_specification.py`, which parses source constants without importing analysis code or calling a model.

## Reading layout

The working draft places five main figures beside the relevant Results: measurement framework, coding agreement, corpus composition, within-grade variation, and FAERS reporting discrimination. The compact four-model product-defect comparison is Table 1 in Results; the source-summary table is Table 2 in Methods. The linkage diagram is Supplementary Figure S2. The main outcome section uses one SVM display with the original three-category FDA comparator on identical known-grade inspections; all fixed-algorithm comparisons are in Supplementary S11 (Table S33). Historical asset filenames remain stable.

Complete numerical paragraphs for the reporting, restriction, claims and paired laboratory-prediction analyses are retained in Supplementary S3–S6; the main Results summarizes the principal comparisons instead of duplicating every table entry.

`generate_manuscript_figures.py --figure agreement` updates the aligned Figure 2 panels. Existing metrics use the summary CSVs; `agreement_measurements.py` calculates the two-group severity comparison from the retained Claude/GPT observation outputs after validating a complete one-to-one match. The shared rows distinguish the severity recodings. `figures/figure2_agreement_derived_metrics.json` records the new count, denominator, kappa, Wilson interval, contingency counts and input hashes; the same helper supplies Supplementary Table S19.

## Corpus composition figure

`generate_manuscript_figures.py --figure descriptive` generates the inline Figure 3 (`figures/figure3_corpus_profile.pdf` and PNG) from the retained production-model labels. Panels show manufacturing-system categories, severity, all six binary flags and within-system data-integrity shares, including counts and denominators. `figure3_corpus_profile_counts.json` records every plotted count, percentage and the input hash. The corresponding Results subsection explains how these distributions characterize the inputs to inspection-level aggregation; Supplementary Table S21 retains the complete field distributions. The grade and outcome figures appear as Figures 4 and 5; the linkage diagram is Supplementary Figure S2. Historical asset filenames remain stable.

## Grade section and within-VAI comparison versions

The active section introduces two of the 17 signals: Critical-or-Major share and data-integrity share. Figure 4 shows both by FDA classification using the same percentage scale. The subsequent within-VAI paragraph follows data-integrity share into its exploratory FAERS association. Main PDF pages 8–10 contain this section; the FAERS paragraph is on page 10. The full 17-signal table and variance plot are now Supplementary Table S32 and Figure S1 in S10 (pages 40–41). S9 (pages 33–39) retains all tested within-VAI outcomes and sensitivities in Tables S27–S31.

`generate_manuscript_figures.py --figure grade` updates Figure 4 and the supplementary variance plot. `figures/figure4_grade_examples_counts.json` records the plotted group counts, summaries and source hashes. `planning/20261020_grade_section_versions.md` retains the earlier text as Versions A and B and the preceding focused revision as Version C; Version D contains the current concise association wording. The `within_vai()` table-builder function reads retained outputs without rerunning analyses.

## Streamlined reliability display

The reliability Results now occupies main PDF page 5, with Figure 2 on page 6 as its sole display. Both panels use exact agreement and the same twelve row positions: eleven original fields plus the Critical/Major severity grouping used downstream. Three-tier severity is retained only in Supplementary S7. The former main reliability table is now Supplementary Table S24 on page 22; its added three-tier row uses existing held-out and retest values. Complete keyword positive-case/error counts remain in Tables S22–S23. Supplementary S8 field dictionaries are now Tables S25–S26, and S9 comparisons are S27–S31. No extraction or outcome analysis is rerun by these display changes.

## Focused FAERS outcome section and benchmark extension

Main PDF pages 10–12 now contain the within-VAI association and joint-signal FAERS discrimination results. Product-defect reports include any seriousness; they are not a subset of serious reports. Source and term-selection details are in Methods (Table 2, page 18), and additional claims/laboratory results remain in S6. Source coverage is described as a corpus design limit; licensed-source provenance remains documented in Methods.

`generate_manuscript_figures.py --figure outcomes` rebuilds the streamlined Figure 5 from `Analysis/Text Analysis/vai_signal_validation/outputs/20261021_faers_benchmark/benchmark_summary.csv`. The `faers_benchmark()` table-builder function rebuilds Supplementary Table S33. The extension script `16_faers_benchmark_extension.py` and its specification preserve all prior panels and outputs. It adds fixed SVM/gradient-boosting checks, a fair three-category product-system comparison, paired aggregation checks, and supported country/ingredient diagnostics. All four fixed specifications remain reported. SVM was subsequently chosen for the main figure after inspecting the comparison; this exploratory display choice is documented in Results, Methods and the complete supplement.

The current PDFs have 26 main pages, a one-page advisor placeholder supplement, and a separately retained 44-page complete supplement. S11 is on pages 42–44; it includes complete model results and the relocated linkage diagram. `planning/20261021_faers_extension_audit.json` documents the numerical and provenance checks. Existing TODO/PENDING author actions remain visible.

The reporting terminology revision uses “LLM-derived inspection signals” consistently in Results and the explanatory figures. Figure 5 omits a feature count in the legend; the product-system filter leaves some defined columns constant. Table 1 (page 12) gives the four predictive models on the same product-defect sample; `faers_benchmark()` regenerates it as `generated_tables/faers_models_main.tex`. General adverse-event reporting and product-defect reporting remain explicitly distinguished. No analysis is rerun by these terminology/display changes.

Country and ingredient subgroup results, transport checks, scoring methods and the former Table S34 have been removed from both PDFs. The data description retains only the 14-ingredient corpus scope and verified country counts for the complete 98-facility corpus (91 mapped facilities across 12 countries, seven without source metadata). Historical analysis files and output hashes remain intact; they are not manuscript exhibits. The table builder no longer generates a subgroup display.

## Full audit and advisor version, 21 October 2026

`planning/20261021_full_pipeline_audit.md` records the end-to-end numerical audit; `planning/20261021_publication_comparison.md` compares the evidence with the two underlying papers and relevant npj work. Isolated replay outputs, executable audit helpers, a 44-file source inventory, environment versions and diagnostic records are under `Analysis/Text Analysis/eval/audits/20261021/`. All 4,800 current benchmark summaries reproduce. Historical laboratory and single-partition VAI outputs require the original scikit-learn 1.6.1 environment; current workspace 1.9.0 changes grouped folds and some estimators.

The deduplication description now uses the analysis-eligible single-facility population (330,777 report-version–ANDA pairs to 293,507 case–ANDA pairs, 11.3% removed). No fitted outcome result changed. The old individual-label shuffle fraction is explicitly descriptive rather than a valid facility-cluster permutation p value. The audited Cox rounding TODO has been resolved; other TODO/PENDING items remain. Figure 5 now uses SVM consistently across all outcomes and points to Table 1, where all four models are reported. Its selection after comparison is disclosed. The Discussion has been rewritten around measurement usefulness, prior literature, potential research applications and limitations.

## Discussion and SVM display revision, 21 October 2026

Figure 5 now uses SVM for all three outcome rows and the original three-category FDA comparator. Main product-system text/FDA AUCs are 0.702/0.492; the paired all-system SVM text AUC is 0.502. `figures/figure5_outcomes_display_metrics.json` records all six points, intervals, cohort counts and the display-selection disclosure. The four-model table remains unchanged numerically. New literature connections use Hein et al. (2025) and FDA's official quality-metrics page.

`planning/20261021_discussion_and_current_data_priorities.md` explains the revised argument and separates completed edits from analyses feasible with current data. A full-source citation-coverage diagnostic found exact FEI/date candidates for 101/246 corpus inspections and 41/86 outcome inspections. This diagnostic is not a fitted citation benchmark, and unmatched records are not zero citations. Advisor supplementary placeholders and the separately retained complete version remain in place.

## Brief advisor Methods and proposed applications, 21 October 2026

The advisor main PDF now has 18 pages. Its Methods is a short outline of approximately 240 words, including ten gray placeholders for source/linkage details, codebook/prompts, evaluation, statistical procedures, ethics and reproducibility. It retains the essential study logic and omits the source-processing details and Table 2. The full 4,116-word Methods is preserved byte for byte from the pre-revision source; the complete manuscript PDF has 25 pages, including the source table and real supplementary references. Both versions share the current Results and Discussion.

The Discussion now explains the citation-versus-narrative example directly, then develops proposed post-inspection monitoring and corrective-action review applications. It links the potential action sequence to FDA quality-systems guidance, while stating that prevented adverse events, useful lead time and workflow benefits were not demonstrated. The LLM contribution is described through explicit coding rules, structured records, programmatic checks, supporting text and field-specific review needs.

Default outputs are `manuscript_483_text_patient_harm.pdf` (advisor), `manuscript_483_text_patient_harm_complete.pdf` (full Methods), `supplementary_information.pdf` (one-page advisor placeholders), and `supplementary_information_complete.pdf` (44-page complete supplement). Pre-revision sources/PDFs remain in `archive/20261021_pre_brief_methods/`. Earlier page counts and Methods descriptions in this README are historical.
