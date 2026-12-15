"""Draw manuscript figures from existing result files; no model fitting or API calls."""
from __future__ import annotations
import csv
import hashlib
import json
import os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR', '/private/tmp/483_matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TEXT = ROOT/'Analysis/Text Analysis'
EVAL = TEXT/'eval/results_and_notes'
# Expanded corpus (Redica Dec 2026 delivery, tag valisure43) is the paper's corpus since 15 Dec 2026.
# The agreement figure keeps the original 1,067-observation validation files.
VAI = TEXT/'vai_signal_validation_valisure43/outputs'
STEP00 = TEXT/'step00_redica_inspections_valisure43.csv'
STEP00_OBS = TEXT/'step00_redica_483_observations_valisure43.csv'
STEP01 = TEXT/'step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2_valisure43.csv'
STEP02 = TEXT/'step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2_valisure43.csv'
OUT = ROOT/'Paper/Text Analysis/figures'  # PDFs used by the paper
AUDIT = HERE/'figure_audit'  # PNG previews and count/metric audit files
SOURCES: set[Path] = set()
BLUE = '#24669a'
ORANGE = '#b05c19'
DARK = '#293947'
GRAY = '#707b84'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.labelcolor':DARK,'text.color':DARK,
                     'xtick.color':DARK,'ytick.color':DARK,'pdf.fonttype':42,'ps.fonttype':42,
                     'savefig.facecolor':'white'})


def read(path: Path) -> pd.DataFrame:
    SOURCES.add(path)
    return pd.read_csv(path)


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT/f'{name}.pdf',bbox_inches='tight',pad_inches=.15)
    fig.savefig(AUDIT/f'{name}.png',dpi=180,bbox_inches='tight',pad_inches=.15)
    plt.close(fig)


def panel(ax, text):
    ax.text(-.02,1.055,text,transform=ax.transAxes,fontweight='bold',fontsize=9,va='bottom')


def framework_canvas(height):
    """Print-size vector drawing with a shared typographic hierarchy."""
    fig, ax = plt.subplots(figsize=(7.2, height))
    fig.subplots_adjust(left=.02, right=.98, bottom=.015, top=.99)
    ax.set(xlim=(0, 1), ylim=(0, 1)); ax.axis('off')
    return fig, ax


def section_heading(ax, y, letter, title):
    ax.text(.015, y, letter, fontsize=11, fontweight='bold', va='top', color=DARK)
    ax.text(.055, y, title, fontsize=9.5, fontweight='bold', va='top')
    ax.plot([.015, .985], [y-.031, y-.031], color='#aab3bb', lw=.65)


def entity(ax, x, y, w, h, title, lines, *, key=None, fontsize=8):
    """Square entity card: source title, record unit, and explicit key."""
    from matplotlib.patches import Rectangle
    ax.add_patch(Rectangle((x, y), w, h, fc='white', ec='#86939e', lw=.8))
    ax.add_patch(Rectangle((x, y+h-.038), w, .038, fc='#edf1f4', ec='none'))
    ax.plot([x, x+w], [y+h-.038, y+h-.038], color='#aab3bb', lw=.55)
    ax.text(x+.012, y+h-.012, title, fontsize=8.2, fontweight='bold', va='top')
    ax.text(x+.012, y+h-.052, lines, fontsize=fontsize, va='top', linespacing=1.45)
    if key:
        ax.text(x+.012, y+.018, key, fontsize=7.4, color=BLUE, va='bottom', fontweight='bold')


def connector(ax, start, end, label=None, *, dashed=False, label_y=None):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>', mutation_scale=9,
                                color='#526575', lw=.85,
                                linestyle='--' if dashed else '-'))
    if label:
        ax.text((start[0]+end[0])/2,
                label_y if label_y is not None else (start[1]+end[1])/2+.012,
                label, ha='center', va='bottom', fontsize=7.3, color=BLUE,
                bbox=dict(facecolor='white', edgecolor='none', pad=1.2))


def pipeline():
    """Measurement architecture with a source-verified example and estimand."""
    ins=read(STEP00)
    obs=read(STEP01)
    kept=ins[ins.keep]
    assert (len(obs),len(ins),ins.fei.nunique(),len(kept),kept.fei.nunique())==(2910,687,203,604,200)
    example=obs[(obs.fei==3005208599)&(obs.insp_date=='2024-01-18')&(obs.obs_num.astype(str)=='6')].iloc[0]
    header='Employees engaged in the manufacture and processing of a drug product lack the training required to perform their assigned functions.'
    detail='This is a repeat observation from the last FDA inspection conducted October 9-11 and 15-18, 2019.'
    normalized=' '.join(example.obs_text_clean.split())
    assert header in normalized and detail in normalized
    assert example.violation_category=='QualitySystem' and example.severity_tier=='Moderate'
    assert str(example.repeat_flag_llm).lower()=='true'
    fig,ax=framework_canvas(7.6)
    section_heading(ax,.985,'a','Observation text and an auditable structured record')
    ax.text(.025,.932,'STANDARDIZED CITATION STATEMENT',fontsize=7.2,color=GRAY,fontweight='bold',va='top')
    ax.text(.025,.907,'Employees engaged in the manufacture and processing\nof a drug product lack the training required to perform\ntheir assigned functions.',fontsize=8,va='top',linespacing=1.4)
    ax.text(.025,.838,'FACILITY-SPECIFIC EVIDENCE',fontsize=7.2,color=BLUE,fontweight='bold',va='top')
    ax.text(.025,.813,'This is a repeat observation from the last FDA inspection\nconducted October 9-11 and 15-18, 2019.',fontsize=8,va='top',linespacing=1.4)
    ax.text(.025,.758,'18 January 2024  |  Observation 6  |  FEI 3005208599',fontsize=7.1,color=GRAY,va='top')
    connector(ax,(.565,.844),(.638,.844))
    entity(ax,.65,.774,.325,.158,'Selected recorded labels',
           'System        Quality System\nSeverity      Moderate\nRepeat        Yes',fontsize=8)
    ax.text(.65,.759,'Model outputs; not adjudicated labels',fontsize=7.1,color=GRAY,va='top')

    section_heading(ax,.711,'b','Coding instrument, constrained extraction and evaluation')
    entity(ax,.025,.517,.28,.139,'Coding instrument',
           'FDA manufacturing systems\nStudy-specific decision rules\nExpert review and development',fontsize=7.7)
    entity(ax,.36,.517,.28,.139,'Structured extraction',
           'Claude Sonnet 5\n11 fields + supporting quote\nProvider-specific schema',fontsize=7.7)
    entity(ax,.695,.517,.28,.139,'Programmatic checks',
           'Allowed values; quote match\nContamination exclusivity\nPatient-risk consistency',fontsize=7.7)
    connector(ax,(.31,.58),(.355,.58));connector(ax,(.645,.58),(.69,.58))
    ax.text(.025,.489,'AGREEMENT EVALUATION',fontsize=7.2,fontweight='bold',color=BLUE,va='top')
    for x,head,body in [(.025,'Held-out annotation','50 observations\nBlinded human coding'),
                        (.275,'Human test-retest','20 hidden repeats\nWithin-annotator consistency'),
                        (.525,'Model portability','Second language model\nShared conceptual schema'),
                        (.775,'Method comparison','Keyword rules\nLabel agreement')]:
        ax.text(x,.462,head,fontsize=7.8,fontweight='bold',va='top')
        ax.text(x,.439,body,fontsize=7.5,va='top',linespacing=1.4)
    connector(ax,(.835,.511),(.835,.478),dashed=True)

    section_heading(ax,.369,'c','Observation-to-inspection aggregation and comparison')
    entity(ax,.025,.195,.285,.119,'Observation-level codes',
           'One record per written finding\nGrouped by FEI + inspection date',fontsize=7.7)
    entity(ax,.395,.185,.58,.139,'LLM-derived inspection signals',
           'Counts, shares and system co-occurrence indicators\nCross-inspection citation matching for repeat measures',fontsize=7.7)
    ax.text(.41,.203,r'Example: $s_i^{CM}=n_i^{CM}/n_i$  (Critical-or-Major share)',fontsize=8.5,va='bottom',color=BLUE)
    connector(ax,(.315,.251),(.39,.251))
    connector(ax,(.55,.18),(.26,.129));connector(ax,(.81,.18),(.76,.129))
    ax.text(.26,.116,'Regulatory comparison',ha='center',va='top',fontsize=8.2,fontweight='bold')
    ax.text(.26,.09,'Between- and within-class variation\nNAI / VAI / OAI',ha='center',va='top',fontsize=7.8,linespacing=1.4)
    ax.text(.76,.116,'Exploratory outcome associations',ha='center',va='top',fontsize=8.2,fontweight='bold')
    ax.text(.76,.09,'FAERS reports; claims; laboratory scores\nSource-specific linkage and eligibility',ha='center',va='top',fontsize=7.8,linespacing=1.4)
    ax.text(.5,.018,'Classification and outcome data enter only the downstream comparisons.',ha='center',va='bottom',fontsize=7.3,color=GRAY)
    save(fig,'figure1_pipeline')


def linkage():
    """Conceptual data model; join keys are not patient/lot attribution."""
    # Source headers establish the actual identifiers used in the two core joins.
    for path, required in [
        (ROOT/'Data/19 - ProPublica/raw/ndc_fei.csv', {'ndc','anda','fei'}),
        (STEP00_OBS, {'fei','insp_date','obs_num'}),
        (ROOT/'Data/15 - FDA - Adverse Event/processed/faers_all_drugs_anda_linked_2015Q1_2026Q1.csv',
         {'caseid','appl_no','period'})]:
        SOURCES.add(path)
        with path.open() as f:
            assert required.issubset(next(csv.reader(f))), path
    import textwrap
    fig,ax=framework_canvas(7.4)
    def paragraph(text, width=30):
        return textwrap.fill(text, width=width, break_long_words=False)
    section_heading(ax,.985,'a','Inspection records and product identifiers')
    entity(ax,.025,.77,.27,.159,'Valisure-tested products',
           paragraph('Laboratory-tested products are identified by their National Drug Codes.'),
           key='Product identifier: NDC',fontsize=7.8)
    entity(ax,.365,.77,.27,.159,'Product-facility links',
           paragraph('Product crosswalks connect NDCs to facility identifiers.'),
           key='Lookup: NDC → FEI',fontsize=7.8)
    entity(ax,.705,.77,.27,.159,'Redica inspection records',
           paragraph('Narratives and classifications describe findings at each facility visit.'),
           key='Key: FEI + inspection date',fontsize=7.8)
    connector(ax,(.3,.848),(.36,.848),'NDC',label_y=.859)
    connector(ax,(.64,.848),(.7,.848),'FEI',label_y=.859)
    ax.text(.025,.744,'An FEI identifies a facility; the inspection date identifies a particular visit.',fontsize=7.7,color=GRAY,va='top')

    section_heading(ax,.69,'b','Linking FAERS reports to inspected facilities')
    entity(ax,.025,.465,.27,.17,'FAERS generic-drug extract',
           paragraph('Drug records identify reported generic applications by ANDA number.'),
           key='Identifiers: case ID; ANDA',fontsize=7.8)
    entity(ax,.365,.465,.27,.17,'ProPublica Rx Inspector',
           paragraph('The mapping links generic-drug applications to manufacturing facilities.'),
           key='Bridge: ANDA → FEI',fontsize=7.8)
    entity(ax,.705,.465,.27,.17,'Inspection profiles',
           paragraph('LLM-derived inspection signals summarize each inspection at a facility.'),
           key='Key: FEI + inspection date',fontsize=7.8)
    connector(ax,(.3,.55),(.36,.55),'ANDA',label_y=.561)
    connector(ax,(.64,.55),(.7,.55),'FEI',label_y=.561)
    ax.text(.025,.44,'Retain applications linked to one facility in the complete mapping.',fontsize=7.8,color=BLUE,va='top')
    stages=[(.025,.22,'Qualifying case-ANDA','Count each case-ANDA pair once.'),
            (.28,.20,'ANDA-quarter counts','Count reports by application and quarter.'),
            (.515,.20,'FEI-quarter counts','Sum counts for applications at one facility.'),
            (.75,.225,'Inspection windows','Compare four quarters before and after inspection.')]
    for x,w,head,body in stages:
        ax.plot([x,x+w],[.394,.394],color='#86939e',lw=.8)
        ax.text(x,.382,head,fontsize=7.6,fontweight='bold',va='top')
        ax.text(x,.356,paragraph(body,25),fontsize=7.5,va='top',linespacing=1.4)
    for x1,x2 in [(.247,.275),(.482,.51),(.717,.745)]:
        connector(ax,(x1,.35),(x2,.35))
    ax.text(.025,.28,'Reports cover eligible applications at inspected facilities, including products not tested by Valisure.',fontsize=7.5,color=GRAY,va='top')

    section_heading(ax,.238,'c','Linking claims and laboratory outcomes to inspection profiles')
    ax.text(.025,.183,'SOURCE AND UNIT',fontsize=7.1,fontweight='bold',color=GRAY,va='top')
    ax.text(.46,.183,'FACILITY LINK',fontsize=7.1,fontweight='bold',color=GRAY,va='top')
    ax.text(.755,.183,'OUTCOME',fontsize=7.1,fontweight='bold',color=GRAY,va='top')
    for y,src,bridge,target in [
        (.151,'MarketScan: company × exact product','Company/product → FEI','Stopping refills after a switch'),
        (.101,'Valisure: tested sample / NDC','Sample/NDC → FEI','Laboratory quality score')]:
        ax.text(.025,y,src,fontsize=7.8,va='top')
        connector(ax,(.405,y-.007),(.45,y-.007))
        ax.text(.46,y,bridge,fontsize=7.6,va='top')
        connector(ax,(.702,y-.007),(.744,y-.007))
        ax.text(.755,y,target,fontsize=7.5,va='top')
    ax.text(.025,.042,'Each analysis uses its own eligible product matches and inspection time windows.',fontsize=7.5,color=GRAY,va='top')
    save(fig,'figure2_data_linkage')


# One shared row specification prevents visual mismatches between the panels.
AGREEMENT_ROWS=[
 ('repeat_flag','repeat_flag_llm','Repeat finding'),
 ('contamination_flag','contamination_flag_llm','Confirmed contamination'),
 ('investigation_flag','investigation_flag_llm','Investigation failure'),
 ('data_integrity_flag','data_integrity_flag_llm','Data integrity'),
 ('patient_risk_flag','patient_risk_flag_llm','Patient risk'),
 ('violation_category','violation_category','Manufacturing system'),
 ('contamination_risk_flag','contamination_risk_flag_llm','Contamination-control risk'),
 ('severity_tier','severity_tier','Severity, 4 tiers'),
 ('scope','scope','Scope'),
 ('root_cause_type','root_cause_type','Root cause'),
 ('remediation_signal','remediation_signal','Remediation'),
 ('severity_tier (Critical+Major vs rest)','severity_tier_critmajor','Severity, 2 groups'),
]


def agreement():
    held=read(EVAL/'round2_agreement_claude_vs_gpt.csv')
    held=held[(held.model=='claude_sonnet5')&(held.subset=='new50')].set_index('field')
    repeat=read(EVAL/'round2_test_retest.csv').set_index('field')
    cross=read(EVAL/'claude_vs_gpt_agreement.csv').set_index('field')
    from agreement_measurements import SEVERITY_SOURCES, two_group_severity_agreement
    from generate_manuscript_tables import wilson
    SOURCES.update(SEVERITY_SOURCES)
    derived=two_group_severity_agreement()
    cross.loc[derived['field'], ['n','agreement','kappa']]=[
        derived['n'],derived['agreement'],derived['kappa']]
    derived['wilson_95_interval_percent']=wilson(derived['agree'],derived['n'])
    derived['source_sha256']={str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in SEVERITY_SOURCES}
    OUT.mkdir(exist_ok=True)
    (AUDIT/'figure2_agreement_derived_metrics.json').write_text(json.dumps(derived,indent=2)+'\n')
    rows=sorted(AGREEMENT_ROWS,key=lambda r: float(cross.loc[r[1],'agreement']),reverse=True)
    fig,axes=plt.subplots(2,1,figsize=(7.2,7.9),sharey=True,gridspec_kw={'hspace':.52})
    for delta,d,label,color in [(-.14,held,'Claude vs annotator (n = 50)',BLUE),
                              (.14,repeat,'Annotator retest (n = 20)',ORANGE)]:
        for i,(key,_,_) in enumerate(rows):
            r=d.loc[key];m=100*r.pct;lo=100*r.ci_lo;hi=100*r.ci_hi
            axes[0].errorbar(m,i+delta,xerr=[[m-lo],[hi-m]],fmt='o',color=color,capsize=2,ms=4,
                             label=label if i==0 else None)
    axes[0].legend(loc='upper right',bbox_to_anchor=(1,-.14),frameon=False,fontsize=7.8,ncol=1)
    for i,(_,key,_) in enumerate(rows):
        r=cross.loc[key];n=int(r['n']);m=100*r.agreement
        lo,hi=[float(x) for x in wilson(round(r.agreement*n),n).split('--')]
        axes[1].errorbar(m,i,xerr=[[m-lo],[hi-m]],fmt='o',ms=4,color=BLUE,capsize=2)
    for ax in axes:
        ax.set(yticks=range(len(rows)),yticklabels=[r[2] for r in rows],xlim=(35,103),
               ylim=(len(rows)-.5,-.8))
        ax.tick_params(axis='y',labelleft=True,labelsize=8.2)
        ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
    axes[0].set_xlabel('Exact agreement (%)')
    axes[1].set_xlabel('Exact agreement (%)')
    panel(axes[0],'a   Held-out and test-retest agreement')
    panel(axes[1],'b   Claude and GPT-5-mini')
    fig.subplots_adjust(left=.37,right=.98,bottom=.07,top=.94)
    save(fig,'figure2_agreement')


def descriptive():
    """Corpus composition and within-system data-integrity rates; no inference."""
    source = STEP01
    d = read(source)
    assert len(d) == 2910
    categories = [
        ('FacilitiesEquipmentSystem', 'Facilities and\nequipment'),
        ('LaboratoryControlsSystem', 'Laboratory controls'),
        ('QualitySystem', 'Quality system'),
        ('ProductionSystem', 'Production'),
        ('MaterialsSystem', 'Materials'),
        ('PackagingLabelingSystem', 'Packaging and\nlabeling'),
        ('Other', 'Other'),
    ]
    severity = ['Critical', 'Major', 'Moderate', 'Minor']
    flags = [
        ('contamination_risk_flag_llm', 'Contamination-control\nrisk'),
        ('investigation_flag_llm', 'Investigation failure'),
        ('patient_risk_flag_llm', 'Patient risk'),
        ('data_integrity_flag_llm', 'Data integrity'),
        ('contamination_flag_llm', 'Confirmed\ncontamination'),
        ('repeat_flag_llm', 'Repeat finding'),
    ]
    normalized = {}
    for field, _ in flags:
        s = d[field].astype(str).str.lower()
        assert s.isin(['true', 'false']).all()
        normalized[field] = s.eq('true')
    system_n = [int(d.violation_category.eq(key).sum()) for key, _ in categories]
    severity_n = [int(d.severity_tier.eq(key).sum()) for key in severity]
    assert sum(system_n) == sum(severity_n) == len(d)
    di_n = [int((d.violation_category.eq(key) & normalized['data_integrity_flag_llm']).sum())
            for key, _ in categories]
    assert sum(di_n) == 506
    panels = [
        ([label for _, label in categories], system_n, [len(d)]*7,
         'a   Manufacturing system', BLUE, False),
        (severity, severity_n, [len(d)]*4,
         'b   Severity', BLUE, False),
        ([label for _, label in flags], [int(normalized[key].sum()) for key, _ in flags],
         [len(d)]*6, 'c   Binary findings', BLUE, False),
        ([label for _, label in categories], di_n, system_n,
         'd   Data integrity within systems', ORANGE, True),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.1))
    audit = {}
    for ax, (labels, counts, denominators, title, color, conditional) in zip(axes.flat, panels):
        values = 100*np.array(counts)/np.array(denominators)
        y = np.arange(len(labels))
        ax.barh(y, values, color=color, height=.56, alpha=.94)
        ax.set(yticks=y, yticklabels=labels, ylim=(len(labels)-.4, -.6),
               xlim=(0, 65), xticks=[0, 20, 40, 60])
        ax.tick_params(axis='both', labelsize=10)
        ax.set_xlabel('Within-system observations (%)' if conditional else 'All observations (%)', fontsize=10)
        ax.set_title(title, loc='left', fontweight='bold', fontsize=11, pad=14)
        ax.grid(axis='x', color='#e5e9ed', lw=.6)
        ax.set_axisbelow(True)
        ax.spines['left'].set_visible(False)
        ax.tick_params(axis='y', length=0, pad=8)
        for i, (value, count, denominator) in enumerate(zip(values, counts, denominators)):
            label = f'{value:.1f}% ({count}/{denominator})' if conditional else f'{value:.1f}% ({count})'
            ax.text(value+1.1, i, label, va='center', fontsize=9.2, clip_on=False)
        audit[title] = [dict(label=label.replace('\n', ' '), count=count,
                             denominator=denom, percent=float(value))
                        for label, count, denom, value in zip(labels, counts, denominators, values)]
    fig.subplots_adjust(left=.23, right=.96, bottom=.08, top=.94, wspace=1.12, hspace=.55)
    save(fig, 'figure3_corpus_profile')
    audit['source'] = str(source.relative_to(ROOT))
    audit['sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
    (AUDIT/'figure3_corpus_profile_counts.json').write_text(json.dumps(audit, indent=2)+'\n')


def grade():
    """Two comparable examples in the main paper; full variance analysis in SI."""
    ins = read(STEP00)
    features = read(STEP02)
    merged = ins[ins.keep & ins.dqa_grade.isin(['NAI', 'VAI', 'OAI'])].merge(
        features, left_on=['fei', 'insp_date'], right_on=['fei', 'snapshot_date'], validate='one_to_one')
    assert len(merged) == 481 and merged.fei.nunique() == 184
    grades = ['NAI', 'VAI', 'OAI']
    grade_n = [int(merged.dqa_grade.eq(g).sum()) for g in grades]
    assert grade_n == [24, 385, 72]
    specs = [
        ('severity_critmajor_share', 'a   Critical-or-Major share',
         'Observations coded\nCritical or Major (%)'),
        ('data_integrity_llm_share', 'b   Data-integrity share',
         'Observations flagged\nfor data integrity (%)'),
    ]
    fig, axes = plt.subplots(2, 1, figsize=(6.8, 6.4), gridspec_kw={'hspace': .53})
    rng = np.random.default_rng(483)
    audit = {}
    for ax, (feature, title, ylabel) in zip(axes, specs):
        groups = [100*merged.loc[merged.dqa_grade.eq(g), feature].to_numpy() for g in grades]
        ax.boxplot(groups, positions=range(3), widths=.45, showfliers=False,
                   medianprops={'color': DARK, 'lw': 1.5}, boxprops={'color': GRAY},
                   whiskerprops={'color': GRAY}, capprops={'color': GRAY})
        for i, values in enumerate(groups):
            ax.scatter(i+rng.uniform(-.17, .17, len(values)), values, s=17, alpha=.62,
                       color=[GRAY, BLUE, ORANGE][i], edgecolors='none', zorder=3)
        ax.set(xticks=range(3), xticklabels=[f'{g}\nn = {n}' for g, n in zip(grades, grade_n)],
               ylim=(-4, 105), yticks=[0, 25, 50, 75, 100], ylabel=ylabel)
        ax.grid(axis='y', alpha=.13); ax.set_axisbelow(True)
        panel(ax, title)
        audit[feature] = {grade: {'n': len(values), 'positive': int((values > 0).sum()),
                                 'median_percent': float(np.median(values)),
                                 'minimum_percent': float(values.min()), 'maximum_percent': float(values.max())}
                          for grade, values in zip(grades, groups)}
        if feature == 'severity_critmajor_share':
            median = np.median(groups[2])
            assert int((groups[1] >= median).sum()) == 89
            ax.axhline(median, color=ORANGE, lw=1, ls='--', label='OAI median')
            ax.legend(loc='lower right', frameon=False, fontsize=8)
            audit[feature]['vai_at_or_above_oai_median'] = 89
        else:
            assert int((groups[1] > 0).sum()) == 151
    fig.subplots_adjust(left=.17, right=.98, top=.94, bottom=.08)
    save(fig, 'figure3_grade')
    audit['inputs'] = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                       for path in [STEP00, STEP02]}
    (AUDIT/'figure4_grade_examples_counts.json').write_text(json.dumps(audit, indent=2)+'\n')

    # Preserve the complete descriptive comparison outside the main narrative.
    d = read(VAI/'tables/within_grade_spread.csv')
    labels={'multi_domain_insp':'Three or more systems','severity_critmajor_share':'Critical-or-Major share',
     'n_qualitysystem_obs':'Quality-system count','patient_risk_llm_share':'Patient-risk share',
     'contamination_llm_share':'Confirmed-contamination share','joint_qualitysystem_production':'Quality + production',
     'joint_contamination_labcontrols':'Laboratory + facilities/equipment',
     'joint_labcontrols_qualitysystem':'Laboratory + quality', 'investigation_llm_share':'Investigation-failure share',
     'joint_labcontrols_dataintegrity':'Laboratory + data integrity',
     'n_laboratorycontrolssystem_obs':'Laboratory-controls count','scope_facilitywide_share':'Facility-wide scope share',
     'data_integrity_llm_share':'Data-integrity share','repeat_cross_insp_share':'Cross-inspection repeat share',
     'cultural_root_cause_share':'Cultural-root-cause share',
     'vc_laboratorycontrolssystem_share':'Laboratory-controls share','vc_qualitysystem_share':'Quality-system share'}
    vals = 100*d.eta2_grade.to_numpy(); y = np.arange(len(d))
    fig, ax = plt.subplots(figsize=(6.8, 5.2))
    ax.barh(y, vals, color=BLUE, height=.68)
    ax.set(yticks=y, yticklabels=[labels[x] for x in d.feature], ylim=(len(d)-.4, -.7),
           xlim=(0, 10), xlabel='Between-grade share of total variation (%)')
    ax.axvline(np.median(vals), color=ORANGE, lw=1, ls='--')
    ax.text(np.median(vals)+.12, 15.5, f'Median {np.median(vals):.1f}%', fontsize=8, color=ORANGE)
    ax.grid(axis='x', alpha=.15); ax.set_axisbelow(True)
    fig.subplots_adjust(left=.43, right=.98, bottom=.11, top=.98)
    save(fig, 'supplementary_grade_variance')


def outcomes():
    data=read(VAI/'20261021_faers_benchmark/benchmark_summary.csv')
    # Display choice made after the four-model comparison; all models stay in Table 1.
    display_model='SVM'
    tasks=[('serious_all','Serious adverse-event reports'),('defect_all','Product-defect reports'),
           ('defect_product','Product-defect reports\nProduct-system observations')]
    fig,ax=plt.subplots(figsize=(6.8,3.8))
    labels=[]
    displayed=[]
    for i,(task,name) in enumerate(tasks):
        d=data[(data.task==task)&(data.model==display_model)]
        assert d.n.nunique()==1
        labels.append(name+' (n = '+str(int(d.n.iloc[0]))+')')
        for feature,offset,color,legend in [('FDA 3-class',-.12,GRAY,'FDA classification (3 categories)'),
                                            ('text',.12,BLUE,'LLM-derived inspection signals')]:
            r=d[d.features==feature].iloc[0]
            displayed.append({k:r[k].item() if hasattr(r[k],'item') else r[k]
                              for k in ['task','model','features','n','n_feis','auc_median','auc_p025','auc_p975']})
            ax.errorbar(r.auc_median,i+offset,
                        xerr=[[r.auc_median-r.auc_p025],[r.auc_p975-r.auc_median]],
                        fmt='o',ms=5,color=color,capsize=3,label=legend if i==0 else None)
    ax.set(yticks=range(3),yticklabels=labels,ylim=(2.5,-.7),xlim=(.30,.80),
           xlabel='AUC (support vector machine; median across partitions)')
    ax.axvline(.5,color='#8d9398',lw=1,ls='--');ax.grid(axis='x',alpha=.15)
    ax.legend(loc='upper center',bbox_to_anchor=(.48,1.17),frameon=False,fontsize=8)
    fig.subplots_adjust(left=.42,right=.98,top=.84,bottom=.17)
    save(fig,'figure4_outcomes')
    (AUDIT/'figure5_outcomes_display_metrics.json').write_text(json.dumps({
        'display_model':display_model,
        'selection':'Illustrative display chosen after inspecting the four-model comparison; not an independently selected winner.',
        'displayed':displayed},indent=2)+'\n')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--figure',choices=['all','pipeline','linkage','framework','agreement','descriptive','grade','outcomes'],default='all')
    args=parser.parse_args()
    if args.figure in ('all','pipeline','framework'):
        pipeline()
    if args.figure in ('all','linkage','framework'):
        linkage()
    if args.figure in ('all','agreement'):
        agreement()
    if args.figure in ('all','descriptive'):
        descriptive()
    if args.figure in ('all','grade'):
        grade()
    if args.figure in ('all','outcomes'):
        outcomes()
    manifest={}
    if args.figure!='all' and (AUDIT/'figure_source_manifest.json').exists():
        manifest=json.loads((AUDIT/'figure_source_manifest.json').read_text())
    manifest.update({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(SOURCES)})
    (AUDIT/'figure_source_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Created', 'six figures' if args.figure=='all' else args.figure+' figure(s)', 'from',len(SOURCES),'unchanged source files.')
