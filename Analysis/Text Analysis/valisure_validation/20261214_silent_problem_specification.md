# Silent problem test: Valisure 42-drug scores vs 483 text

Written 14 December 2026, before any text signal was joined to a Valisure
result for the 42-drug file. Choices below were agreed with Amirreza in chat
the same day. Every definition and threshold listed here is reported; none is
dropped after seeing results.

Context: the October 2026 analysis (outputs/20261006/) tested 17 text signals
against the first 13 Valisure worksheets on the 98-facility corpus and found
no association that survived Holm correction. This is a larger second test
(42 drugs, 203-facility Redica corpus), not a fresh discovery.

## Question

Among plants FDA rated acceptable (VAI), do products from plants whose 483
findings look like OAI findings fail Valisure testing more often than
products from other VAI plants? Do they fail about as often as OAI plants?

## Data

- Outcome: `Data/08 - Valisure/raw/DoD Final 42 Drug Scores with ANDA and NDC info (2).xlsx`,
  one row per company x application, score 0-100 with signed test deductions.
- Plant link: ProPublica `Data/19 - ProPublica/raw/ndc_fei.csv`, NDC labeler-product to FEI.
- Text: `step01/step02 ..._claudesonnet5_v2_valisure43` (all systems and `_prodsys`),
  grades from `step00_redica_inspections_valisure43.csv` (kept DQA inspections).

## Unit and exposure

- Unit: Valisure product row (drug, company, application) linked to a plant.
- Primary: products whose NDCs map to exactly one plant. Sensitivity: all
  product x plant pairs, products made at several plants included.
- Test date unknown; set to 1 January 2024 for all products.
- Exposure: the plant's most recent kept DQA inspection with a known class
  (NAI, VAI, OAI) and coded 483 before 1 January 2024.

## Signals (product-quality related)

| | Signal | Definition (inspection level) |
|---|---|---|
| S1 | Critical/Major share | share of observations coded Critical or Major |
| S2 | Product-system Critical/Major share | same, among production, laboratory, materials, packaging observations |
| S3 | Patient-risk share | share flagged patient risk |
| S4 | Data-integrity share | share flagged data integrity |
| S5 | Confirmed-contamination share | share flagged confirmed contamination |
| S6 | Product-quality composite | share flagged patient risk, confirmed contamination or data integrity (any of the three) |

## Group A ("silent problem") thresholds

For each signal, a VAI inspection is in group A when its value is at or
above the threshold and above zero. Thresholds come from the text of all
kept graded inspections in the corpus, never from outcomes:

- T1: OAI median of the signal
- T2: OAI 25th percentile
- T3: top third of VAI inspections

That gives 18 definitions of group A. Group B = the other VAI inspections
under the same definition. Group C = OAI. NAI reported descriptively.

## Outcomes

- Primary: product failed any Valisure test (score below 100).
- Secondary: dissolution or dosage failure (performance); contaminant
  failure (carcinogens, toxic elements, talc); score as a number.

## Analysis

- Failure rates for A, B, C (and NAI), per definition.
- Logistic regression of failure on group with drug fixed effects
  (drugs with no variation in the outcome drop out), standard errors
  clustered by plant. Primary contrast H1: A vs B. Descriptive H2: A vs C.
- Unadjusted (drug only) is primary. Country-adjusted (US, India, China,
  other) is reported beside every estimate.
- Country: failure rates by country and by country x FDA class; A vs B
  within India and within the US where counts allow.
- Continuous: each signal per 10 percentage points among VAI products.
- Multiplicity: Holm across the 18 A-vs-B primary tests. Nothing else is
  presented as confirmatory.
- Sensitivity: all product x plant pairs; exposure as the mean of all
  inspections in the 3 years before 2024; NDA products excluded.

Valisure test data carries an expectation of co-authorship for David Light's
team on any paper that uses it.
