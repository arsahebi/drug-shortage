# Citation and document-access checks, 20 October 2026

This is an editorial source check, not a new model benchmark or a completeness estimate. No analysis inputs, result files or analysis code were edited. The manuscript now distinguishes (1) the final inspection classification, (2) the CFR reference plus standardized short/long citation text, and (3) the facility-specific observation body.

## Local files inspected

- `Data/14 - FDA - Inspection/raw/Inspections Details.xlsx`: 341,971 data rows, 15 fields; classification and inspection metadata.
- `Data/14 - FDA - Inspection/raw/Inspections Citations Details.xlsx`: 280,705 data rows, 8 fields; CFR reference plus short/long descriptions. Workbook dimensions and headers were inspected; the full corresponding facility-filtered CSVs below were read for the document comparison.
- `Data/14 - FDA - Inspection/processed/inspection_details_filtered.csv`: 893 records.
- `Data/14 - FDA - Inspection/processed/citation_details_filtered.csv`: 917 records.
- `Analysis/Text Analysis/step00_redica_483_observations.csv`: 1,067 observation texts.
- `Data/07 - Redica/raw/Valisure14_FDA_483_Observations_WL_Deficiencies_OSU.xlsx`: source workbook, including its data dictionary and observation-text field. Confirmed the training example below directly in the supplied workbook, not just in a model output or vendor summary.
- The historical `20260315_483_vs_citation_verification.py` was read for context; it was not run or edited.

An exact FEI/date join between the filtered citation file and the observation corpus finds 87 overlapping inspections and 400 observations. These descriptive join counts are not an adjudicated linkage, a coverage comparison, or manuscript results. No one-to-one observation/citation match is assumed. Different populations, dates, manually prepared forms and availability rules prevent treating row-count differences as completeness rates.

## Examples supporting the revised prose


### FEI 3005208599, 2024-01-18, observation 6 (RDO100186934)

CFR: 21 CFR 211.25(a). Short description: Training , Education , Experience overall. The citation long description exactly matches the observation opening after whitespace/case normalization.

Standardized opening: Employees engaged in the manufacture and processing of a drug product lack the training required to perform their assigned functions.

Narrative evidence: missed annual GMP training in 2023; new lyophilizer operators were trained to clean contrary to the SOP; the text explicitly identifies the observation as a repeat from the October 2019 inspection. This supports the Introduction example and the use of an explicit repeat-finding flag.


### FEI 3004453700, 2023-06-30, observation 3 (RDO100176119)

CFR: 21 CFR 211.100(b). Short description: SOPs not followed / documented. The citation long description exactly matches the observation opening after whitespace/case normalization.

Standardized opening: Written production and process control procedures are not followed in the execution of production and process control functions and documented at the time of performance.

Narrative evidence: a described production practice is explicitly called a repeat from the 2022 inspection. The standardized SOP statement alone lacks that history.


### FEI 3005669319, 2019-06-11, observation 2 (RDO100034766)

CFR: 21 CFR 211.160(b). Short description: Scientifically sound laboratory controls. The citation long description exactly matches the observation opening after whitespace/case normalization.

Standardized opening: Laboratory controls do not include the establishment of scientifically sound and appropriate sampling plans and test procedures designed to assure that components, in-process materials and drug products conform to appropriate standards of identity, strength, quality and purity.

Narrative evidence: an original out-of-specification result was invalidated after passing retests, and the batch was released. The standardized laboratory-controls statement does not contain these case-specific facts. This example was inspected as corroboration; it is not the Introduction illustration.


## Access and FOIA claims

- FDA describes the standardized statement followed by specific conditions, with multiple standardized citations possible for a CFR reference: https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/inspection-references/inspectional-observations-and-citations
- FDA's reading room explicitly posts selected records and states that not every Form 483 or EIR is posted. EIRs are therefore described as absent from the study dataset, not universally unavailable: https://www.fda.gov/about-fda/office-inspections-and-investigations/oii-foia-electronic-reading-room
- FDA states that Form 483 requests generally process faster than EIR requests. The same page's 18-24-month estimate concerns medical-device approval records and must not be applied to Form 483s: https://www.accessdata.fda.gov/scripts/foi/FOIRequest/index.cfm
- FOIA.gov states that response time depends on complexity and backlog: https://www.foia.gov/how-to.html
- No current official, generally applicable turnaround for Form 483 requests was established. No fixed waiting period or unsupported delay estimate was added to the manuscript. General agency-wide statistics and vendor estimates would not establish document-specific turnaround for this corpus.
- Redica's dated 21 August 2023 methodology description states that it requests documents through FOIA and converts them to searchable text: https://www.redica.com/resources/post/how-redica-systems-goes-further-than-the-fda-data-dashboard . This is supplier-reported acquisition practice, consistent with the author's provenance account; individual FOIA request histories for this corpus were not supplied.

## Scope of the revised claims

The study evaluates extracted narrative signals and compares them with inspection classification. It does not provide an empirical citation-only benchmark. A sentence in Discussion now makes the remaining comparison explicit. The Introduction names the outcome concepts in plain language; dataset names remain in Results/Methods. Laboratory tests are not labeled a universal or facility-attributed ground truth. The post hoc product-defect sentence was removed from Introduction at the author's request; its disclosures remain in Abstract, Results and Discussion.
