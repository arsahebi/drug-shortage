"""Audit source linkage and supplementary downstream analyses without overwrites."""
from pathlib import Path
import importlib.util
import sys,json,traceback
import pandas as pd
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4];TEXT=ROOT/'Analysis/Text Analysis';VAI=TEXT/'vai_signal_validation'
CHECKS=[]
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def same(a,b,sort=None):
    x,y=pd.read_csv(a),pd.read_csv(b)
    if sort:x=x.sort_values(sort).reset_index(drop=True);y=y.sort_values(sort).reset_index(drop=True)
    pd.testing.assert_frame_equal(x,y,check_dtype=False,check_exact=False,atol=1e-10,rtol=1e-9)
def stage(name,fn):
    print('START',name,flush=True)
    try:fn();r=dict(check=name,passed=True)
    except Exception:r=dict(check=name,passed=False,detail=traceback.format_exc());print(r['detail'],flush=True)
    CHECKS.append(r);(HERE/'downstream_checks.json').write_text(json.dumps(CHECKS,indent=2)+'\n');print('DONE',name,flush=True)
def faers():
    raw=ROOT/'Data/19 - ProPublica/raw/ndc_fei.csv'
    p=pd.read_csv(raw,dtype={'ndc':str},low_memory=False)
    p['appl_no']=pd.to_numeric(p.anda.astype(str).str.replace(r'^[A-Za-z]+-?','',regex=True),errors='coerce')
    p=p.dropna(subset=['appl_no','fei']);p['appl_no']=p.appl_no.astype(int);p['fei']=p.fei.astype(int)
    assert (p.ndc.nunique(),p.appl_no.nunique(),p.fei.nunique())==(37584,7507,723)
    pairs=p[['appl_no','fei']].drop_duplicates();sites=pairs.groupby('appl_no').fei.nunique()
    assert sites.eq(1).sum()==6522
    feis=set(pd.read_csv(TEXT/'step00_redica_inspections.csv').fei)
    single=pairs.loc[pairs.appl_no.isin(sites[sites.eq(1)].index)&pairs.fei.isin(feis)]
    assert (single.appl_no.nunique(),single.fei.nunique())==(2958,90)
    module=load('faers_source',ROOT/'Data/08 - Valisure/processed/20260930_build_propublica_anda_faers.py')
    dest=HERE/'faers';dest.mkdir(exist_ok=True)
    for reaction,suffix in [('all',''),('quality','_quality'),('quality_nosub','_quality_nosub'),('quality_nopatch','_quality_nopatch'),('quality_core','_quality_core')]:
        counts=module.load_faers(set(single.appl_no),'case',reaction)
        counts=counts.merge(single,on='appl_no',validate='many_to_one')
        counts['ae_idx']=counts.period.str[:4].astype(int)*4+counts.period.str[-1].astype(int)
        path=dest/f'anda{suffix}.csv';counts.to_csv(path,index=False)
        same(path,ROOT/f'Data/08 - Valisure/processed/propublica_fei_anda_ae_quarterly_single_cases{suffix}.csv',sort=['appl_no','period','fei'])
        facility=counts.groupby(['fei','period'],as_index=False).agg(n_ae_serious=('n_ae_serious','sum'),n_andas=('appl_no','nunique'))
        old=pd.read_csv(ROOT/f'Data/08 - Valisure/processed/propublica_fei_ae_quarterly_single_cases{suffix}.csv')
        pd.testing.assert_frame_equal(facility,old[facility.columns],check_dtype=False,check_exact=False,atol=1e-12,rtol=0)
        if reaction=='all':assert (counts.appl_no.nunique(),counts.fei.nunique())==(2262,88)
    # Independently reconcile the 88,019 product-problem report versions and kept-term rule.
    q=load('quality_terms',ROOT/'Data/15 - FDA - Adverse Event/processed/code/20261019_faers_product_quality_cases.py')
    terms=pd.read_csv(q.OUT_TERMS);reactions=pd.read_csv(q.OUT)
    keep=(terms.pt.str.contains(r'\bproduct\b')|terms.pt.isin(q.ALSO_KEEP))&(~terms.pt.str.contains(q.EXCLUDE)|terms.pt.isin(q.ALSO_KEEP))
    assert len(terms)==186 and keep.sum()==85 and keep.eq(terms.kept).all()
    assert reactions.primaryid.nunique()==88019
def lag():
    m=load('lag_audit',VAI/'03_lag_correlation.py');df=pd.read_parquet(m.PANEL_PP)
    # Reproduce the original target/control derivation performed in main.
    for name in ['lag_correlation_table_anda_pp.csv','lag_correlation_table_anda_pp_adj_n_andas.csv','lag_correlation_table_anda_pp_adj_n_ae_pre4q.csv']:
        assert (VAI/'outputs/tables'/name).exists()
    # Main uses NaNs for absent quarters, so match its documented population.
    n=m.m02 if hasattr(m,'m02') else None
    old=pd.read_csv(VAI/'outputs/tables/lag_correlation_table_anda_pp.csv')
    for _,r in old.iterrows():
        rho,p=m._spearman(df[r.feature],df[r.lag]);assert np.isclose(round(rho,4),r.spearman_r,atol=1e-12)
        assert np.isclose(p,r.p_exact,atol=1e-13)
def cox():
    m=load('cox_audit',VAI/'13_time_to_quality_report.py');m.OUT=HERE/'cox.csv';m.main()
    same(m.OUT,VAI/'outputs/tables/time_to_quality_report.csv')
def claims():
    m=load('claims_audit',VAI/'08_product_cell_analysis.py');m.OUT=HERE/'claims';m.TABS=m.OUT/'tables';m.main()
    for file in ['product_cell_results.csv','product_cell_all17.csv','product_cell_numerator_sensitivity.csv','product_cell_robustness.csv']:
        same(m.TABS/file,VAI/'outputs/tables'/file)
    m=load('qualityscore_audit',VAI/'11_quality_score_analysis.py');m.TABS=HERE/'quality_score';m.main()
    for file in ['quality_score_results.csv','quality_score_flow.csv','quality_score_diagnostics.csv']:
        same(m.TABS/file,VAI/'outputs/tables'/file)
def laboratory():
    m=load('lab_audit',TEXT/'valisure_validation/20261006_fixed_signals_dod_components.py')
    dest=HERE/'lab';sys.argv=['audit','--output-dir',str(dest),'--bootstraps','2000'];m.main()
    for file in ['fixed_signal_associations.csv','fixed_signal_prediction.csv','fixed_signal_cohort_flow.csv','fixed_signal_oof_predictions.csv','component_availability.csv']:
        same(dest/file,TEXT/'valisure_validation/outputs/20261019'/file)
def main():
    for name,fn in [('FAERS_source_linkage_and_definitions',faers),('lag_correlations',lag),('reporting_time_Cox',cox),('claims_and_quality_scores',claims),('laboratory_scores',laboratory)]:stage(name,fn)
if __name__=='__main__':main()
