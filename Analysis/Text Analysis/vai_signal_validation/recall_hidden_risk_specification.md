# Hidden-risk recall test

Recorded 9 December 2026, before any recall was joined to text features.
Script: `19_recall_hidden_risk.py`.

## Question

Among inspections FDA classified as acceptable (NAI or VAI), are plants
whose 483 narratives contain more serious or data-integrity findings more
likely to have a drug recall afterwards? A recall after an OAI is expected;
the text is useful only if it flags risk that the classification does not.

## Data

- Inspections: kept drug-quality inspections (step00 `keep`), exact-date
  Drug Quality Assurance grade.
- Recalls: `Data/22 - FDA - Recall/raw/Recall Data.xlsx`, Product Type
  Drugs, matched on FEI Number = inspected plant FEI. One recall event =
  one `Event ID`; date = Center Classification Date. The recalling-firm FEI
  is not always the manufacturing plant, so unmatched recalls are missed,
  not counted as zero risk; this biases toward the null.

## Outcome

- Primary: any drug recall event classified within 24 months after the
  inspection date. Inspections need full 24-month follow-up before the
  last recall date in the file (2026-03-13).
- Sensitivity: 12-month window, same follow-up rule.

## Model

Logistic regression: recall ~ predictor + any recall in the 24 months
before the inspection + inspection year (centered). Standard errors
clustered by plant. Odds ratios per 10 percentage points.

## Predictors (fixed; one model each)

1. Critical-or-Major share, all observations.
2. Data-integrity share, all observations.

Holm correction over the two.

## Cohorts

- Primary (hidden risk): NAI and VAI inspections.
- Comparison: all graded inspections, adding OAI vs not as a third model,
  to show what the classification itself carries.

## Descriptive, not tested

FDA recall-reason categories for recalls following NAI/VAI inspections,
split by above vs below median Critical-or-Major share.

## Reporting

All estimates reported regardless of direction or p value, with n, plants
and events. No other features, windows or cohorts will be added after
seeing results. Few events are expected; a null result is reported as such.
