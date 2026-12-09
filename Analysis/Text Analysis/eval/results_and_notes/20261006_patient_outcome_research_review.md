# Research review: inspection text, product quality, and patient outcomes

Date: October 6, 2026. This is a research recommendation and data audit, not a new fitted model or a revision to the manuscript. Existing analysis scripts and results were left unchanged.

## Recommendation

The strongest next addition is **independent, product-specific laboratory validation of a small set of text-derived defect mechanisms**, followed by a narrower patient-outcome analysis matched to those mechanisms. The current broad question—whether a facility's generic text features predict any rise in serious reports or switch-associated utilization after inspection—combines several different questions. Its null results do not yet cleanly answer whether the text identifies defective products or clinically consequential defects.

Use three separately evaluated links:

1. **Measurement:** does the extraction correctly identify a documented defect mechanism, the affected product, and evidence of distributed-product exposure?
2. **External quality validity:** does that mechanism correspond to independently measured quality deviations in the same product from a defensibly linked manufacturing facility?
3. **Patient relevance:** among patients receiving that exact product, does a prespecified, plausible outcome differ in the expected direction?

Success on links 1 and 2 would strengthen a paper about quality surveillance even if link 3 remains inconclusive. Success on two separate associations does not establish mediation, identify the same lots used by patients, or prove that a manufacturing finding caused harm. The present data cannot support those claims.

I would prioritize a dated metformin pilot, then a broader dissolution study across the five APIs with measurements. Retain corrected FAERS and MarketScan analyses as prespecified secondary evidence. Do not select the best existing classifier, endpoint, feature restriction, or threshold as the new primary result.

## What I reviewed

The review covered the current Redica loading, LLM extraction, FEI aggregation, human and model evaluation workflows; the inspection-centered FAERS/MarketScan pipeline; its tabular outputs; the text-analysis manuscript, generated tables, drafting notes, expert feedback, and exemplar paper; and related Redica, FAERS, ProPublica, DailyMed, Valisure, MarketScan, recall, shortage, MQRI, and metformin materials. Archived text-analysis scripts and figures were inspected to distinguish superseded results from the current pipeline. The [accompanying inventory](20261006_review_file_inventory.csv) records 299 files under `Analysis/Text Analysis` at the time of review; 105 plots were inspected through contact sheets.

This was a focused review of the requested research and its dependencies, not a claim to have read every raw FAERS record, every unrelated manuscript version elsewhere in `Paper`, or every page of the vendor data dictionary. The report-level FAERS audit scanned the relevant application subset of the processed source. Large tabular files were examined programmatically. The inventory documents file identity, size, and structure; inclusion in it alone does not mean every byte was read semantically.

## What the existing results actually show

These values come from the currently saved CSVs. They describe different samples and, in the fair-baseline analysis, a different outcome implementation and feature set. They are not interchangeable estimates.

| Analysis | Inspections | Text LR AUC | Text RF AUC | Interpretation |
|---|---:|---:|---:|---|
| Main FAERS, ProPublica ANDA panel | 143 | 0.552 | 0.647 | Some exploratory RF discrimination; attribution and outcome audits remain necessary |
| FAERS, known FDA classification, same-row comparison | 123 | 0.592 | 0.565 | FDA three-class AUC is 0.527 for both models; incremental benefit has not been tested with a valid paired comparison |
| FAERS, product-system restriction | 119 | 0.562 | 0.583 | Current outputs do not reproduce the manuscript's lower-variance RF story |
| CCAE peer-adjusted abandonment | 70 | 0.531 | 0.491 | Near chance, but the adjusted numerator currently has invalid negative component counts |
| CCAE ER change, all systems | 70 | 0.623 | 0.585 | Exploratory and unstable across sample choices |
| CCAE ER change, restricted systems, common FAERS/MS sample | 47 | 0.429 | 0.537 | Does not support a robust ER result |

The 143-row FAERS analysis represents 65 facilities. The 70-row CCAE analysis represents 36 facilities. Millions of prescription switches improve precision within facilities; they do not create millions of independent manufacturing-quality comparisons. Fitting 14–17 generic text features, several classifiers, and many outcome variants to these panels creates substantial selection and estimation uncertainty.

The within-VAI continuous associations did not survive the stated multiple-testing correction. A failure to reject at this size does not establish that VAI text is uninformative. Conversely, nominal associations or an AUC above chance do not establish patient-harm validity.

## Corrections needed before interpreting patient nulls

### 1. MarketScan adjusted stops are not currently a valid event count

`vai_signal_validation/01b_build_marketscan_outcomes.py` computes:

`adj_stops = n_stops - n_stops_dose_change - n_coverage_ended`.

After the current acute-drug exclusion and removal of 2024Q4, this is negative in **2,067 CCAE manufacturer-product-quarter rows** and **1,131 MDCR rows**. Fifty of the 70 eligible CCAE inspection windows contain at least one affected component row; 27 of 37 MDCR windows do too. This is not confined to irrelevant raw records. The CCAE component rows feeding eligible windows include 244 negative rows among 2,827 unique cells.

This demonstrates that the delivered counts do not support the subtraction as implemented. It does not by itself identify whether the producer's definition, overlapping exclusions, differing risk sets, or local interpretation is responsible. For example, insurance loss and dose change might overlap, or coverage loss may count all switches rather than only stopped switches. A nonnegative inspection-level sum can conceal invalid component counts.

**Required correction:** obtain a joint cross-tabulation or directly produced count of eligible switches and eligible stops. Define mutually exclusive disposition categories and a continuous-pharmacy-enrollment risk set, or a clearly specified censoring method. If the estimand conditions on observable follow-up, the denominator must also reflect that risk set. Do not silently clip negative counts to zero. Resolve the very different switch totals in the manufacturer and FEI deliverables before choosing either as authoritative.

The documentation's self-comparison language also overstates control of confounding. The same patient can change insurance, pharmacy, adherence, health status, or cost around a switch. ER counts before/after a switch provide a temporal contrast, not automatic randomization of manufacturer exposure.

### 2. FAERS report versions are being counted as separate events across quarters

The relevant serious-report subset contains 62,214 rows, **61,838 distinct primary IDs but 55,225 distinct case IDs**. There are 5,268 cases with multiple primary IDs and 6,613 excess report versions relative to one record per case. Within-quarter primary-ID deduplication does not eliminate case follow-ups arriving in later quarters.

The current quarter is the quarterly source release; it is not consistently adverse-event onset. Event dates are present in about 33% of this serious subset, and complete eight-digit dates in about 29%.

**Required correction:** construct a case history across quarterly files. Count a case once for an onset/initial-report outcome; use a specified case-version rule for attributes. Distinguish event date, initial FDA receipt date, and data availability date. For prospective prediction, do not use future case updates as if they were available at the inspection. Report onset-date coverage and sensitivity to initial receipt dates.

FAERS remains a spontaneous-reporting system. Reports do not supply a clinical incidence denominator or establish causation. FDA explicitly describes duplicate, incomplete, and reporting-related limitations in its [public dashboard FAQ](https://fis.fda.gov/extensions/FPD-FAQ/FPD-FAQ.html). Dividing national reports by Medicaid-only utilization does not solve the population mismatch.

### 3. The claimed single-facility attribution is conditional on a filtered map

`Data/08 - Valisure/processed/20260930_build_propublica_anda_faers.py` restricts to text-covered facilities before calculating sharing counts and further removes ambiguous NDC links before counting facilities per ANDA. Consequently, a site can appear unique because another linked site was excluded from the analysis.

Of 241 ANDAs treated as single-site by the selected map, **32 have multiple linked FEIs in the full ProPublica source**. This affects 78 of the 578 selected NDCs and involves 20 selected sites. These are attribution ambiguities, not proof that all 32 have multiple contemporaneous finished-dose factories: some links may be API suppliers, packagers, or historical sites. The API flag is too incomplete to settle this automatically.

**Required correction:** assess uniqueness in the complete source first, adjudicate establishment role and relevant dates, and only then restrict to the text sample. Maintain an explicit ambiguity/exclusion log. An approved manufacturing site is not proof of which site made an individual dispensed lot. Equal allocation across linked sites is a sensitivity assumption, not an unbiased factual attribution.

For MarketScan, audit disagreements across the existing bridges instead of assuming that the first successful source is correct. The current majority of switches lack a usable bridge even before text coverage is imposed: about 54.5% of nonacute CCAE switches and 53.8% of MDCR switches are bridged.

### 4. The FAERS target and follow-up are inconsistent

The main model compares sums with missing quarters filled as zero; the fair FDA comparison compares means over available quarters. **Eight of 143 eligible labels change** between these definitions. The manuscript methods currently describe the mean-based definition. The scripts also use 17 versus 14 text features, respectively.

Only 82 of the 143 rows have nonnull counts in all eight pre/post quarters. That does not mean the other quarters are all missing observations: the source is sparse, so some absent records may be verified true zeroes. Rebuild an explicit facility/application/quarter observation grid, distinguish true zero, unlinked product, uncovered period, and missing data, and require an administratively observable follow-up period. Ten eligible inspections extend past the FAERS source end of 2026Q1 when a full four-quarter post-window is requested.

A pre/post comparison does not cancel changing product mix, exposure volume, or reporting intensity merely because the FEI is the same. Treat baseline reporting as a predictor or explicitly adjust comparable product exposures rather than calling the binary rise a size-free harm measure.

### 5. The inspection date is not necessarily when the defect began

A facility can be bad before and after an inspection, producing no rise. Inspection can trigger remediation and reduce subsequent risk. Serious-event reporting can respond to publicity, recalls, or regulatory action. A defect discovered in 2023 may concern batches made much earlier. These possibilities can attenuate, reverse, or obscure the proposed association; the present results cannot determine which occurred.

Separate two estimands: **the level of product-specific outcome risk associated with a documented defect**, and **change following detection or remediation**. Use historical dates inside the observation where available. Do not choose between level and change by whichever produces the smaller p-value. For a prospective comparison, align the information-availability time of text and FDA classification. FDA's final classification also incorporates other information and corrective responses, as explained in its [classification guidance](https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/inspection-basics/inspection-classifications).

## The strongest feasible new study: text mechanisms against laboratory measurements

### Feasibility from your existing files

The all-drug processed Valisure file contains **676 rows but 619 unique sample IDs**. The raw testing workbook contains 619 unique samples. The increase is facility-link fan-out: 43 samples have two to five listed facilities, creating 57 additional rows. There are 140 samples without a facility link and 436 with one listed facility. A sample repeated through a crosswalk must not become several independent laboratory observations.

A conservative provisional join, excluding every sample with multiple listed FEIs and requiring a text inspection before January 2023, gives **283 unique samples at 75 FEIs**. Of these, **101 samples at 30 FEIs have dissolution measurements**, across bupropion, metformin, metoprolol, pantoprazole, and tacrolimus. These are feasibility upper bounds, not a finalized analysis cohort: exact product, role, history, inspection age, and assay protocol still require review.

There is a better dated starting point than the all-drug combined file alone suggests. The revised workbook `Valisure_2024_raw_prices_20260728_f1-and-formulation_20260813.xlsx`, sheet `2024 Testing Data`, contains **68 metformin samples with intake dates**, November 30, 2023–April 12, 2024. Joining by sample ID gives **35 unique samples at 17 single-listed FEIs with an earlier text snapshot**, including **16 dissolution-tested samples at 11 FEIs**. This pilot is small. Its inspection-to-intake gaps range from 132 to 2,086 days; the median is 326 days. Old inspection evidence must be handled explicitly. Intake date improves sequencing but is not manufacture date or proof of the date the defect arose.

The workbook labels the dissolution measure **f1 (difference factor)**; recorded values are fractional-looking, such as 0.206. Confirm its scale, formula, reference product, media, time points, unit-level variability, and release formulation with the assay provider. Do not confuse it with f2 or apply a regulatory threshold without checking applicability and scaling. FDA's [dissolution guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/guia-para-la-industria-pruebas-de-disolucion-de-formas-de-dosificacion-oral-solidas-de-liberacion) distinguishes difference and similarity factors and specifies conditions for profile comparison. A profile difference is not by itself a demonstrated clinical bioequivalence failure.

### Improve the text variables around mechanisms

Re-read or re-extract the existing 1,067 observations with a compact, auditable schema. Preserve the current features for reproducibility, but add:

| Text mechanism | Independent quality endpoint | Plausible patient endpoint, conditional on product and available data |
|---|---|---|
| Dissolution, potency, content uniformity, stability OOS; unreconciled investigations involving these | Same-product dissolution profile or potency measurement | Prespecified switchback/nonpersistence; validated loss-of-efficacy or excessive-effect outcome appropriate to that drug |
| Chemical impurity, solvent, elemental contamination; specific process or test failures | Matching measured impurity, with assay-specific detection limits and intake dose | An outcome matching the toxic mechanism and latency; often unavailable in a short claims window |
| Confirmed sterile contamination or documented sterile-process failure | Sterility/microbial measurements or adjudicated quality event in the affected injectable | Hospital acquisition and administration-linked infection outcomes; outpatient oral-pharmacy data are insufficient |
| Laboratory data integrity/investigation failures without a named defect | Secondary predictor across independently measured components | No universal clinical endpoint; distinguish process weakness from a demonstrated released-product defect |

For every positive extraction, record the supporting span, named ingredient/product, route/form/strength, lot or period, API versus finished-dose operation, confirmed versus potential defect, and whether the product was distributed. Allow “not stated.” A finding in a precommercial qualification batch and one in a released market batch should not have the same patient-exposure meaning.

Use two or three prespecified mechanism indicators as the primary predictors, not another large composite selected against the outcome. Adjudicate a held-out set with a second qualified reviewer; report precision and sensitivity for rare positive mechanisms. Round 1 helped tune the rules, so it is development evidence. Round 2 is still pending. Cross-model agreement and repeatability do not replace correctness against expert labels.

Two current feature definitions warrant special attention:

- `joint_contamination_labcontrols` actually records laboratory-system and facilities/equipment-system co-occurrence, not the contamination flag. Its name invites an incorrect mechanistic interpretation.
- The product-system restriction drops Facilities/Equipment, potentially removing HVAC, sterilization, and aseptic-process evidence central to sterile products. Restrict by the affected product and mechanism, not a universal list of inspection domains. Category shares also change when unrelated observations enter the denominator; examine presence/count and observation-volume sensitivity.

### Build and analyze the laboratory cohort

1. One record per actual tested sample/lot, with a separate linkage table. Exclude or explicitly model unresolved site ambiguity; do not duplicate outcome observations across candidate FEIs.
2. Recover intake/test dates by sample ID, obtain manufacture dates where possible, and link only a prior eligible text snapshot. Define the permissible inspection age before looking at association results. Without defensible dates, call the broad study cross-sectional rather than prospective.
3. Match ingredient, route, release form, strength, ANDA, and finished-dose site where documented. Adjust within exact product or an assay-comparable product stratum; do not compare raw dissolution deviations across unrelated formulations.
4. Use individual assay components as primary outcomes. The DoD Drug Score repeats within product/labeler/strength cells and is not an independent lot measurement on every merged row. Confirm its construction before using it even secondarily.
5. Preserve `<LOQ`, `<LOD`, and not-tested as distinct states. Current numeric conversion discards below-limit values. Obtain assay-specific limits and use censoring-aware analysis or transparent bounded sensitivity analyses. The metformin pipeline's use of the minimum observed concentration as an inferred LOQ is not a laboratory validation of that limit.
6. Fit a deliberately small model with product adjustment and facility clustering. Start with an interpretable effect size and interval for the prespecified text mechanism. Compare a baseline containing FDA class, inspection age, and product information with that baseline plus text on identical observations. With only 11 dated dissolution facilities, regard metformin as a feasibility/descriptive pilot; do not promise a validated predictor. Broader prospective generalization needs more independent facilities and an untouched sample.

The lab study should answer whether the text has external quality validity. It should not be sold as direct patient-outcome validation. Nevertheless, it would provide substantially clearer construct evidence than a facility-to-all-serious-report correlation.

## A better patient-outcome study

### Use the existing MarketScan collaboration, but change the unit and target

`Qual_Score_Explained.pdf` reports approximately 87% within-product pairwise discrimination against laboratory flags for a composite claims/manufacturing score. That is a different estimand from inspection-centered outcome change, so your current null does not directly contradict it. It is also not an independent patient-harm endpoint: the composite includes a 14% API-manufacturing component, and the document says weights were chosen by grid search and the 300-switch threshold heuristically. The local files do not establish an untouched validation sample for those choices. Obtain the producer's code, development/validation separation, laboratory flag definition, and uncertainty calculation before borrowing that accuracy claim or treating the composite as an external patient outcome. Prefer the corrected patient-behavior components themselves for this study. Its pre-2022 claims versus 2023–2024 laboratory comparison additionally assumes persistence of product quality across time.

After resolving the stop-count definitions, request analysis at the **exact product × attributed destination manufacturer/site × quarter** level, preserving origin manufacturer and pharmacy/plan information where feasible. The underlying producer should perform patient-level work; the local aggregate extracts cannot reconstruct patient histories or clustering.

The primary question should be: among stable users switched to a given exact product, is subsequent observable nonpersistence or a clinically validated drug-specific outcome associated with a previously documented matching text mechanism, relative to comparable switches into other suppliers? It is not simply whether a plant's annual outcome increased after its inspection.

Specify stable use before switching, sufficient continuous enrollment, follow-up, dose changes, and competing/censoring events before fitting. Use direction of the switch, switchback to the origin manufacturer, and repeated switches. A candidate endpoint is greater nonpersistence after a dissolution/potency-linked destination product; it measures treatment behavior and is not itself proof of physiological harm. Cost, pill appearance, shortages, and pharmacy policy can also explain it.

For acute clinical outcomes, have a clinician review and validate the diagnosis algorithms. A generic fixed ICD prefix list and facility-header-only coding are not a validated clinical phenotype. Keep metoprolol IR/ER, metformin IR/ER, bupropion release formulations, and oral/topical tacrolimus separate. Metformin hyperglycemic crises are uncommon and multifactorial; tacrolimus rejection has major clinical confounders. More direct biomarkers such as HbA1c or tacrolimus trough levels would require linked clinical data not currently available locally.

Do not expect nitrosamine-related text to correlate with 90-day ER visits. FDA describes risk in terms of exposure above acceptable levels over long periods in its [nitrosamine information](https://www.fda.gov/drugs/drug-safety-and-availability/information-about-nitrosamine-impurities-medications). A negative acute result would not test that mechanism well.

Use exact-product and calendar comparisons, baseline outcome history, and relevant patient/pharmacy/plan adjustment. Exclude peer comparators from the same physical supplier when estimating a supplier contrast. A within-facility analysis can help only when repeated observations and changing text exposures provide identification; fixed facility effects cannot identify a completely time-invariant facility text attribute.

Use binomial-type models only for valid nonnegative stop counts out of a consistent eligible-switch risk set. ER encounter counts can exceed the number of patients/switches and need an appropriate count/rate model with observed person-time and patient dependence, rather than an assumed binomial denominator. Avoid turning every continuous contrast into “rise > 0”: small imprecise changes and large changes should not become equivalent labels.

Predefine a falsification outcome unrelated to the defect mechanism, pre-switch association checks, origin-versus-destination checks, and comparisons with stable nonswitchers. A successful destination contrast plus appropriate falsification results is stronger evidence than a single overall correlation, but remains observational. CCAE and pre-break MDCR can test transport across populations; treat the documented MDCR vendor/formulary break as a comparability problem, not a drug-quality change.

### Draft request to the data producer

This request has not been sent:

> Please clarify whether `n_coverage_ended` is a subset of `n_stops`, whether it overlaps `n_stops_dose_change`, and whether all three counts use the same switch denominator. The currently applied subtraction produces negative counts. Please supply either the joint stop × dose-change × coverage table or directly computed eligible switches and eligible nonpersistence counts, with mutually exclusive exclusions and complete follow-up. Please also reconcile the FEI and manufacturer switch totals; document pharmacy-benefit enrollment, vendor-era coverage, switch direction, and stable-use requirements; distinguish visits from unique patients with visits; and provide exact-product origin/destination comparisons with patient-level dependence, baseline clinical use, pharmacy/plan, and cost handled in the producer's analysis. For quality linkage, we need NDC-specific counts and an audited time-relevant finished-dose-site map, not just a current labeler-to-plant assignment.

### Keep FAERS as secondary pharmacovigilance evidence

After case-version and attribution repair, link reaction terms to the prespecified mechanism and exact product where possible. The current outcome merges all serious reports and the local construction does not use reaction terms. A clinician-adjudicated MedDRA concept list can improve relevance, but a “drug ineffective” report is still not diagnostic of manufacturing failure. Examine within-product reporting composition or disproportionality with appropriate comparators and sensitivity to reporting publicity. Label the endpoint as reported events, not population harm incidence.

## Validation and statistical claims

Freeze one cohort, one outcome definition, one feature set, and one primary model before the next confirmatory analysis. The already explored outcomes, minimum-switch thresholds, lag choices, and feature restrictions belong in the exploratory record. Evaluate prospective temporal performance and generalization to independent facilities; when applications or parent firms share products and outcomes, account for those dependencies as well as FEI.

The current one-sample t-tests over five cross-validation AUCs do not provide reliable primary significance evidence because fitted models have heavily overlapping training samples. “Text is significant versus 0.5 and FDA is not” is not a test of their difference. Compare paired predictions on identical held-out observations, with facility-aware uncertainty and a declared resampling/training procedure. A bootstrap of fixed out-of-fold predictions estimates conditional test-sample uncertainty; it does not capture all training and feature-selection uncertainty. An untouched holdout or resampling of the complete training process is needed for broader claims. The statistical issue is discussed in [Benavoli et al., JMLR](https://www.jmlr.org/papers/volume18/16-305/16-305.pdf).

Similarly, row-level shuffling ignores repeated-site dependence. Raw-count Spearman correlations can reflect between-facility scale. Multiple-testing correction does not remove either issue. Estimate cluster-aware uncertainty, keep a small prespecified family, and report effect sizes and practical limits. Before requesting a much larger patient extract, simulate precision/detectable effects using the actual number of facilities, product strata, event frequency, and exposure distribution.

The paper's primary comparison should be a realistic baseline—product, calendar, exposure/baseline outcome, inspection history, and FDA class—versus that same baseline plus text. FDA classification alone is an informative regulatory comparison but not a complete risk-prediction benchmark. The 483-selected sample also restricts the spectrum of inspections; the 123 known-class rows contain 87 VAI, 26 OAI, and 10 NAI inspections, so findings do not generalize to all FDA inspections.

## Alternatives and manuscript implications

If product-linked laboratory validation is infeasible, a broader independently adjudicated quality-event cohort is preferable to another unconstrained patient endpoint search. Recalls linked to actual manufacturing sites and specific quality reasons are a possible endpoint, but the current 14-drug/text-overlap panel has only two recall events; it cannot support a credible prediction claim. Expand the product universe only with an appropriate site/product attribution design and deduplicate recall episodes. Warning letters and import refusals are regulatory outcomes, not patient outcomes. FDA [Field Alert Reports](https://www.fda.gov/drugs/surveillance/field-alert-reports) concern distributed-product quality defects and could be valuable, but access to a suitable dataset has not been established.

Drug-level shortages should not be copied to every associated site and treated as independent site outcomes. They can be a separate supply-risk study with a defensible attribution model, not a substitute proof of patient harm.

Several manuscript items need reconciliation before a submission:

- The RF product-system result in the manuscript/generated robustness table is 0.639 with SD 0.073; the current CSV is 0.583 with SD 0.153. The all-system CSV is 0.647 with SD 0.065. The stated reduction in variance is not supported by these current files.
- `generate_manuscript_tables.py` points to `Data/99 - Outputs - Text Analysis`, which does not exist in the current workspace. Table comments refer to that old location. Regenerate from an explicitly frozen current result bundle rather than mixing generations.
- Methods describe means, while the main model uses zero-filled sums. The fair-baseline and main scripts also use different feature sets.
- The abstract names two corrected lag findings; the body/table name three. The source CSV has rounded p-values, so retain full precision when regenerating the correction. All are raw-count, unclustered exploratory findings.
- The manuscript says MarketScan results are not part of the paper and that an extract was requested. The October 6 analysis is newer and needs a clearly marked exploratory update after the numerator audit.
- The “VAI-only” main configuration is actually a never-OAI grouping of eligible records, including other/unknown classes; the exact VAI probe is separate. Do not conflate them or use future OAI status in a prospective label.
- Earlier drafting/literature notes make claims that no longer follow from the corrected design, including causal harm language, transitive correlations, and definitive product-system superiority. Do not carry those claims forward.

The exemplar [Li et al. paper](https://www.nature.com/articles/s41746-026-02353-7) is useful as a model for separating expert validation of extraction from exploratory downstream applications. Its downstream findings are not a template for treating this dataset's classifier AUC as clinical validation.

A defensible immediate framing is: **an expert-validated method for extracting manufacturing defect mechanisms from inspection text, with independent product-quality validation and exploratory patient-outcome analyses**. A possible title after those steps is “Product-specific quality signals in FDA inspection text: extraction validation and links to independent drug testing.” If external validation is not completed, narrow the claim accordingly.

If the target journal requires demonstrated clinical benefit or patient harm, the current local data are insufficient to promise that contribution. That would require a better patient-exposure design or a clinical/purchasing partner able to link products and lots to outcomes. The next analysis should improve identifiability and measurement, rather than be chosen because it might be significant.

## Recommended work order

1. Freeze the current scripts/outputs and document all explored analyses; reconcile manuscript provenance.
2. Resolve MarketScan risk sets and FAERS case history; audit the full, role-specific facility map.
3. Complete held-out extraction validation and blinded mechanism/product annotations.
4. Build the dated metformin laboratory pilot; obtain missing dates and assay documentation for the broader dissolution cohort. Produce a sample-flow table before fitting.
5. Assess estimable contrasts and precision. Fit the small prespecified external-quality model if there is adequate independent variation; otherwise report the feasibility limit and collect more matched observations.
6. Obtain the corrected, product-specific MarketScan analysis from the producer; retain FAERS as secondary reporting evidence.
7. Rewrite the paper around the evidence actually obtained, including null or imprecise results. An independently validated quality signal is a substantive contribution; patient-harm prediction remains a separate empirical claim.
