# Silent problem: confirmation plan on 41-drug MarketScan data

Written 14 December 2026, before the 41-drug MarketScan files were requested
from Nima (request: Data/20 - Market Scan/20261214_MarketScan_41Drug_Request.docx).
No 41-drug MarketScan data existed when this was written. This plan is fixed;
anything not listed here is exploratory.

## Where the definition comes from

The Valisure 42-drug analysis (valisure_validation, plans 6b73d45 and
571d7f6) tried 18 definitions of a "silent problem" VAI. All 18 pointed the
same way; the strongest, chosen after seeing results, was a product-system
Critical/Major share of at least 50% (+24.5 pp failure, p = 0.019, Holm 0.34).
This plan tests that one definition, unchanged, on an independent outcome:
patient outcomes after switching manufacturers.

## Exposure (fixed)

- Silent VAI: a kept drug-quality inspection classified VAI whose product-
  system observations (production, laboratory controls, materials,
  packaging/labeling) are at least 50% Critical or Major, with at least one
  product-system observation.
- Comparison: all other VAI inspections.
- Text: step01/step02 claudesonnet5_v2_valisure43 files as of commit 8aedc81.
  No re-extraction and no change to the prompt before this test runs.

## Outcome

- Primary: excess ER visit days plus hospital stay days, unfiltered (all
  causes), in the four quarters after the inspection: observed visits among
  patients switching to the plant's product divided by the visits expected
  from other makers of the same ingredient, form, route and strength in the
  same quarter, reported as percent excess.
- Secondary: the drug-filtered version; switch-back to the previous maker
  within 90 days, if Nima provides it.

## Sample

- Plant x product rows linked to the plant through Nima's FEI link (or ours
  where his is blank), with at least 300 switches in both the four quarters
  before and the four quarters after the inspection.
- Inspections whose eight-quarter window lies inside the MarketScan data
  (2016Q1 to 2024Q4).
- Primary sample: products of the molecules that were NOT in the original
  14-drug MarketScan files (Ampicillin, Ampicillin/Sulbactam, Atorvastatin,
  Bupropion, Calcium gluconate, Lisinopril, Magnesium sulfate, Metformin,
  Metoprolol, Metronidazole, Pantoprazole, Potassium chloride, Tacrolimus,
  Vancomycin). Those products were never used in any earlier text-outcome
  analysis, so the primary test is fully held out.
- Secondary sample: all 41 molecules.

## Model

Same form as 18_switch_outcome_association.py: post-inspection excess
regressed on the silent-VAI indicator, the plant's pre-inspection excess for
the same product, and centered inspection year; standard errors clustered by
plant. Two-sided test at 0.05. This is the only confirmatory test.

## Reported alongside, not confirmatory

- Product-system Critical/Major share as a continuous variable (per 10 pp)
  among VAI inspections.
- OAI vs NAI/VAI on the same rows, to compare with FDA's classification.
- Country: India vs US and China vs US within product, with and without the
  silent-VAI indicator, reported whatever the direction.
- When Valisure test dates are available: the same fixed definition against
  Valisure failure, pairing each product with the plant's last inspection
  before its test date.

## Before looking at results

Report the sample counts first (inspections, plants, silent VAIs, switches).
If fewer than 15 silent-VAI inspections or 10 plants qualify, the test is
reported as underpowered and not interpreted.
