"""Build manuscript tables from the checked result CSVs.

Run from any directory: python3 'Analysis/Text Analysis/paper_tools/generate_manuscript_tables.py'
The output files are included by Paper/Text Analysis/main.tex and the complete supplement.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TEXT = ROOT / "Analysis/Text Analysis"
EVAL = TEXT / "eval/results_and_notes"
VAI = TEXT / "vai_signal_validation/outputs"  # original 98-facility corpus (analyses not rerun)
# Expanded corpus (Redica Dec 2026 delivery, tag valisure43): the paper's main corpus since 15 Dec 2026.
VAI_X = TEXT / "vai_signal_validation_valisure43/outputs"
STEP00_X = TEXT / "step00_redica_inspections_valisure43.csv"
STEP01_X = TEXT / "step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2_valisure43.csv"
OUT = ROOT / "Paper/Text Analysis/generated_tables"


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def wilson(k: float, n: int) -> str:
    z = 1.959963984540054
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return f"{100 * (mid - half):.1f}--{100 * (mid + half):.1f}"


def write(name: str, source: str, body: str) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(f"% Generated from {source}; run generate_manuscript_tables.py.\n" + body)


def descriptive() -> None:
    source = STEP01_X
    data = rows(source)
    n = len(data)
    groups = [
        ("Manufacturing system", "violation_category", ["FacilitiesEquipmentSystem", "LaboratoryControlsSystem", "QualitySystem", "ProductionSystem", "MaterialsSystem", "PackagingLabelingSystem", "Other"]),
        ("Severity", "severity_tier", ["Critical", "Major", "Moderate", "Minor"]),
        ("Scope", "scope", ["FacilityWide", "MultipleProducts", "SingleBatch", "Unclear"]),
        ("Root cause", "root_cause_type", ["Capital", "Mixed", "Cultural", "Unclear"]),
        ("Flags", None, ["patient_risk_flag_llm", "data_integrity_flag_llm", "contamination_flag_llm", "contamination_risk_flag_llm", "investigation_flag_llm", "repeat_flag_llm"]),
    ]
    lines = [r"\begin{table}[ht]", r"\centering\small", r"\caption{Claude Sonnet 5 extraction frequencies in " + f"{n:,}" + r" Form 483 observations. Wilson 95\% intervals describe the observed corpus proportions, not extraction accuracy.}", r"\label{tab:descriptive}", r"\begin{tabular}{lrrl}\toprule", r"Field and label & Count & Share (\%) & 95\% CI (\%) \\\midrule"]
    for heading, field, labels in groups:
        lines.append(r"\multicolumn{4}{l}{\emph{" + heading + r"}} \\")
        for label in labels:
            if field:
                k = sum(row[field] == label for row in data)
                display = {"FacilitiesEquipmentSystem": "Facilities and Equipment", "LaboratoryControlsSystem": "Laboratory Controls", "QualitySystem": "Quality System", "ProductionSystem": "Production", "MaterialsSystem": "Materials", "PackagingLabelingSystem": "Packaging and Labeling", "FacilityWide": "Facility-wide", "MultipleProducts": "Multiple products", "SingleBatch": "Single batch"}.get(label, label)
            else:
                k = sum(row[label].lower() == "true" for row in data)
                display = label.replace("_flag_llm", "").replace("_", " ").capitalize()
            lines.append(f"{display} & {k} & {100*k/n:.1f} & {wilson(k,n)} " + r"\\")
        lines.append(r"\addlinespace")
    lines.extend([r"\bottomrule\end{tabular}", r"\end{table}"])
    write("descriptive.tex", str(source.relative_to(ROOT)), "\n".join(lines) + "\n")


def human() -> None:
    source = EVAL / "models_vs_human_agreement.csv"
    data = rows(source)
    labels = {"violation_category": "Manufacturing system", "severity_tier (Major+Moderate collapsed)": "Severity (Major+Moderate collapsed)", "scope": "Scope", "root_cause_type": "Root cause", "remediation_signal": "Remediation"}
    lines = [r"\begin{table}[ht]", r"\centering\small", r"\caption{Round-1 development-set agreement with one blinded annotator. Wilson 95\% intervals; these estimates are not held-out validation.}", r"\label{tab:human}", r"\begin{tabular}{lrrll}\toprule", r"Field & $n$ & Claude (\%) & 95\% CI & GPT (\%), 95\% CI \\\midrule"]
    for row in data:
        n = int(row["n_claude"])
        ng = int(row["n_gpt"])
        c = float(row["claude_vs_human"])
        g = float(row["gpt_vs_human"])
        lines.append(f"{labels[row['field']]} & {n} & {100*c:.0f} & {wilson(round(c*n),n)} & {100*g:.0f} ({wilson(round(g*ng),ng)}) " + r"\\")
    lines.extend([r"\bottomrule\end{tabular}", r"\end{table}"])
    write("human.tex", str(source.relative_to(ROOT)), "\n".join(lines) + "\n")


def crossmodel() -> None:
    source = EVAL / "claude_vs_gpt_agreement.csv"
    data = rows(source)
    from agreement_measurements import SEVERITY_SOURCES, two_group_severity_agreement
    derived = two_group_severity_agreement()
    chosen = ["repeat_flag_llm", "contamination_flag_llm", "data_integrity_flag_llm", "investigation_flag_llm", "patient_risk_flag_llm", "violation_category", "severity_tier_collapsed", "severity_tier_critmajor", "contamination_risk_flag_llm", "severity_tier", "scope", "root_cause_type", "remediation_signal"]
    lookup = {r["field"]: r for r in data}
    lookup[derived['field']] = derived
    chosen.sort(key=lambda field: float(lookup[field]['agreement']), reverse=True)
    lines = [r"\begin{table}[ht]", r"\centering\small", r"\caption{Claude Sonnet 5 and GPT-5-mini agreement on matched observations under the same conceptual field definitions. Wilson 95\% intervals refer to percent agreement; $\kappa$ is Cohen's kappa. Three-tier severity merges Major and Moderate; the two-group split compares Critical/Major with Moderate/Minor. The latter is calculated directly from the retained provider outputs.}", r"\label{tab:crossmodel}", r"\begin{tabular}{lrrlr}\toprule", r"Field & $n$ & Agreement (\%) & 95\% CI & $\kappa$ \\\midrule"]
    for field in chosen:
        r = lookup[field]
        n, p = int(r["n"]), float(r["agreement"])
        label = {'severity_tier_collapsed':'Severity, three tiers','severity_tier_critmajor':'Severity, two groups','severity_tier':'Severity, four tiers','violation_category':'Manufacturing system','remediation_signal':'Remediation','repeat_flag_llm':'Repeat finding','contamination_flag_llm':'Confirmed contamination','contamination_risk_flag_llm':'Contamination-control risk','investigation_flag_llm':'Investigation failure','root_cause_type':'Root cause'}.get(field,field.replace('_flag_llm','').replace('_',' ').capitalize())
        lines.append(f"{label} & {n} & {100*p:.1f} & {wilson(round(p*n),n)} & {float(r['kappa']):.2f} " + r"\\")
    lines.extend([r"\bottomrule\end{tabular}", r"\end{table}"])
    sources = '; '.join(str(path.relative_to(ROOT)) for path in (source, *SEVERITY_SOURCES))
    write("crossmodel.tex", sources, "\n".join(lines) + "\n")


def regex() -> None:
    source = EVAL / "semantic_lift_vs_regex.csv"
    data = rows(source)
    lines = [r"\begin{table}[ht]", r"\centering\small", r"\caption{Keyword baseline and Claude extraction on 1,067 observations. Percentages are shares of all observations; agreement intervals use Wilson's formula on rates rounded in the source CSV. Neither method is treated as ground truth.}", r"\label{tab:regex}", r"\resizebox{\textwidth}{!}{%", r"\begin{tabular}{lrrrrl}\toprule", r"Concept & Regex & LLM & LLM only & Regex only & Agreement (95\% CI) \\\midrule"]
    for r in data:
        n = int(r["n"])
        a = float(r["agreement"])
        lines.append(f"{r['signal']} & {r['regex_share']} & {r['llm_share']} & {r['llm_only_lift']} & {r['regex_only']} & {a:.1f} ({wilson(round(a*n/100),n)}) " + r"\\")
    lines.extend([r"\bottomrule\end{tabular}", r"}%", r"\end{table}"])
    write("regex.tex", str(source.relative_to(ROOT)), "\n".join(lines) + "\n")


def keyword_human() -> None:
    """Post hoc, same-reference comparison; preserve all earlier table numbers."""
    source = EVAL / 'round2_keyword_human_metrics.csv'
    data = rows(source)
    names = {'Contamination (confirmed)': 'Confirmed contamination',
             'Contamination (confirmed or risk)': 'Contamination: confirmed or risk',
             'Investigation': 'Investigation finding'}
    table = []
    for r in data:
        display = names.get(r['concept'], r['concept'])
        a = 100*float(r['agreement'])
        ci = f"{100*float(r['ci_lo']):.1f}--{100*float(r['ci_hi']):.1f}"
        table.append([display, {'GPT': 'GPT-5-mini'}.get(r['method'], r['method']), r['human_positive'],
                      f"{a:.0f} ({ci})", r['fp'], r['fn'],
                      f"{100*float(r['weighted_agreement']):.1f}"])
    longtable('keyword_human.tex', str(source.relative_to(ROOT)),
              r'Post hoc comparison against the same primary human labels on 50 held-out observations. Agreement and post-stratified agreement are percentages; intervals are Wilson 95\% intervals. Human-positive counts repeat across methods. FP and FN denote false positives and false negatives relative to this single annotator.',
              'tab:keyword_human', 'p{3.5cm}lrlrrr',
              ['Concept', 'Method', '$n_+$', r'Agreement (95\% CI)', 'FP', 'FN', 'Weighted'], table,
              r'Five individual binary concepts and a combined contamination target are evaluated, not all 11 fields. The combined target is positive if either confirmed contamination or contamination risk is labeled positive. The same contamination vocabulary rule is applied to both targets; it does not distinguish a documented event from a control deficiency. Weights reuse the original exclusive sampling strata and target the 1,017 non-development observations. Patient risk has only two human-positive examples, confirmed contamination three, and repeat finding one; high agreement can reflect many negative labels. No pooled estimate is reported because the contamination comparisons overlap.')
    source = EVAL / 'round2_keyword_human_paired.csv'
    table = []
    for r in rows(source):
        table.append([names.get(r['concept'], r['concept']), {'GPT': 'GPT-5-mini'}.get(r['model'], r['model']),
                      r['model_only_match'], r['keyword_only_match'],
                      f"{100*float(r['difference']):.0f} ({100*float(r['ci_lo']):.0f}, {100*float(r['ci_hi']):.0f})",
                      f"{100*float(r['weighted_difference']):.1f}"])
    longtable('keyword_human_paired.tex', str(source.relative_to(ROOT)),
              r'Paired model-minus-keyword agreement differences against the same human labels. Each comparison uses 50 observations. Model-only and keyword-only counts indicate which method alone matched the annotator; differences are percentage points.',
              'tab:keyword_human_paired', 'p{3.7cm}lrrlr',
              ['Concept', 'Model', 'Model only', 'Keyword only', r'Difference (95\% CI)', 'Weighted'], table,
              r'Intervals use 10,000 paired observation-bootstrap resamples (seed 20261020). They are exploratory pointwise intervals without multiplicity adjustment, not design-based sampling intervals. Weighted differences reuse the original post-stratification weights. The rules were not tuned to these labels, but the comparison was added after the original validation; it is not an independent confirmatory evaluation. For each model separately, the confirmed-contamination comparison contained 15 model-only matches to the annotator and no keyword-only matches.')


def within_vai() -> None:
    """Append all main/sensitivity comparisons from the new dated analyses."""
    directory = VAI_X/'20261020_within_vai'
    burden_dir = VAI_X/'20261020_within_vai_burden'
    presence_source = directory/'association_results.csv'
    burden_source = burden_dir/'association_results.csv'
    presence, burden = rows(presence_source), rows(burden_source)
    outcome_labels = {'faers_serious': 'Serious reports', 'faers_defect': 'Product-defect reports',
                      'ccae_stopping': 'CCAE stopping', 'ccae_er': 'CCAE ER visits'}
    flag_labels = {'data_integrity': 'Data integrity', 'confirmed_contamination': 'Confirmed contamination',
                   'contamination_risk': 'Contamination-control risk', 'patient_risk': 'Patient risk',
                   'investigation': 'Investigation failure', 'repeat': 'Explicit repeat'}
    shared = (r'FAERS count ratios have a null value of 1; stopping differences are percentage points and '
              r'ER differences are visits per 1,000 switches, with null values of 0. Models adjust for the '
              r'corresponding pre-inspection outcome and inspection year, with facility-clustered, '
              r'finite-sample Student-$t$ intervals. Rows below the recorded support requirements are not fitted. '
              r'Holm corrections retain all 24 planned tests, including nonestimable rows as $p=1$. '
              r'CCAE, commercially insured claims cohort; ER, emergency room.')
    specs = [
        ('s9_vai_presence.tex', presence_source, presence, 'sample', 'all_eligible', 'p_holm_all24',
         'tab:s9_presence', r'Exploratory outcome comparisons within VAI inspections: presence versus absence of each observation flag.', shared),
        ('s9_vai_burden.tex', burden_source, burden, 'adjustment', 'baseline_year', 'p_holm_presence_and_burden48',
         'tab:s9_burden', r'Exploratory within-VAI associations per 10-percentage-point increase in flag share.',
         shared.replace('all 24 planned tests', 'all 48 planned presence and burden tests') +
         r' The correction shown includes both representations of the six flags across four outcomes. '
         r'The data-integrity/serious-report result has raw $p=0.0143$, Holm $p=0.1146$ across eight focal '
         r'data-integrity tests and $p=0.3438$ across the 24 burden tests.'),
        ('s9_vai_earliest.tex', presence_source, presence, 'sample', 'earliest_per_facility', 'p_holm_all24',
         'tab:s9_earliest', r'Within-VAI presence comparisons using only the earliest eligible inspection per facility for each outcome.', shared),
        ('s9_vai_rise.tex', presence_source, presence, 'sample', 'binary_rise_sensitivity', 'p_holm_all24',
         'tab:s9_rise', r'Within-VAI sensitivity using the existing binary outcome: post-inspection outcome exceeds pre-inspection outcome.',
         r'All estimates are adjusted percentage-point differences in the fraction of inspections with an increase, '
         r'not patient risks. Linear probability models adjust for log(1 + pre count) for FAERS, or the pre measure '
         r'for claims, and year. Facility-clustered Student-$t$ intervals are pointwise; Holm corrections use '
         r'all 24 planned comparisons. This sensitivity was added after the initial count-model results.'),
        ('s9_vai_length.tex', burden_source, burden, 'adjustment', 'plus_length', 'p_holm_24',
         'tab:s9_length', r'Within-VAI flag-burden sensitivity with additional adjustment for observation count.',
         shared + r' Effects are per 10-percentage-point increase in the flag share. The added covariate is '
         r'log(1 + number of observations); this sensitivity does not replace the main burden comparison.'),
    ]
    for filename, source, data, key, value, correction, label_key, caption, note in specs:
        selected = [r for r in data if r[key] == value and r['outcome'] in outcome_labels]
        assert len(selected) == 24
        table = []
        for r in selected:
            supported = r['status'] == 'estimated'
            estimate = (f"{float(r['estimate']):.3f} ({float(r['ci_lo']):.3f}, {float(r['ci_hi']):.3f})"
                        if supported else 'Not estimable')
            table.append([outcome_labels[r['outcome']], flag_labels[r['flag']],
                          f"{r['n']} ({r['n_present']}/{r['n_absent']})", estimate,
                          prob(r['p']) if supported else '--', prob(r[correction])])
        longtable(filename, str(source.relative_to(ROOT)), caption, label_key,
                  'p{2.5cm}p{2.8cm}lp{3.3cm}rr',
                  ['Outcome', 'Flag', r'$n$ (+/$-$)', r'Estimate (95\% CI)', '$p$', 'Holm $p$'], table,
                  note + r' The support column gives total inspections (flag present/absent), also for continuous-share models.')


# Labels describe the existing implementation, not a new extraction schema.
LABELS = {
    "severity_critmajor_share": "Critical-or-Major share",
    "contamination_llm_share": "Confirmed-contamination share",
    "data_integrity_llm_share": "Data-integrity share",
    "patient_risk_llm_share": "Patient-risk share",
    "investigation_llm_share": "Investigation-failure share",
    "repeat_cross_insp_share": "Cross-inspection repeat share",
    "scope_facilitywide_share": "Facility-wide scope share",
    "cultural_root_cause_share": "Cultural-root-cause share",
    "vc_laboratorycontrolssystem_share": "Laboratory-controls share",
    "vc_qualitysystem_share": "Quality-system share",
    "n_laboratorycontrolssystem_obs": "Laboratory-controls count",
    "n_qualitysystem_obs": "Quality-system count",
    "joint_labcontrols_qualitysystem": "Laboratory controls + quality system",
    "joint_labcontrols_dataintegrity": "Laboratory controls + data integrity",
    "joint_contamination_labcontrols": "Laboratory controls + facilities/equipment",
    "joint_qualitysystem_production": "Quality system + production",
    "multi_domain_insp": "Three or more systems",
    "lab_share": "Laboratory-controls share",
    "di_share": "Data-integrity share",
    "product_test_share": "Product-test-failure share",
    "any_oai": "Any OAI grade",
    "critmajor_share": "Critical-or-Major share",
    "H4 product_test x MR": "Product test x modified release",
}


def esc(value: str) -> str:
    return str(value).replace('&', r'\&').replace('%', r'\%').replace('_', r'\_').replace('#', r'\#')


def label(value: str) -> str:
    return esc(LABELS.get(value, value.replace('_', ' ')))


def num(value: str, digits: int = 3) -> str:
    return f"{float(value):.{digits}f}" if value else '--'


def prob(value: str) -> str:
    if not value:
        return '--'
    v = float(value)
    return r'$<0.0001$' if v < .0001 else f'{v:.4f}'


def interval(r: dict, estimate: str, lo: str, hi: str, digits: int = 3) -> str:
    return f"{num(r[estimate],digits)} ({num(r[lo],digits)}, {num(r[hi],digits)})"


def longtable(name: str, source: str, caption: str, key: str, spec: str,
              headers: list[str], data: list[list[str] | str], note: str = '', floating: bool = False) -> None:
    n = len(headers)
    spec = spec.replace('p{', r'>{\raggedright\arraybackslash}p{')
    head = ' & '.join(headers) + r' \\\midrule'
    body = [r'\begingroup\small\setlength{\tabcolsep}{4pt}',
            r'\begin{longtable}{' + spec + '}',
            r'\caption{' + caption + r'}\label{' + key + r'}\\',
            r'\toprule', head, r'\endfirsthead',
            r'\multicolumn{' + str(n) + r'}{l}{\small\tablename\ \thetable\ (continued)}\\\toprule',
            head, r'\endhead', r'\midrule\multicolumn{' + str(n) + r'}{r}{\small Continued on next page}\\',
            r'\endfoot', r'\bottomrule\endlastfoot']
    body += [row if isinstance(row,str) else ' & '.join(row) + r' \\' for row in data]
    body += [r'\end{longtable}']
    if note:
        body += [r'\noindent\footnotesize ' + note + r'\par']
    body += [r'\endgroup']
    if floating:
        # Main results stay together on one page; supplements may span pages.
        body = [r'\begin{table}[!htbp]',r'\centering\small\setlength{\tabcolsep}{4pt}',
                r'\caption{' + caption + r'}\label{' + key + '}',
                r'\begin{tabular}{' + spec + '}', r'\toprule', head]
        body += [row if isinstance(row,str) else ' & '.join(row) + r' \\' for row in data]
        body += [r'\bottomrule\end{tabular}', r'\par\smallskip\raggedright\footnotesize '+note, r'\end{table}']
    write(name, source, '\n'.join(body)+'\n')


def grade() -> None:
    source = VAI_X / 'tables/within_grade_spread.csv'
    data = [[label(r['feature']), num(r['mean_NAI']), num(r['mean_VAI']),
             num(r['mean_OAI']), f"{100*float(r['eta2_grade']):.2f}", prob(r['kruskal_p'])]
            for r in rows(source)]
    longtable('grade.tex', str(source.relative_to(ROOT)),
              'Inspection signals by grade in 481 drug-quality inspections at 184 facilities. Means are inspection-level shares, counts or binary indicators, as labeled. Grade groups: NAI, $n=24$; VAI, $n=385$; OAI, $n=72$.',
              'tab:grade', r'p{5.2cm}rrrrr',
              ['Signal', 'NAI', 'VAI', 'OAI', r'$\eta^2$ (\%)', '$p$'], data,
              r'$\eta^2$ is between-grade divided by total sum of squares. Kruskal--Wallis $p$ values are unadjusted descriptive comparisons, without facility clustering. Joint signals indicate co-occurrence within an inspection. The legacy variable named \texttt{joint\_contamination\_labcontrols} encodes laboratory/facilities-system co-occurrence, not confirmed contamination. No interval is supplied in the source.', floating=True)


def exclusions() -> None:
    source = STEP00_X
    d = rows(source)
    counts = dict.fromkeys(['Pre-approval (generic/new drug evaluation)',
                            'Clinical-study or adverse-event-reporting audit', 'Devices',
                            'Blood, vaccine or animal drug', 'No human-drug tag and no other program'], 0)
    for r in d:
        if r['keep'].lower() == 'true':
            continue
        program = r['other_programs']
        if any(x in program for x in ['Generic Drug Evaluation', 'New Drug Evaluation']):
            key = list(counts)[0]
        elif 'Bioresearch' in program or 'Postmarketing Surveillance' in program:
            key = list(counts)[1]
        elif 'Medical Devices' in program:
            key = list(counts)[2]
        elif any(x in program for x in ['Blood', 'Vaccines', 'Animal']):
            key = list(counts)[3]
        else:
            key = list(counts)[4]
        counts[key] += 1
    assert sum(counts.values()) == sum(r['keep'].lower() != 'true' for r in d)
    kept = [r for r in d if r['keep'].lower() == 'true']
    data = [['Full extraction corpus',str(len(d))]] + [[esc(k),str(v)] for k,v in counts.items()]
    data += [['Excluded total',str(len(d)-len(kept))], ['Retained drug-quality inspections',str(len(kept))]]
    for g in ['NAI','VAI','OAI','']:
        data.append([g or 'No grade posted',str(sum(r['dqa_grade']==g for r in kept))])
    longtable('s1_exclusions.tex', str(source.relative_to(ROOT)),
              'Inspection selection and grade availability.', 'tab:s1', 'p{11cm}r', ['Selection step or grade','$n$'],data,
              'Categories summarize the other-program labels; inspections with a device or blood/vaccine program are counted there even when their drop reason is a missing human-drug tag. Retained inspections include those with no grade posted. Classification uses the Drug Quality Assurance label from the Redica event file.')


def terms() -> None:
    from collections import defaultdict
    source = ROOT / 'Data/15 - FDA - Adverse Event/processed/faers_product_quality_terms.csv'
    groups = defaultdict(lambda: [0,0])
    d = rows(source)
    for r in d:
        key = ('Kept' if r['kept'].lower()=='true' else 'Removed', r['category'])
        groups[key][0] += 1
        groups[key][1] += int(r['reports'])
    assert sum(r['kept'].lower()=='true' for r in d) == 85
    data = [[status,esc(group),str(v[0]),f'{v[1]:,}'] for (status,group),v in sorted(groups.items())]
    longtable('s2_terms.tex',str(source.relative_to(ROOT)),
              'Candidate product-defect terms, grouped by the recorded inclusion rule.', 'tab:s2',
              r'lp{7cm}rr', ['Rule','Term category','Terms','Report--term count'],data,
              r'Counts sum the report frequency of each term; one report can contain several terms, so these are not disjoint unique-report counts. The complete 186-term list, including all 85 retained terms, is \texttt{Data/15 - FDA - Adverse Event/processed/}\\\texttt{faers\_product\_quality\_terms.csv}.')


def cvtable(name: str, source: Path, caption: str, key: str, variants: bool = False) -> None:
    data = []
    samples = {'F1':'Known grade', 'F2':'All inspections', 'F3':'Product systems'}
    for r in rows(source):
        group = r['comparison'][:2]
        if group not in samples or (variants and r['variant'] not in ['quality','quality_nosub']):
            continue
        sample = samples[group]
        if variants:
            sample = ('Main: ' if r['variant']=='quality' else 'No substitution: ') + sample
        beats = r['share_text_beats_OAI flag']
        data.append([esc(sample),r['n']+'/'+r['n_feis'],esc(r['features']),r['model'],
                     interval(r,'auc_median','auc_p2.5','auc_p97.5'),
                     (f"{round(100*float(beats))}/100" if beats else '--')])
    longtable(name,str(source.relative_to(ROOT)),caption,key,r'p{3.6cm}rp{1.6cm}lp{3.7cm}r',
              ['Sample',r'$n$/sites','Features','Model','AUC (partition interval)','Wins'],data,
              r'Medians and 2.5th--97.5th percentiles over 100 facility-grouped five-fold partitions. Wins counts partitions with text AUC above the OAI-flag baseline on the same partition. This is a robustness summary, not a test or a sampling confidence interval. Unknown grades enter the OAI-flag baseline as non-OAI. LR, logistic regression; RF, random forest. The product-system sample contains inspections with at least one retained product-system observation.' if variants else
              r'The inspection target is whether more than half of baseline-active single-site ANDAs had more serious reports in quarters $+1$ to $+4$ than in quarters $-4$ to $-1$. Medians and 2.5th--97.5th percentiles describe 100 facility-grouped partitions. Wins counts partitions with text AUC above the OAI flag and is not a significance test. LR, logistic regression; RF, random forest.')


def lag_comparison() -> None:
    paths = [VAI / ('tables/lag_correlation_table_anda_pp'+suffix+'.csv')
             for suffix in ['', '_adj_n_andas', '_adj_n_ae_pre4q']]
    d = [rows(p) for p in paths]
    lookups = [{(r['feature'],r['lag']):r for r in group} for group in d]
    data = []
    for r in d[0]:
        key = (r['feature'],r['lag'])
        values = [lookup[key] for lookup in lookups]
        data.append([label(r['feature']),r['lag'].replace('n_ae_t','Q').replace('p','+'),
                     values[0]['n'] if len({x['n'] for x in values})==1 else '/'.join(x['n'] for x in values)] +
                    [f"{num(x['spearman_r'])}; {prob(x['p_value'])}" for x in values])
    longtable('s4_lags.tex','; '.join(str(p.relative_to(ROOT)) for p in paths),
              'Serious-report lag associations with and without facility-size controls. Each result is Spearman $\\rho$; $p$.',
              'tab:s4',r'p{3.8cm}lrp{2.4cm}p{2.4cm}p{2.4cm}',
              ['Signal','Quarter',r'$n$','Unadjusted (U)','ANDA control (A)','Prior-year control (B)'],data,
              r'A holds fixed the number of single-site ANDAs; B holds fixed serious-report volume in the four prior quarters. Each column is a separate family of 64 comparisons, with Bonferroni threshold $0.05/64$. The CSVs provide no correlation intervals. Q0 is the inspection quarter, followed by Q+1, Q+2 and Q+4. These are associations with report levels, not causal effects or tests of a post-inspection rise.')


def marketscan() -> None:
    source = VAI / 'tables/product_cell_all17.csv'
    data = [[label(r['feature']),r['n_cells']+'/'+r['n_plants'],
             interval(r,'beta_pct_pts','ci_lo','ci_hi',1),prob(r['p']),prob(r['p_holm17'])]
            for r in rows(source) if r['window'].startswith('main')]
    longtable('s6_ms_all17.tex',str(source.relative_to(ROOT)),
              'MarketScan abandonment ranks: all fixed signals, main product-cell analysis (2016Q3--2022Q4).',
              'tab:s6ms',r'p{5.5cm}rp{3.8cm}rr',
              ['Signal',r'Cells/sites',r'Points per SD (95\% CI)','$p$','Holm $p$'],data,
              'Positive estimates indicate a worse abandonment percentile among companies making the same API, form and strength. Models use product fixed effects and facility-clustered standard errors. The all-signal implementation differs slightly from the earlier hypothesis-feature implementation; the latter supplies the main-text 11.7-point estimate. Both are reported separately below.')
    source = VAI / 'tables/product_cell_results.csv'
    data = [[esc(r['text_window']),label(r['exposure']),r['n_cells']+'/'+r['n_plants'],
             interval(r,'beta_pct_pts','ci_lo','ci_hi',1),prob(r['p_holm'])]
            for r in rows(source) if r['outcome']=='abandonment (CCAE+MDCR)' and r['text_window']=='2018-2022']
    longtable('s6_ms_selected.tex',str(source.relative_to(ROOT)),
              'Earlier hypothesis-feature specification for MarketScan abandonment, retained for comparison.',
              'tab:s6msselected',r'lp{4cm}rp{4cm}r',
              ['Text years','Feature',r'Cells/sites',r'Points per SD (95\% CI)','Holm $p$'],data,
              'These features were examined after an initial look at the data; their adjusted p values do not turn this analysis into a confirmatory test.')
    source = VAI / 'tables/product_cell_numerator_sensitivity.csv'
    data = [[esc(r['numerator'].replace('_',' ')),label(r['feature']),r['n_cells']+'/'+r['n_plants'],
             interval(r,'beta_pct_pts','ci_lo','ci_hi',1),prob(r['p'])]
            for r in rows(source) if r['feature'] in ['data_integrity_llm_share','vc_laboratorycontrolssystem_share','di_share']]
    longtable('s6_ms_numerator.tex',str(source.relative_to(ROOT)),
              'MarketScan numerator sensitivity: data-integrity and laboratory-controls signals.', 'tab:s6numerator',
              r'p{3.5cm}p{3.5cm}rp{3.7cm}r', ['Numerator','Signal',r'Cells/sites',r'Points per SD (95\% CI)','$p$'],data,
              'The coverage-adjusted measure subtracts insurance loss from stopping after a switch. Clipping sets negative adjusted rates to zero. No-coverage-adjustment counts stopping without that subtraction. P values in this table are unadjusted.')
    source = VAI / 'tables/product_cell_all17.csv'
    data = [[esc(r['window'].replace('CCAE 7q ','')),label(r['feature']),r['n_cells']+'/'+r['n_plants'],
             interval(r,'beta_pct_pts','ci_lo','ci_hi',1),prob(r['p_holm17'])]
            for r in rows(source) if r['window'].startswith('CCAE') and r['feature'] in ['data_integrity_llm_share','vc_laboratorycontrolssystem_share','vc_qualitysystem_share']]
    longtable('s6_ms_time.tex',str(source.relative_to(ROOT)),
              'MarketScan associations in equal-length commercial-cohort windows.', 'tab:s6time',
              r'p{3.3cm}p{3.8cm}rp{3.7cm}r', ['Outcome window','Signal',r'Cells/sites',r'Points per SD (95\% CI)','Holm $p$'],data,
              'The 2023--2024 window is a temporal replication within the same product/facility setting, not an independent validation of the measurement instrument.')
    source = VAI / 'tables/product_cell_robustness.csv'
    longtable('s6_ms_robustness.tex',str(source.relative_to(ROOT)),
              'Additional checks for the earlier MarketScan hypothesis-feature models.', 'tab:s6msrobust',
              r'p{3.8cm}p{7.6cm}r', ['Feature','Check','Value'],
              [[label(r['exposure']),esc(r['check']),num(r['value'],4)] for r in rows(source)],
              'Permutation values are p values; other values are coefficient estimates in percentile points per SD. The source does not supply intervals for these checks.')
    source = VAI / 'tables/quality_score_flow.csv'
    longtable('s6_ms_flow.tex',str(source.relative_to(ROOT)),
              'MarketScan quality-score linkage and analysis flow.', 'tab:s6msflow',
              r'p{8cm}rrr', ['Step','Cells','Products','Sites'],
              [[esc(r['step']),r['n_cells'],num(r['n_products'],0),num(r['n_plants'],0)] for r in rows(source)],
              'Of the main 210 cells, 200 cells in 34 products with at least two linked facilities identify the product-fixed-effects slope. A cell represents a company-specific exact product, not a separate patient.')
    source = VAI / 'tables/quality_score_results.csv'
    longtable('s6_ms_score.tex',str(source.relative_to(ROOT)),
              'MarketScan quality-score associations: all fixed signals with product fixed effects and 2018--2022 text.',
              'tab:s6msscore',r'p{5.5cm}rp{3.8cm}rr',
              ['Signal',r'Cells/sites',r'Points per SD (95\% CI)','$p$','Holm $p$'],
              [[label(r['feature']),r['n_cells']+'/'+r['n_plants'],interval(r,'beta_pct_pts','ci_lo','ci_hi',1),
                prob(r['p']),prob(r['p_holm17'])] for r in rows(source) if r['spec']=='text 2018-2022, product FE'],
              'Higher quality-score rank denotes worse product performance. No text signal survives Holm correction. The score and abandonment rank share claims inputs and are not independent endpoints.')


def outcome_label(value: str) -> str:
    return {'DoD_score':'Total score','D_dissolution':'Dissolution','DMF':'DMF','NDMA_nitrosamines':'Nitrosamines','T_toxic':'Toxic elements'}.get(value, esc(value))


def valisure() -> None:
    base = TEXT / 'valisure_validation/outputs/20261019'
    source = base / 'fixed_signal_cohort_flow.csv'
    longtable('s6_valisure_flow.tex',str(source.relative_to(ROOT)),
              'Valisure linkage cohorts.', 'tab:s6valflow',r'p{4cm}rrrrr',
              ['Cohort','Source samples','Prior text','Text sites','Score cells','Score units'],
              [[esc(r['cohort'].replace('_',' '))]+[r[k] for k in ['source_samples','prior_text_samples','text_facilities','score_cells','shared_score_units']] for r in rows(source)],
              'The main cohort is all source unique. Score units can be shared across samples and facilities. Outcome-specific estimation samples are smaller than linkage totals.')
    source = base / 'fixed_signal_associations.csv'
    d = [r for r in rows(source) if r['cohort']=='all_source_unique']
    assert len(d)==85
    longtable('s6_valisure_associations.tex',str(source.relative_to(ROOT)),
              'Valisure main-cohort fixed-signal associations, complete 85-combination family.', 'tab:s6valassoc',
              r'p{2.2cm}p{4.2cm}rp{3.5cm}r', ['Outcome','Signal',r'Cells/sites',r'Points per SD (95\% CI)','Holm $p$'],
              [[outcome_label(r['outcome']),label(r['feature']),r['n_cells']+'/'+r['n_facilities'],
                interval(r,'effect_per_sd','ci_low','ci_high',2) if r['status']=='estimated' else ('Constant' if r['status']=='constant_outcome' else esc(r['status'].replace('_',' '))),prob(r['p_holm'])] for r in d],
              'Main models compare within exact API, form and strength, adjust for inspection age and observation count, weight shared score units once, and cluster uncertainty by connected plant/score-unit groups. Higher DoD score is better; higher component penalties are worse. The nitrosamine penalty is constant and cannot support an association estimate. The source variable NDMA nitrosamines denotes the broader nitrosamine category, not an NDMA concentration. No combination survives the 85-test Holm correction.')
    source = base / 'fixed_signal_prediction.csv'
    d = [r for r in rows(source) if r['cohort']=='all_source_unique']
    longtable('s6_valisure_prediction.tex',str(source.relative_to(ROOT)),
              'Valisure paired continuous-outcome prediction, main cohort.', 'tab:s6valpred',
              r'p{2.3cm}lr rr p{3.6cm}', ['Outcome','Model',r'Cells/sites','Base RMSE','Text RMSE',r'Difference (95\% CI)'],
              [[outcome_label(r['outcome']),r['model'] or '--',r['n_cells']+'/'+r['n_facilities'],num(r['baseline_rmse'],2),
                num(r['baseline_plus_fixed_text_rmse'],2),interval(r,'rmse_difference','difference_ci_low','difference_ci_high',2) if r['status']=='estimated' else ('Constant' if r['status']=='constant_outcome' else esc(r['status'].replace('_',' ')))] for r in d],
              'The baseline contains product, inspection classification, inspection age and observation count; the text model adds all 17 fixed signals. Five folds keep connected groups together. Negative RMSE differences favor text. Intervals bootstrap fixed out-of-fold predictions by connected group and are conditional on model training. They do not cover all model-selection uncertainty. Nitrosamine penalties are constant.')



def paired_and_cox() -> None:
    data = []
    for outcome,folder in [('Serious reports','_factory_outcome_dqa'),('Product-defect reports','_quality_factory_dqa')]:
        source = VAI / folder / 'tables/paired_text_filter.csv'
        for r in rows(source):
            data.append([outcome, r['n']+'/'+r['n_feis'],r['model'],num(r['auc_all_systems']),
                         num(r['auc_product_systems']),interval(r,'median_gap','gap_p2.5','gap_p97.5'),
                         f"{round(100*float(r['share_filter_wins']))}/100"])
    longtable('s3_paired_filter.tex','_factory_outcome_dqa and _quality_factory_dqa/tables/paired_text_filter.csv',
              'Paired product-system restriction on identical eligible inspections.', 'tab:s3paired',
              r'p{2.5cm}rlrrp{3.7cm}r',
              ['Outcome',r'\shortstack{Inspections/\\sites}','Model','All text','Filtered',r'Gap (partition interval)','Wins'],data,
              'The gap is filtered minus all-text AUC within a partition. The median gap need not equal the difference of the two median AUCs. Intervals and wins summarize 100 facility-grouped partitions, not sampling uncertainty or significance. No marginal AUC intervals are supplied in this paired-result file.')
    source = VAI / 'tables/time_to_quality_report.csv'
    longtable('s3_cox.tex',str(source.relative_to(ROOT)),
              'Cox associations with first post-inspection product-defect report.', 'tab:s3cox',
              r'p{2cm}p{4.7cm}rp{3.6cm}r', ['Sample','Signal',r'Pairs',r'HR (95\% CI)','Holm $p$'],
              [[esc(r['sample']),label(r['feature']),r['n_rows'],interval(r,'hr','ci_lo','ci_hi'),prob(r['p_holm17'])] for r in rows(source)],
              'Text hazard ratios are per SD; the OAI indicator compares OAI with all other included grades. Holm correction covers 17 text signals separately in each sample. OAI is a comparator outside that family. Models adjust for prior-year product-defect reporting and log(1 + prior-year serious reports), with facility-clustered standard errors. No text association survives correction. OAI unadjusted p values are 0.327 in the full sample and 0.384 with known grade.')


def main_models() -> None:
    sources = [('All serious reports', VAI/'tables/repeated_cv_summary.csv'),
               ('Product-defect reports',VAI/'tables/quality_variant_robustness.csv')]
    data = []
    for outcome,source in sources:
        data.append(r'\multicolumn{6}{l}{\textit{' + outcome + r'}} \\')
        previous_sample = None
        for r in rows(source):
            if r.get('variant','quality') != 'quality':
                continue
            group = r['comparison'][:2]
            # Retain exactly the model rows used in the October 19 draft.
            if outcome=='All serious reports':
                keep = group in ['F1','F2'] and (r['features']=='text' or r['model']=='LR')
            else:
                keep = (group=='F1' and (r['features']=='text' or r['model']=='LR')) or (group=='F3' and (r['features']=='text' or (r['features']=='OAI flag' and r['model']=='RF')))
            if not keep:
                continue
            if group=='F2' and r['features']=='FDA 3-class':
                continue
            sample={'F1':'Known grade','F2':'All inspections','F3':'Product systems'}[group]
            beats=r['share_text_beats_OAI flag']
            data.append([sample if sample!=previous_sample else '',r['n']+'/'+r['n_feis'] if sample!=previous_sample else '',esc(r['features']),r['model'],
                         interval(r,'auc_median','auc_p2.5','auc_p97.5'),
                         f"{round(100*float(beats))}/100" if beats else '--'])
            previous_sample = sample
    longtable('models.tex','; '.join(str(p.relative_to(ROOT)) for _,p in sources),
              'Exploratory discrimination of a post-inspection rise in reports.', 'tab:models',
              r'p{3.1cm}rp{2.2cm}lp{3.7cm}r',
              ['Sample',r'\shortstack{Inspections/\\sites}','Features','Model','AUC (partition interval)','Wins'],data,
              'Medians and 2.5th--97.5th percentiles over 100 facility-grouped five-fold partitions. Wins counts partitions with text AUC above the OAI flag on the identical split. Partition intervals measure sensitivity to partition choice, not sampling uncertainty; wins is a robustness summary, not a test. In samples including unknown grades, the OAI indicator codes an unknown grade as non-OAI. LR, logistic regression; RF, random forest.', floating=True)



def round2() -> None:
    source = EVAL/'round2_agreement_claude_vs_gpt.csv'
    held = {r['field']:r for r in rows(source) if r['model']=='claude_sonnet5' and r['subset']=='new50'}
    retest_source = EVAL/'round2_test_retest.csv'
    retest = {r['field']:r for r in rows(retest_source)}
    fields = [('violation_category','Manufacturing system'),('severity_tier','Severity, four tiers'),
              ('severity_tier (Major+Moderate collapsed)','Severity, three tiers'),
              ('severity_tier (Critical+Major vs rest)','Severity, Critical/Major split'),('scope','Scope'),
              ('root_cause_type','Root cause'),('remediation_signal','Remediation'),('repeat_flag','Repeat finding'),
              ('patient_risk_flag','Patient risk'),('contamination_flag','Confirmed contamination'),
              ('contamination_risk_flag','Contamination-control risk'),('investigation_flag','Investigation failure'),
              ('data_integrity_flag','Data integrity'),('POOLED (11 fields)','Pooled, 11 fields (raw severity)')]
    def agreement(r):
        return f"{100*float(r['pct']):.1f} ({100*float(r['ci_lo']):.1f}, {100*float(r['ci_hi']):.1f})"
    data=[[name,agreement(held[key]),agreement(retest[key])] for key,name in fields]
    longtable('round2.tex',str(source.relative_to(ROOT))+'; '+str(retest_source.relative_to(ROOT)),
              r'Round-2 held-out agreement with the blinded annotator and annotator test--retest agreement. Values are percentages with 95\% confidence intervals. Field-level intervals are Wilson intervals; pooled intervals bootstrap observations. Pooled denominators are 550 and 220 labels, respectively. The two alternative severity recodings are excluded from the 11-field pooled statistic.',
              'tab:round2',r'p{5.3cm}ll',['Field','Claude, 50 observations','Retest, 20 observations'],data,
              r'Four rules changed between rounds (data integrity, patient risk and the two contamination flags). Test--retest is a consistency reference, not an accuracy ceiling. There is one human annotator.',floating=True)

def faers_benchmark() -> None:
    directory = VAI_X/'20261021_faers_benchmark'
    source = directory/'benchmark_summary.csv'
    focused = [r for r in rows(source) if r['task']=='defect_product']
    overview=[]
    model_names={'LR':'Logistic regression','RF':'Random forest',
                 'SVM':'Support vector machine','GB':'Gradient boosting'}
    for model,name in model_names.items():
        values=[]
        for feature in ['FDA 3-class','text']:
            r=next(r for r in focused if r['model']==model and r['features']==feature)
            values.append(interval(r,'auc_median','auc_p025','auc_p975'))
        overview.append([name]+values)
    longtable('faers_models_main.tex',str(source.relative_to(ROOT)),
              'Product-defect reporting comparisons across four predictive models on the same 179 inspections at 97 facilities. LLM-derived inspection signals are computed from product-system observations.',
              'tab:faers_models_main',r'p{4cm}p{4.6cm}p{4.6cm}',
              ['Predictive model','FDA classification','LLM-derived inspection signals'],overview,
              r'Values are median AUCs with 2.5th--97.5th partition percentiles over the same 100 facility-grouped five-fold partitions. FDA classification uses the original NAI/VAI/OAI categories. Percentiles describe partition sensitivity, not sampling confidence intervals. Model settings were held fixed. SVM was chosen for the illustrative figure after this comparison; selecting the algorithm within each training set by nested cross-validation gives 0.601 (0.549, 0.648), with SVM selected in 70\% of outer folds. All four models remain reported. Complete outcomes, combined predictors and paired all-system comparisons are in Supplementary Information \suppsection{S11}.',floating=True)
    labels = {'serious_all': 'Serious reports', 'defect_all': 'Product-defect reports',
              'defect_product': 'Defects, product-system text', 'defect_all_paired': 'Defects, paired all-system text'}
    data=[]
    for task in labels:
        group=[r for r in rows(source) if r['task']==task]
        data.append(r'\multicolumn{5}{p{12.5cm}}{\textit{'+labels[task]+r': '+group[0]['n']+' inspections, '+group[0]['n_feis']+r' facilities}} \\')
        for model in ['LR','RF','SVM','GB']:
            for feature in ['FDA 3-class','text','text + FDA']:
                r=next(r for r in group if r['model']==model and r['features']==feature)
                delta='--' if not r['median_delta'] else f"{float(r['median_delta']):+.3f}"
                data.append([model,esc(feature),interval(r,'auc_median','auc_p025','auc_p975'),delta,r['min_folds']])
    longtable('faers_benchmark.tex',str(source.relative_to(ROOT)),
              'Fixed-algorithm FAERS comparisons using the original three FDA classifications on identical inspections.',
              'tab:benchmark',r'lp{3cm}p{4.4cm}rr',
              ['Model','Predictors','AUC (partition interval)',r'$\Delta$ vs grade','Folds'],data,
              'All 100 partitions retain all five folds. Intervals are partition percentiles, not confidence intervals; differences are paired median AUC differences. LR, logistic regression; RF, random forest; SVM, radial-basis support vector machine; GB, gradient boosting. Settings are fixed without tuning. The product-system and paired all-system rows use the same inspections. Additional algorithms are post hoc sensitivity checks; SVM was subsequently chosen for the main illustration after comparison.')


def switch_design() -> None:
    """S6: switch-design claims outcomes (scripts 18 and 21 in vai_signal_validation)."""
    names = {'cm10': 'Critical-or-Major share', 'di10': 'Data-integrity share', 'oai': 'OAI vs NAI/VAI'}
    events = {'er': 'ER visits', 'erdx': 'ER + drug-related', 'dx': 'Drug-related'}
    cohorts = {'all': 'All', 'NAI/VAI': 'NAI/VAI', 'known grade': 'Known class.'}
    source = VAI_X / '20261209_switch_outcome/results.csv'
    data = []
    for ev in ('er', 'erdx', 'dx'):
        for r in rows(source):
            if r['outcome'] != ev:
                continue
            data.append([events[ev] + (r' (post hoc)' if ev == 'dx' else ''), cohorts[r['cohort']], names[r['predictor']],
                         r['n'] + '/' + r['plants'], interval(r, 'est', 'lo', 'hi', 2), prob(r['p']),
                         prob(r['p_holm']) if r['p_holm'] else '--'])
    longtable('s6_switch_ratio.tex', str(source.relative_to(ROOT)),
              'Switch-design patient outcomes: change in post-inspection excess events relative to other manufacturers of the same product.',
              'tab:s6switch', r'p{2.7cm}p{1.6cm}p{3.4cm}rp{3.0cm}rr',
              ['Events', 'Cohort', 'Signal', 'n/sites', r'Points (95\% CI)', '$p$', 'Holm $p$'], data,
              r'Excess is $100\{(O+0.5)/(E+0.5)-1\}$, the percentage more events than expected from other manufacturers of the same product in the same quarter, in the four quarters after the inspection. Estimates are per 10 percentage points of the signal, or OAI versus NAI or VAI, from ordinary least squares adjusted for the pre-inspection excess and centered inspection year, with facility-clustered standard errors. The ER-visit rows for all inspections are the prespecified primary analysis; Holm correction covers the two text signals within each events-by-inspections group. Drug-related encounters were added after the primary result was seen.')
    source = VAI_X / '20261210_switch_raw_rates/results.csv'
    data = [[events[r['outcome']], cohorts[r['cohort']], names[r['predictor']], r['n'] + '/' + r['plants'],
             f"{float(r['rho_post']):.2f} ({prob(r['p_rho_post'])})",
             interval(r, 'RR', 'lo', 'hi', 3), prob(r['p']), f"{float(r['RR_nb']):.3f} ({prob(r['p_nb'])})"]
            for r in rows(source)]
    longtable('s6_switch_raw.tex', str(source.relative_to(ROOT)),
              'Switch-design sensitivity analysis: raw visit rates without the comparison to other manufacturers.',
              'tab:s6switchraw', r'p{1.8cm}p{1.5cm}p{2.6cm}rp{1.6cm}p{2.7cm}rp{1.7cm}',
              ['Events', 'Cohort', 'Signal', 'n/sites', r'$\rho$ ($p$)', r'Poisson RR (95\% CI)', '$p$', r'NB RR ($p$)'], data,
              r'Outcome is visits in the 90 days after switching to products made at the facility, per switch, in the four quarters after the inspection. $\rho$ is the Spearman correlation with the post-inspection rate. Rate ratios are per 10 percentage points, or OAI versus NAI or VAI, from Poisson regression with log switches as offset, adjusted for the log pre-inspection rate and centered inspection year, with facility-clustered standard errors. Poisson weights inspections by switch volume; the negative binomial (NB) fit, with dispersion estimated, weights them more evenly. This analysis was requested after the primary result and is not adjusted for multiple comparisons.')


if __name__ == '__main__':
    round2()
    main_models()
    paired_and_cox()
    descriptive()
    human()
    crossmodel()
    regex()
    keyword_human()
    within_vai()
    grade()
    exclusions()
    terms()
    cvtable('s3_defect_robustness.tex', VAI/'tables/quality_variant_robustness.csv',
            'Product-defect robustness: main definition and removal of substitution reports.', 'tab:s3', True)
    lag_comparison()
    cvtable('s5_per_anda.tex', VAI/'_per_anda_outcome_dqa/tables/repeated_cv_summary.csv',
            'Product-by-product serious-report outcome.', 'tab:s5')
    marketscan()
    switch_design()
    valisure()
    faers_benchmark()
