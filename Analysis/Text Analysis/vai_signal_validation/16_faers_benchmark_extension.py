"""Post hoc fixed-model, three-class and subgroup checks. See accompanying specification."""
from __future__ import annotations
import hashlib
import importlib.util
import json
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE/'outputs/20261021_faers_benchmark'
DATA = ROOT/'Data/08 - Valisure/processed'
spec = importlib.util.spec_from_file_location('outcome_rules', HERE/'02_vai_signal_model.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
TEXT = list(m.TEXT_FEATURES)
INPUTS = {}

def track(path):
    path = Path(path)
    INPUTS[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return path

def models():
    return {
        'LR': make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=1000, random_state=42)),
        'RF': RandomForestClassifier(n_estimators=300, max_depth=4, min_samples_leaf=5, random_state=42, n_jobs=1),
        'SVM': make_pipeline(StandardScaler(), SVC(C=1, gamma='scale', kernel='rbf')),
        'GB': GradientBoostingClassifier(n_estimators=100, learning_rate=.05, max_depth=2, min_samples_leaf=5, random_state=42),
    }

def panels():
    result = {}
    for system,suffix in [('all',''),('product','_prodsys')]:
        base = pd.read_parquet(track(HERE/f'outputs/fei_ae_panel_inspection_centered_anda_propublica{suffix}.parquet'))
        for outcome,tag in [('serious',''),('defect','_quality')]:
            q = pd.read_csv(track(DATA/f'propublica_fei_ae_quarterly_single_cases{tag}.csv'))
            idx = q.period.str[:4].astype(int)*4+q.period.str[-1].astype(int)
            lookup = pd.Series(q.n_ae_serious.to_numpy(), index=pd.MultiIndex.from_arrays([q.fei,idx]))
            assert lookup.index.is_unique
            d = base.copy()
            insp_idx = d.insp_year*4+d.insp_qtr
            for lag in range(-4,5):
                col = 'n_ae_'+('tm'+str(-lag) if lag<0 else 'tp'+str(lag) if lag>0 else 't0')
                d[col] = lookup.reindex(pd.MultiIndex.from_arrays([d.fei,insp_idx+lag])).to_numpy()
            d,y = m._build_outcome_relative(d)
            d['rise'] = d[y].astype(int)
            d['fda_class'] = np.select([d.n_oai>0,d.n_vai>0,d.n_nai>0],['OAI','VAI','NAI'], default='UNKNOWN')
            d = d.loc[d.fda_class.ne('UNKNOWN') & d[TEXT].notna().all(axis=1)].copy()
            d['task'] = outcome+'_'+system
            result[outcome+'_'+system] = d
    assert len(result['serious_all']) == 129
    assert len(result['defect_all']) == 102
    # Identical dates/grades/outcomes for the paired all-system comparison.
    key = ['fei','insp_date']
    prod = result['defect_product']
    paired = result['defect_all'].merge(prod[key], on=key, validate='one_to_one')
    assert len(paired)==len(prod)
    paired['task']='defect_all_paired'
    result['defect_all_paired']=paired
    return result

def matrices(d):
    cls = pd.get_dummies(d.fda_class).reindex(columns=['NAI','VAI','OAI'],fill_value=0).to_numpy(float)
    text=d[TEXT].to_numpy(float)
    return {'FDA 3-class':cls, 'text':text, 'text + FDA':np.column_stack([text,cls])}

def partition(groups, rep):
    unique=np.random.default_rng(42+rep).permutation(np.unique(groups))
    mapping={g:i%5 for i,g in enumerate(unique)}
    return np.array([mapping[g] for g in groups])

def one_rep(d,rep,names=('LR','RF','SVM','GB'),feature_sets=None):
    groups=d.fei.to_numpy(); y=d.rise.to_numpy(int); folds=partition(groups,rep)
    out=[]
    xs=matrices(d)
    if feature_sets is not None:xs={k:xs[k] for k in feature_sets}
    for name in names:
        for fs,x in xs.items():
            aucs=[]
            for fold in range(5):
                te=folds==fold
                assert not set(groups[te]) & set(groups[~te])
                if len(np.unique(y[te]))<2 or len(np.unique(y[~te]))<2:continue
                model=clone(models()[name])
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore')
                    model.fit(x[~te],y[~te])
                score=model.decision_function(x[te]) if name=='SVM' else model.predict_proba(x[te])[:,1]
                aucs.append(roc_auc_score(y[te],score))
            out.append(dict(rep=rep,model=name,features=fs,auc=np.mean(aucs) if aucs else np.nan,n_folds=len(aucs)))
    return out

def summary(per,d,task):
    out=[]
    for (name,fs),g in per.groupby(['model','features']):
        a=g.auc
        row=dict(task=task,model=name,features=fs,n=len(d),n_feis=d.fei.nunique(),n_rise=int(d.rise.sum()),
                 auc_median=a.median(),auc_p025=a.quantile(.025),auc_p975=a.quantile(.975),min_folds=int(g.n_folds.min()))
        if fs!='FDA 3-class':
            base=per.loc[(per.model==name)&(per.features=='FDA 3-class')].set_index('rep')
            delta=g.set_index('rep').auc-base.auc
            row.update(median_delta=delta.median(),share_beats_grade=(delta>0).mean())
        out.append(row)
    return out

def supported(d):
    return len(d)>=20 and d.fei.nunique()>=10 and d.rise.sum()>=5 and (1-d.rise).sum()>=5

def subgroup(d,kind,label):
    support=dict(kind=kind,subgroup=label,task=d.task.iloc[0],n=len(d),n_feis=d.fei.nunique(),
                 n_rise=int(d.rise.sum()),eligible=supported(d))
    if not support['eligible']:return support,[]
    per=pd.DataFrame([r for rep in range(20) for r in one_rep(d,rep,('RF',),('FDA 3-class','text'))])
    # Do not summarize weak diagnostic partitions.
    per=per.loc[per.n_folds>=4]
    if per.rep.nunique()<10:
        support['eligible']=False;support['reason']='fewer than 10 partitions with at least 4 usable folds'
        return support,[]
    rows=summary(per,d,d.task.iloc[0])
    for r in rows:r.update(kind=kind,subgroup=label,n_partitions=per.rep.nunique())
    return support,rows

def ingredient_panels(base):
    source=track(ROOT/'Data/15 - FDA - Adverse Event/processed/faers_all_drugs_anda_linked_2015Q1_2026Q1.csv')
    # Small columns only; map each application using every nonmissing ingredient name.
    a=pd.read_csv(source,usecols=['appl_no','prod_ai'],dtype={'prod_ai':'string'})
    a.appl_no=pd.to_numeric(a.appl_no,errors='coerce')
    a['ingredient']=a.prod_ai.str.upper().str.strip().str.replace(r'\s+',' ',regex=True)
    a=a.dropna(subset=['appl_no','ingredient']).drop_duplicates(['appl_no','ingredient'])
    a=a.loc[a.ingredient.ne('')]
    n=a.groupby('appl_no').ingredient.nunique()
    clean=a.loc[a.appl_no.isin(n[n==1].index),['appl_no','ingredient']]
    clean.to_csv(OUT/'unambiguous_application_ingredients.csv',index=False)
    diagnostics={'applications_with_ingredient':len(n),'ambiguous_applications_omitted':int((n>1).sum())}
    result=[]
    for outcome,tag in [('serious',''),('defect','_quality')]:
        q=pd.read_csv(track(DATA/f'propublica_fei_anda_ae_quarterly_single_cases{tag}.csv')).merge(clean,on='appl_no',validate='many_to_one')
        q=q.groupby(['ingredient','fei','ae_idx'],as_index=False).n_ae_serious.sum()
        for ingredient,gg in q.groupby('ingredient'):
            d=base.loc[base.fei.isin(gg.fei)].copy()
            if d.empty:continue
            idx=d.insp_year*4+d.insp_qtr
            # All base rows have complete windows; ingredient-specific eligibility is baseline reporting.
            look=gg.set_index(['fei','ae_idx']).n_ae_serious
            vals={lag:look.reindex(pd.MultiIndex.from_arrays([d.fei,idx+lag]),fill_value=0).to_numpy() for lag in range(-4,5)}
            pre=sum(vals[k] for k in range(-4,0));post=sum(vals[k] for k in range(1,5))
            d['rise']=(post>pre).astype(int);d=d.loc[pre+vals[0]>=1].copy()
            if d.empty:continue
            d['task']=outcome+'_ingredient'
            result.append((ingredient,d))
    return result,diagnostics

def main():
    OUT.mkdir(exist_ok=True,parents=True)
    track(HERE/'faers_benchmark_specification.md');track(Path(__file__));track(HERE/'02_vai_signal_model.py');track(m.ANDA_FEI_MAP)
    ps=panels();per_all=[];summ=[]
    for task,d in ps.items():
        if task=='serious_product':continue
        print(task,len(d),d.fei.nunique(),flush=True)
        d.to_csv(OUT/(task+'_analysis_rows.csv'),index=False)
        reps=Parallel(n_jobs=4)(delayed(one_rep)(d,rep) for rep in range(100))
        per=pd.DataFrame([r for rows in reps for r in rows]);per['task']=task
        per_all.append(per);summ.extend(summary(per,d,task))
        pd.DataFrame(summ).to_csv(OUT/'benchmark_summary.csv',index=False)
    pd.concat(per_all).to_csv(OUT/'per_partition.csv',index=False)
    # Country maps must be unique per facility. Reject contradictory metadata.
    mapping=pd.read_csv(track(m.ANDA_FEI_MAP))
    country=mapping[['fei','country']].dropna().drop_duplicates()
    assert country.groupby('fei').country.nunique().max()==1
    support=[];subresults=[];transport=[]
    for task in ['serious_all','defect_all','defect_product']:
        d=ps[task].merge(country,on='fei',validate='many_to_one')
        for label,g in d.groupby('country'):
            print('country',task,label,len(g),flush=True)
            su,re=subgroup(g,'country',label);support.append(su);subresults.extend(re)
            tr=d.country.ne(label);y=d.rise.to_numpy(int)
            if g.fei.nunique()<10 or d.loc[tr].fei.nunique()<10 or min(g.rise.sum(),(1-g.rise).sum(),d.loc[tr].rise.sum(),(1-d.loc[tr].rise).sum())<5:continue
            for fs,x in matrices(d).items():
                model=models()['RF'].fit(x[tr],y[tr])
                transport.append(dict(task=task,held_out_country=label,features=fs,n_train=int(tr.sum()),n_test=len(g),auc=roc_auc_score(y[~tr],model.predict_proba(x[~tr])[:,1])))
    # Use the full, known-grade all-system panel with observable windows, before baseline filtering,
    # so an ingredient need not inherit the general-serious baseline eligibility.
    base=pd.read_parquet(m.PANEL_PP)
    idx=base.insp_year*4+base.insp_qtr
    base['fda_class']=np.select([base.n_oai>0,base.n_vai>0,base.n_nai>0],['OAI','VAI','NAI'],default='UNKNOWN')
    base=base.loc[(idx-4>=m.FAERS_FIRST_IDX)&(idx+4<=m.FAERS_LAST_IDX)&base.fda_class.ne('UNKNOWN')&base[TEXT].notna().all(axis=1)]
    drugs,diagnostics=ingredient_panels(base)
    for ingredient,g in drugs:
        su,re=subgroup(g,'ingredient',ingredient);support.append(su);subresults.extend(re)
    pd.DataFrame(support).to_csv(OUT/'subgroup_support.csv',index=False)
    pd.DataFrame(subresults).to_csv(OUT/'subgroup_results.csv',index=False)
    pd.DataFrame(transport).to_csv(OUT/'country_transport.csv',index=False)
    (OUT/'input_manifest.json').write_text(json.dumps(INPUTS,indent=2)+'\n')
    assert all(hashlib.sha256((ROOT/k).read_bytes()).hexdigest()==v for k,v in INPUTS.items())
    import sklearn
    diagnostics.update(sklearn=sklearn.__version__,all_inputs_unchanged=True,model_selection='none',primary_illustration='RF')
    (OUT/'verification.json').write_text(json.dumps(diagnostics,indent=2)+'\n')
    print('Saved',OUT,flush=True)

if __name__=='__main__':main()
