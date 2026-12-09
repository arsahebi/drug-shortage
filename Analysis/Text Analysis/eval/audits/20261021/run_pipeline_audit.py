"""Recompute manuscript evidence in isolation; never call extraction APIs.

All scratch outputs are kept below this audit directory. Existing source,
production panels, validation labels and earlier results remain read-only.
"""
from pathlib import Path
import ast
import contextlib
import hashlib
import importlib.util
import json
import sys
import traceback
import numpy as np
import pandas as pd
from scipy import stats
from joblib import Parallel, delayed

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
TEXT=ROOT/'Analysis/Text Analysis'
VAI=TEXT/'vai_signal_validation'
PAPER=ROOT/'Paper/Text Analysis'
CHECKS=[]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def record(name,passed,detail=''):
    CHECKS.append(dict(check=name,passed=bool(passed),detail=str(detail)))
    (HERE/'checks.json').write_text(json.dumps(CHECKS,indent=2)+'\n')
def same_csv(a,b,sort=None,atol=1e-12):
    x,y=pd.read_csv(a),pd.read_csv(b)
    if sort:
        x=x.sort_values(sort).reset_index(drop=True);y=y.sort_values(sort).reset_index(drop=True)
    pd.testing.assert_frame_equal(x,y,check_dtype=False,check_exact=False,atol=atol,rtol=1e-11)
def stage(name,fn):
    print('START',name,flush=True)
    try:fn();record(name,True)
    except Exception as e:record(name,False,traceback.format_exc());print('FAIL',name,type(e).__name__,str(e),flush=True)
    print('DONE',name,flush=True)

def inventory():
    data=[]
    for p in sorted(TEXT.rglob('*.py')):
        if '/audits/' in str(p):continue
        source=p.read_text();tree=ast.parse(source)
        legacy=any(s in str(p) for s in ['old_not_current_pipeline','pre_20260929_rerun_backup'])
        data.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),lines=len(source.splitlines()),
                         scope='legacy/not used for current claims' if legacy else 'current/research support',
                         functions=[dict(name=n.name,line=n.lineno,end=n.end_lineno) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))],
                         imports=sorted({ast.unparse(n) for n in ast.walk(tree) if isinstance(n,(ast.Import,ast.ImportFrom))})))
    (HERE/'code_inventory.json').write_text(json.dumps(data,indent=2)+'\n')
    record('all_text_analysis_python_sources_parse',True,f'{len(data)} files; legacy files catalogued separately')

def raw():
    m=load('raw_audit',TEXT/'00_load_redica_obs.py')
    m.OUT_CSV=HERE/'raw_observations.csv';m.OUT_INSP_CSV=HERE/'raw_inspections.csv'
    m.main()
    same_csv(m.OUT_CSV,TEXT/'step00_redica_483_observations.csv')
    same_csv(m.OUT_INSP_CSV,TEXT/'step00_redica_inspections.csv')
    o=pd.read_csv(m.OUT_CSV);i=pd.read_csv(m.OUT_INSP_CSV)
    assert (len(o),len(i),o.fei.nunique())==(1067,246,98)
    keep=i.loc[i.keep];k=o.merge(keep[['fei','insp_date']],on=['fei','insp_date'],validate='many_to_one')
    assert (len(k),len(keep),keep.fei.nunique())==(985,213,93)
    assert o.insp_date.min()=='2018-01-16' and o.insp_date.max()=='2026-04-21'
    record('raw_corpus_and_selection_counts',True)

def aggregate():
    m=load('aggregate_audit',TEXT/'02_aggregate_fei_features.py')
    o=pd.read_csv(TEXT/'step01_redica_483_obs_llm_signals_anthropic_claudesonnet5_v2.csv')
    g=pd.read_csv(TEXT/'step01_redica_483_obs_llm_signals_openai_v2.csv')
    keys=['fei','insp_date','obs_num']
    for d in [o,g]:
        assert not d.duplicated(keys).any() and len(d)==1067
        assert d.extraction_status.isin(['ok','partial']).all()
        assert not (d.contamination_flag_llm & d.contamination_risk_flag_llm).any()
    record('retained_provider_labels_status_and_exclusivity',True,
           {'Claude':o.model_name.value_counts().to_dict(),'GPT':g.model_name.value_counts().to_dict()})
    insp=pd.read_csv(TEXT/'step00_redica_inspections.csv')
    o=o.merge(insp.loc[insp.keep,['fei','insp_date']],on=['fei','insp_date'],validate='many_to_one')
    for system in ['all','product']:
        d=o if system=='all' else o.loc[o.violation_category.isin(m.PRODUCT_SYSTEMS)]
        path=HERE/('aggregation_'+system+'.csv')
        m._run_aggregation(d.copy(),path,'audit only','v2')
        suffix='' if system=='all' else '_prodsys'
        same_csv(path,TEXT/f'step02_483_fei_text_features_timeseries_redica_claudesonnet5_v2{suffix}.csv')
    # Independently verify all 17 features without the aggregation helper.
    d=pd.read_csv(HERE/'aggregation_all.csv');group=o.groupby(['fei','insp_date'])
    z=group.apply(lambda a:pd.Series({
        'severity_critmajor_share':a.severity_tier.isin(['Critical','Major']).mean(),
        **{out:a[field].astype(str).str.lower().eq('true').mean() for out,field in [
            ('contamination_llm_share','contamination_flag_llm'),('data_integrity_llm_share','data_integrity_flag_llm'),
            ('patient_risk_llm_share','patient_risk_flag_llm'),('investigation_llm_share','investigation_flag_llm')]},
        'scope_facilitywide_share':a.scope.eq('FacilityWide').mean(),
        'cultural_root_cause_share':a.root_cause_type.eq('Cultural').mean(),
        'vc_laboratorycontrolssystem_share':a.violation_category.eq('LaboratoryControlsSystem').mean(),
        'vc_qualitysystem_share':a.violation_category.eq('QualitySystem').mean(),
        'n_laboratorycontrolssystem_obs':a.violation_category.eq('LaboratoryControlsSystem').sum(),
        'n_qualitysystem_obs':a.violation_category.eq('QualitySystem').sum(),
        'joint_labcontrols_qualitysystem':int(a.violation_category.eq('LaboratoryControlsSystem').any() and a.violation_category.eq('QualitySystem').any()),
        'joint_labcontrols_dataintegrity':int(a.violation_category.eq('LaboratoryControlsSystem').any() and a.data_integrity_flag_llm.any()),
        'joint_contamination_labcontrols':int(a.violation_category.eq('LaboratoryControlsSystem').any() and a.violation_category.eq('FacilitiesEquipmentSystem').any()),
        'joint_qualitysystem_production':int(a.violation_category.eq('QualitySystem').any() and a.violation_category.eq('ProductionSystem').any()),
        'multi_domain_insp':int(a.violation_category.nunique()>=3)}),include_groups=False).reset_index()
    j=d.merge(z,left_on=['fei','snapshot_date'],right_on=['fei','insp_date'],suffixes=('_saved','_manual'),validate='one_to_one')
    for col in z.columns[2:]:assert np.allclose(j[col+'_saved'],j[col+'_manual'],atol=5.1e-5,rtol=0),col
    # Cross-inspection repeats: recompute independently with strict earlier dates.
    import re
    def tokens(t):
        t=re.sub(r'^\s*OBSERVATION\s+\d+\s*','',str(t),flags=re.I)
        return set(re.findall(r'[a-z]{3,}',re.split(r'[Ss]pecifically',t,maxsplit=1)[0].lower()))
    o['audit_repeat']=False
    for _,block in o.groupby('fei'):
        previous=[]
        for date,a in block.sort_values('insp_date').groupby('insp_date',sort=True):
            current=[]
            for idx,row in a.iterrows():
                tok=tokens(row.get('obs_text_clean',row.get('obs_text','')))
                o.loc[idx,'audit_repeat']=len(tok)>=6 and any(len(b)>=6 and len(tok & b)/min(len(tok),len(b))>=.8 for b in previous)
                current.append(tok)
            previous.extend(current)
    r=o.groupby(['fei','insp_date']).audit_repeat.mean().reset_index()
    j=d.merge(r,left_on=['fei','snapshot_date'],right_on=['fei','insp_date'])
    assert np.allclose(j.repeat_cross_insp_share,j.audit_repeat,atol=5.1e-5,rtol=0)
    record('all_17_inspection_features_independently_reconstructed',True)

def human():
    m=load('human_audit',TEXT/'eval/code/08_score_round2.py');dest=HERE/'human';dest.mkdir(exist_ok=True)
    m.OUT=dest;m.main()
    for name in ['round2_agreement.csv','round2_test_retest.csv','round2_agreement_claude_vs_gpt.csv','round2_ai_edit_direction.csv']:
        same_csv(dest/name,TEXT/'eval/results_and_notes'/name)
    c=load('cross_audit',TEXT/'eval/code/03_score_cross_model_agreement.py');c.OUT_CSV=dest/'claude_vs_gpt_agreement.csv';c.main()
    same_csv(c.OUT_CSV,TEXT/'eval/results_and_notes/claude_vs_gpt_agreement.csv')
    k=load('keyword_audit',TEXT/'eval/code/09_score_keywords_vs_human.py');k.OUT=dest;k.main()
    for name in ['round2_keyword_human_metrics.csv','round2_keyword_human_paired.csv']:
        same_csv(dest/name,TEXT/'eval/results_and_notes'/name)

def grade():
    d=pd.read_csv(HERE/'aggregation_all.csv');i=pd.read_csv(HERE/'raw_inspections.csv')
    j=d.merge(i.loc[i.keep&i.dqa_grade.notna(),['fei','insp_date','dqa_grade']],left_on=['fei','snapshot_date'],right_on=['fei','insp_date'],validate='one_to_one')
    assert (len(j),j.fei.nunique())==(160,87)
    old=pd.read_csv(VAI/'outputs/tables/within_grade_spread.csv')
    for _,r in old.iterrows():
        x=j[r.feature];groups=[j.loc[j.dqa_grade.eq(g),r.feature] for g in ['NAI','VAI','OAI']]
        eta=sum(len(g)*(g.mean()-x.mean())**2 for g in groups)/((x-x.mean())**2).sum()
        assert np.isclose(eta,r.eta2_grade,atol=1e-13)
        assert np.isclose(stats.kruskal(*groups).pvalue,r.kruskal_p,atol=1e-13)
        for g,xg in zip(['NAI','VAI','OAI'],groups):assert np.isclose(xg.mean(),r['mean_'+g],atol=1e-13)
    sev=j.loc[j.dqa_grade.eq('OAI'),'severity_critmajor_share'].median()
    assert ((j.dqa_grade.eq('VAI')) & j.severity_critmajor_share.ge(sev)).sum()==49
    assert ((j.dqa_grade.eq('VAI')) & j.data_integrity_llm_share.gt(0)).sum()==61

def associations():
    for name,file,old in [('presence','14_within_vai_associations.py','20261020_within_vai'),('burden','15_within_vai_burden_associations.py','20261020_within_vai_burden')]:
        m=load('assoc_'+name,VAI/file);m.OUT=HERE/name;m.main()
        same_csv(m.OUT/'association_results.csv',VAI/'outputs'/old/'association_results.csv',atol=1e-10)
        same_csv(m.OUT/'eligible_inspections.csv',VAI/'outputs'/old/'eligible_inspections.csv')

def benchmark():
    m=load('benchmark_audit',VAI/'16_faers_benchmark_extension.py');summ=[];allper=[]
    for task,d in m.panels().items():
        if task=='serious_product':continue
        res=Parallel(n_jobs=4)(delayed(m.one_rep)(d,rep) for rep in range(100))
        per=pd.DataFrame([row for chunk in res for row in chunk]);per['task']=task
        summ.extend(m.summary(per,d,task));allper.append(per)
        print('REPRODUCED BENCHMARK',task,flush=True)
    pd.DataFrame(summ).to_csv(HERE/'benchmark_summary.csv',index=False)
    pd.concat(allper).to_csv(HERE/'per_partition.csv',index=False)
    old=VAI/'outputs/20261021_faers_benchmark'
    same_csv(HERE/'benchmark_summary.csv',old/'benchmark_summary.csv')
    same_csv(HERE/'per_partition.csv',old/'per_partition.csv')

def main():
    HERE.mkdir(exist_ok=True,parents=True)
    baseline=json.loads(Path('/private/tmp/483_framework_input_hashes.json').read_text())
    inventory()
    for name,fn in [('raw_source_reconstruction',raw),('aggregation',aggregate),('human_validation_and_keywords',human),('grade_profiles',grade),('within_vai_models',associations),('all_fixed_model_cv_comparisons',benchmark)]:
        stage(name,fn)
    record('original_978_inputs_preserved',all(sha(ROOT/k)==v for k,v in baseline.items()))
    print(json.dumps(CHECKS,indent=2),flush=True)

if __name__=='__main__':main()
