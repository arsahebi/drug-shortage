# Exploratory within-VAI flag/outcome comparisons

Analysis decisions recorded on 20 October 2026 before running the new comparisons.

- Unit: an individual retained human-drug-quality inspection with an exact-date
  Redica Drug Quality Assurance classification of VAI. This does not use the
  older never-OAI facility definition. Facilities can have other classifications
  at other inspections.
- Main contrast: at least one data-integrity observation versus none. Aggregate
  the retained Claude v2 observation flags; do not change prompts or labels.
- Additional contrasts: presence versus absence of each of the other five binary
  observation flags (confirmed contamination, contamination-control risk, patient
  risk, investigation failure and explicit repeat finding). No searched cutpoints,
  composite scores or learned clusters.
- Main outcomes: post-inspection serious FAERS case counts, post-inspection
  product-defect FAERS case counts, CCAE peer-adjusted stopping rate and CCAE net
  emergency visits per 1,000 switches. FAERS and claims measures are reporting
  and utilization proxies, not attributed patient harm or incidence.
- FAERS: reuse single-site ANDA linkage and four complete quarters before and
  after inspection, excluding the inspection quarter. Require at least one case
  of the relevant report type in the pre-inspection or inspection quarter,
  matching the existing outcome definition. Reconstruct counts from the retained
  quarterly CSVs, including valid zero-report quarters. For product-defect reports
  the existing reaction-term definition is retained; this outcome was already
  selected post hoc in the broader project.
- Claims: use the retained inspection-centered MarketScan outcome table, with
  at least 300 switches before and after inspection and nonmissing outcome
  values, exactly as in the existing inspection-level analysis. Stopping is the
  peer-adjusted, dose-change/coverage-adjusted measure; ER is net visits after
  minus before a switch. Use continuous measures, avoiding another outcome
  threshold. MDCR is a separately reported sensitivity cohort, subject to the
  existing pre-2023 continuity rule. This differs from the paper's separate
  labeler/product-level score analysis and is not a replication of it.
- Adjusted model: post outcome on binary flag, corresponding pre outcome and
  centered inspection year. For FAERS use Poisson pseudo-maximum likelihood with
  log(1 + pre count), producing a conditional post-report-count ratio, not an
  exposure-adjusted incidence ratio. For claims use OLS with pre outcome in the
  same units, producing an adjusted post-outcome difference. Express stopping
  in percentage points and ER per 1,000 switches. Each flag is fitted separately;
  no causal interpretation is assigned.
- Uncertainty: facility-clustered covariance with finite-sample correction and
  Student-t reference with number of facilities minus one degrees of freedom.
  Retain inspection-level observations; repeat using the earliest eligible
  inspection per facility for each outcome as a sensitivity analysis.
- Minimum support for a fitted comparison: 20 inspections, 10 facilities, at
  least 5 inspections and 3 facilities in each flag group, a full-rank design,
  and nonzero post-report counts in both groups for FAERS. Report smaller or
  unidentified comparisons as not estimable, with the reason and group counts.
- Multiplicity: show raw p values, Holm across the four main data-integrity
  outcomes, Holm across the twenty main outcomes for the five other flags, and
  Holm across all 24 main comparisons. Nonestimable planned tests occupy their
  place in the correction family with p=1. MDCR and earliest-inspection
  sensitivities have separate correction families and cannot replace a main
  comparison because their p value is smaller.
- Diagnostics: group support, raw pre/post summaries, changes and fraction with
  increasing outcome; convergence, condition number, Pearson dispersion,
  leave-one-facility-out coefficient range/sign and comparisons with the retained
  serious-report panel. Check all source hashes before/after. No source output
  is overwritten. All results, including null, reversed and nonestimable
  comparisons, are retained in a new dated output directory.

This is an exploratory extension prompted by manuscript discussion, not a
prospectively registered hypothesis or independent validation.

## Alignment check added after the first count-model run

Also score the already-used outcome `post > pre`, using the same continuous
outcomes and eligible rows. This is not a newly searched threshold. Fit a
baseline/year-adjusted linear probability model with facility-clustered errors;
express the flag coefficient as percentage points in the fraction of inspections
with an increase. Use log(1 + pre count) for the FAERS baseline and the original
pre measure for claims. Report all flags/outcomes with their own Holm families,
under `binary_rise_sensitivity`, rather than substituting these estimates for
the original main models. This check is explicitly post hoc to the first run.
