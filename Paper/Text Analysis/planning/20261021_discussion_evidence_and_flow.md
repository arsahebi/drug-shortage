# Discussion: evidence, practical use and citation comparison

21 October 2026. Replaces the previous Discussion argument while preserving the Introduction, Results, figures, tables, both Methods versions and all numerical analyses. Previous sources and PDFs are in `archive/20261021_pre_discussion_evidence_revision/`.

Later structural revision, 21 October: the Discussion now follows coding reliability, differences within FDA classifications, and the product-focused outcome finding, with the corresponding applications adjacent to the findings that motivate them. The citation-only comparison and other caveats are in a distinct Limitations subsection. The short Methods no longer has an advisor-review preface; its ten placeholders remain. GitHub links were removed from the manuscript, Code availability is a TODO, and the data-sharing TODO remains unresolved. The immediately preceding version is preserved in `archive/20261021_pre_discussion_structure/`.

## Intended argument

The study makes individual manufacturing findings comparable and connects them to product-quality surveillance. The Discussion now proceeds from that contribution to the information in the available records, the missing citation comparison, two concrete uses, the LLM design contribution, and limits on the evidence.

The two proposed uses have identifiable users and decisions:

- Quality-assurance teams overseeing sites or contract manufacturers could retrieve recurring findings and investigation failures, inspect their evidence, and verify the corresponding corrective actions. Different findings within VAI justify examining the content; they do not prove that a particular VAI facility is unsafe or incorrectly classified.
- Quality and pharmacovigilance teams could use a prospectively evaluated product-system profile to prioritize review of associated products' complaints, manufacturing records and testing. Confirming an unresolved defect would support corrective action. The present study does not establish useful lead time, reduced review burden or prevented harm. A prospective test must use actual narrative-availability dates and count confirmed problems, time to action and unnecessary reviews.

The product-system comparison concerns a joint profile. It does not establish that each binary flag predicts product problems. The same-inspection comparison with all-system features supports examining content selection; post hoc choices and overlapping outcome definitions prevent claims of confirmed product-defect specificity.

## Citation-only benchmark, in operational terms

The question is whether the narrative-derived variables improve on information already available in the structured citation records. A fair comparison would:

1. Establish program-appropriate links between the public citation records and the inspection/outcome sample. Preserve distinct citation descriptions within a CFR reference. An unmatched inspection is missing information, not zero citations.
2. Build a baseline from citation types/counts and relevant pre-inspection citation history where available. Match historical information across comparison arms to avoid attributing a history advantage to narratives.
3. Compare that baseline with the same baseline plus LLM-derived inspection signals, using identical inspections, outcomes, facility-grouped partitions and a fixed model-selection procedure.

This has **not** been fitted. The existing public-citation coverage check found exact FEI/date candidates for 41 of the 86 product-system outcome inspections. These candidates require linkage/coverage assessment before fitting; the number is not proof of complete citation ascertainment. It remains in internal planning rather than becoming a new Discussion result.

This comparison is distinct from the keyword benchmark, which applies rules to full Form 483 narratives. The current FDA-classification comparator answers a different question from a citation-data comparator. The manuscript now says so directly.

## Primary-source checks

All sources below were checked on 21 October 2026. Citations in the manuscript support the specific claims described here; suggested workflows are the study authors' proposals.

| Source | Verified support and boundary |
|---|---|
| [FDA: Inspection classifications](https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/inspection-basics/inspection-classifications) | Official NAI/VAI/OAI terminology; final classifications incorporate inspection and subsequent facility information. Added `FDAInspectionClassifications2026`. |
| [FDA: Inspectional Observations and Citations](https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/inspection-references/inspectional-observations-and-citations) | Standardized citation descriptions and case-specific observation text are different components. Several distinct citations can share one CFR reference. |
| [FDA: OII FOIA Electronic Reading Room](https://www.fda.gov/about-fda/office-inspections-and-investigations/oii-foia-electronic-reading-room) | Online posting is selective; not all Form 483s/EIRs are posted. No fixed FOIA turnaround or complete public coverage is claimed. |
| [FDA: Quality Systems Approach to Pharmaceutical CGMP Regulations](https://www.fda.gov/media/71023/download) | Section IV.D, PDF pages 24–25, supports trend-informed audits and verification of corrective actions. It does not validate this study's automated workflow. |
| [Wang et al., 2025](https://pubsonline.informs.org/doi/10.1287/msom.2022.0322) | Publisher abstract reports an instrumental-variable estimate of lower shortage risks following OAI. Used to explain why conditions after regulatory follow-up matter. The paper does not isolate an effect of our flags or establish a benefit of LLM-assisted follow-up. |
| [Sardella et al., 2021](https://journals.sagepub.com/doi/10.1177/20420986211038436) | Review connects manufacturing problems, quality complaints and pharmacovigilance, motivating coordinated investigation. This is a literature rationale for the proposed application, not empirical validation of our predictor. |
| [Li et al., 2026](https://www.nature.com/articles/s41746-026-02353-7) | Evaluated regulatory-document extraction and downstream medical-device research illustrate the broader approach. Our study addresses manufacturing observations; it does not claim equivalent annotation strength. |
| [Hein et al., 2025](https://www.nature.com/articles/s41746-025-01686-z) | Explicit task definition and systematic error review support the extraction design rationale. Their clinical extraction performance is not transferred to our setting. |

The training example is verified against the local Redica text and matched public citation description in `20261020_citation_and_access_checks.md`; it is also the example already displayed in Figure 1. Its case-specific recurrence supports the explanation of additional depth. It is not evidence of incremental outcome prediction over citation data.

FDA's quality-metrics page, its data-integrity guidance, Brown's real-world-data letter, and Woodcock and Wosinska's economic analysis were also checked during this revision. They were not added as extra Discussion citations simply to increase the reference count. The narrowed Discussion uses sources directly relevant to its applications and claims.

## Preserved constraints

The advisor version retains its brief Methods and unfinished supplementary placeholders. The complete version retains all detailed Methods and completed supplementary content. No new models, LLM calls, source-data edits, outcome changes or subgroup analyses were performed. The full limitations concerning one annotator, shared model errors, selected inspection coverage, FAERS reporting, facility linkage, multiplicity and post hoc model/outcome choices remain explicit.
