# Round 2: mechanism-matched tests and country comparison (Valisure 42 drugs)

Written 14 December 2026, after round 1 (20261214_silent_problem_*, plan
6b73d45, results 847e198) and before any round-2 model was run. Agreed with
Amirreza in chat the same day. Everything listed here is reported.

## Why a second round

Round 1 compared broad "silent problem" groups with any Valisure failure.
Two problems showed up: (1) repackagers (American, AvPAK, Major, ...) sell the
same plant's product under several labels, each tested separately, so a few
plants dominated; (2) 483 "contamination" is mostly microbial, particulate
or cleaning (55%, 47%, 40% of flagged observations; chemical 16%), while
Valisure's contaminant tests are chemical, so the round-1 contamination
contrast compared unrelated things.

## Unit

Plant x drug. All Valisure labels whose NDCs link to a single plant
(ProPublica) are pooled: fail share = share of labels with a failure on the
relevant tests; points lost = mean deduction on those tests. Binary outcome
= failed in at least half of the plant's labels for that drug. Test date
1 January 2024; exposure = the plant's most recent kept DQA inspection with a
coded 483 before that date (any FDA class, including unknown).

## Mechanism-matched hypotheses (primary, Holm across 3)

| | 483 exposure (share of the inspection's observations) | Valisure outcome | Drugs included |
|---|---|---|---|
| M1 | laboratory-controls system or data-integrity flag | dissolution or dosage failure | drugs whose sheet has a Dissolution column |
| M2 | materials system (components, containers, suppliers) | toxic-element or talc failure | drugs whose sheet has a toxic-element or talc column |
| M3 | chemical contamination: contamination flag and the observation text mentions nitrosamine, impurity, benzene, solvent, residual, heavy metal, lead, talc, asbestos or chemical (binary, any such observation) | carcinogen failure (DMF, DSN, nitrosamines, benzene) | all drugs |

The microbial match (sterility/endotoxin findings vs Valisure endotoxin and
sterility tests) cannot be tested: no product failed those tests.

Model: linear probability with drug fixed effects, plant-clustered standard
errors; effect per 10 percentage points of exposure (M3: any vs none).
Unadjusted primary, country-adjusted beside it. Points lost on the matched
tests reported as a secondary outcome with the same model.

## Country comparison (named tests, reported whatever the direction)

Same plant x drug unit, drug fixed effects, plant-clustered:
- India vs US and China vs US for any failure, points lost, dissolution or
  dosage failure, contaminant failure (carcinogen, toxic element, talc).
- No text in these models. A second version adds FDA class to show whether
  the country gap is explained by FDA's classification.

## Round-1 rerun on the new unit

The 18 group-A definitions from round 1, rerun on the plant x drug unit
(any failure), so the repackager inflation can be seen directly.
