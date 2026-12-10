# Facility index, layer 2: escalation test

Drafted 10 December 2026, after the meeting with John Gray about a possible
ProPublica Rx Inspector add-on. No text features have been joined to any
escalation outcome. This plan is meant to be fixed before that happens.

## Question

Does the 483 text from an inspection FDA classified as acceptable (NAI or VAI)
tell us which facilities FDA will escalate next, beyond what the
classification and the facility's history already tell us? If it does, a
facility index built from the text earns the word "score". If it does not,
the dashboard stays descriptive (layer 1 only).

## Why this target

- It is FDA's own later judgment, so the result is easy to explain.
- It is not circular, because we predict the next action, not the current one.
- It has enough events at scale. Patient-side outcomes (FAERS product defects,
  switch-design ER visits, Valisure tests) stay as secondary checks.

## Feasibility (outcome counts only, no text)

| Data | NAI/VAI inspections with 36-month follow-up | Escalations |
|---|---|---|
| Our Redica text corpus (98 facilities) | 100 | 7 (OAI or warning letter) |
| Full FDA dashboard, DQA drug inspections since 2015 (`Data/14 - FDA - Inspection/raw/Inspections Details.xlsx`, through 2026-08-19) | 10,107 at 6,000 facilities | 202 next-inspection OAI (VAI 165 of 6,666; NAI 37 of 3,441), before adding warning letters and import alerts |

Our corpus cannot support the test. It needs 483 text for most of the full
FDA set. The candidate source is the roughly 40,000 FDA-released 483s that
ProPublica holds (Rx Inspector methodology, December 2025), or FDA's own
public 483 releases.

## Design (to fix before running)

- **Unit:** one DQA drug inspection classified NAI or VAI, 2015 or later, with
  a coded 483.
- **Outcome:** escalation within 36 months: the facility's next DQA inspection
  classified OAI, a drug warning letter, or a 66-40 import alert. Inspections
  without 36 months of follow-up are excluded. Sensitivity: 24 months, and
  time to escalation (Cox) using all follow-up.
- **No next inspection:** counted as no escalation in the primary analysis,
  because FDA's choice not to return is itself a risk judgment. Sensitivity:
  restrict to inspections followed by another inspection.
- **Baseline model:** classification (NAI vs VAI), number of observations,
  prior OAI or warning letter in the previous 5 years, years since the last
  inspection, country group, inspection year.
- **Text model:** baseline plus the layer-1 fields with at least 78% held-out
  agreement: Critical/Major share, data-integrity, confirmed contamination,
  contamination-control risk, investigation failure, patient risk,
  cross-inspection repeat count, and manufacturing-system shares.
- **Fixed algorithm:** penalized logistic regression, plus one tree model as a
  sensitivity check. Any algorithm choice is made by nested cross-validation.
- **Evaluation:** facility-grouped cross-validation, and a temporal holdout
  (fit before 2021, test 2021 onward). Primary metric: change in AUC and in
  precision at the top 10% of inspections, text vs baseline, with a facility
  bootstrap interval.
- **Primary claim:** the text model beats the baseline on the temporal
  holdout. Everything else is secondary.
- **Calibration:** reported by decile. The public index would be shown as a
  percentile within FDA class, not as a probability.

## Then

If the primary claim holds, check direction against the patient-side outcomes
(product-defect FAERS rise, switch-design excess ER visits, Valisure failures)
before anything is shown publicly.
