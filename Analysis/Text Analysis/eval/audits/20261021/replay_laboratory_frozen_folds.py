"""Separate fold-assignment effects from estimator-version effects.

Only membership/fold columns are read from the old predictions. No old
predictions or outcome values are fed into fitting. The original modeling
code and hyperparameters run unchanged, with its splitter replaced by an
explicit, validated train/test mapping. Ridge reproduces under the newer
environment, but RF still changes between scikit-learn 1.6.1 and 1.9.0.
The original environment remains necessary for exact RF reproduction.
Output stays in the audit folder.
"""
from pathlib import Path
import importlib.util
import sys
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
source=ROOT/'Analysis/Text Analysis/valisure_validation/20261006_fixed_signals_dod_components.py'
s=importlib.util.spec_from_file_location('laboratory_frozen_replay',source)
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
folds=pd.read_csv(HERE/'laboratory_saved_fold_assignments.csv',dtype={'fei':str})
KEY=['fei','product','score_unit','cluster']
original=m.continuous_prediction

def replay(d,target,features,cohort,n_boot):
    class Frozen:
        def split(self,x,y,groups):
            mapping=folds.loc[folds.cohort.eq(cohort)&folds.outcome.eq(target),KEY+['fold']]
            j=x[KEY].merge(mapping,on=KEY,how='left',validate='one_to_one')
            assert len(j)==len(x) and j.fold.notna().all()
            assert j.groupby('cluster').fold.nunique().max()==1
            assert set(j.fold)=={1,2,3,4,5}
            for k in range(1,6):
                te=j.fold.to_numpy()==k
                yield np.flatnonzero(~te),np.flatnonzero(te)
    m.GroupKFold=lambda n_splits:Frozen()
    return original(d,target,features,cohort,n_boot)

m.continuous_prediction=replay
if __name__=='__main__':
    sys.argv=['replay','--output-dir',str(HERE/'lab_frozen_folds_workspace'),'--bootstraps','2000']
    m.main()
