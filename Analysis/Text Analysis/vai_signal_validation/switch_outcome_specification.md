# Patient outcomes after switching to an inspected plant's products

Recorded 9 December 2026, before any text feature was joined to the switch
scores. Script: `18_switch_outcome_association.py`. Scores come from
`17_switch_event_score.py` (Part B), which uses no text features.

## Question

After an inspection, do patients who switch to that plant's products have
more ER visits than expected, and does the content of the 483 tell us more
about this than FDA's classification does?

## Design (follows the NEMA switch design, Friday_slide.pptx)

- Each switch compares the same patient 90 days before vs 90 days after a
  change of maker on an established refill (3rd or later fill).
- Expected events = before-switch events x the after/before ratio of all
  OTHER makers of the same exact product (ingredient, route, form,
  strength) in the same calendar quarter.
- Plant score = 50 + 100 x (1 - (O + 0.5) / (E + 0.5)), summed over the
  plant's bridged products. 50 = average maker; lower = more ER events.

## Sample

- Kept drug-quality inspections (step02, 213), plant bridged as in 01b.
- Commercial (CCAE) and Medicare (MDCR) switches pooled; MDCR windows must
  end by 2022Q4; all windows end by 2024Q3.
- At least 300 switches in both the 4 quarters before and the 4 quarters
  after the inspection quarter.

## Outcome

- Primary: post-inspection score using ER visits only (`all_post_score_er`).
- Sensitivity: ER visits plus failure-mode encounters (`erdx`).

## Model

OLS: post score ~ predictor + pre score + inspection year (centered).
Standard errors clustered by plant, Student-t with plants - 1 df. One row
per inspection.

## Predictors (fixed; one model each)

1. Data-integrity share (per 10 percentage points), all observations.
   Carried forward as the paper's focal signal.
2. Critical-or-Major share (per 10 percentage points), all observations.
3. Comparator: OAI vs not OAI, among inspections with a known grade.

Holm correction over predictors 1-2. The comparator is reported alongside,
not tested against the text.

## Secondary (hidden risk)

Repeat predictors 1-2 among NAI/VAI inspections only: does the narrative
pick up worse patient outcomes where FDA's label says acceptable?

## Reporting

Every estimate is reported whatever its sign or p value, with n, plants and
the sensitivity outcome. No cutpoints, subsets, lags or other features are
added after seeing results. A null result is a result. This is an
association in observational data, not evidence that the plant caused the
events.
