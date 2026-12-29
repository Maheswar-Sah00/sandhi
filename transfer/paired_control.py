"""Exploratory layout control only. Do not use these predictions to file pages.

Run python -m transfer.paired_control then python -m transfer.paired_control --score.
Only the development step selects the model. Neither step consumes OCR or Patram.
Uses numpy, scipy, scikit-learn and catboost. Assumes complete packets available.
"""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
from catboost import CatBoostClassifier
from scipy.spatial.distance import cdist
from scipy.stats import rankdata
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import GroupKFold
from eval import metrics
from .fit import inputs, target, choose

BASE = Path("data/transfer")
OUT = Path("results/transfer/paired_control.json")
SEED = 981

def packet(x):
    # Recreate one 150-dimensional descriptor per page from adjacent pairs.
    a = np.vstack((x[:1,:150], x[:,150:300]))
    assert np.array_equal(a[:-1], x[:,:150])
    grid = a[:,66:].reshape(-1,12,7)
    extras = []
    for view in (grid, grid[:,:3], grid[:,-3:], grid.mean(1), grid.mean(2)):
        v = view.reshape(len(a),-1)
        unit = v / np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-6)
        for dist in (cdist(unit, unit), cdist(v,v,'cityblock')/v.shape[1]):
            gap = np.diag(dist,1)
            before = np.r_[gap[0],gap[:-1]]
            after = np.r_[gap[1:],gap[-1]]
            # Repeated letterhead and transitions relative to nearby transitions.
            np.fill_diagonal(dist,np.inf)
            near = np.min(dist,axis=1)
            extras.extend([gap,before,after,gap-before,gap-after,near[1:],near[:-1],
                           gap-near[1:],gap-near[:-1]])
    selected = np.c_[x[:,:66],x[:,150:216],x[:,-18:]]
    local = rankdata(selected, axis=0)/len(x)
    return np.c_[x,local, np.stack(extras,axis=1)].astype('float32')

def load(name):
    d=BASE/name
    m,i=inputs(d)
    raw=np.load(d/'layout.npz')['x']
    assert len(raw)==len(i)
    groups=np.array([m[j]['bundle_id'] for j in i])
    extended=np.empty((len(raw),708),dtype='float32')
    for group in np.unique(groups):
        mask=groups==group
        extended[mask]=packet(raw[mask])
    # Keep parts of the same source dossier and exact duplicates in one fold.
    family=[g if g.startswith('stream_') else g.split('_')[0] for g in groups]
    return d,m,i,extended,np.array(family)

def candidates(x,y,v):
    for width,model in (
        (468,CatBoostClassifier(depth=5,iterations=160,learning_rate=.06,
            random_seed=SEED,thread_count=2,verbose=False,allow_writing_files=False)),
        (708,CatBoostClassifier(depth=5,iterations=160,learning_rate=.06,
            random_seed=SEED,thread_count=2,verbose=False,allow_writing_files=False)),
        (708,ExtraTreesClassifier(n_estimators=220,min_samples_leaf=2,
            max_features=.15,n_jobs=2,random_state=SEED))):
        yield model.fit(x[:,:width],y).predict_proba(v[:,:width])[:,1]

def score(y,p,quota=.7):
    keep=np.zeros(len(y),bool)
    keep[choose(p)[:int(np.ceil(quota*len(y)))]]=True
    return metrics([(dict(status='accept' if k else 'review', value=bool(a>=.5)),bool(b))
                    for a,b,k in zip(p,y,keep,strict=True)])

def main():
    d,m,i,x,g=load('fit')
    y=target(d,m,i)
    digest=hashlib.sha256(Path(__file__).read_text().encode()).hexdigest()
    if '--score' not in sys.argv:
        pred=np.empty((len(y),3))
        for tr,va in GroupKFold(4).split(x,y,g):
            hashes=lambda ix:{m[i[j]-offset]['sha256'] for j in ix for offset in (0,1)}
            if hashes(tr)&hashes(va):
                raise ValueError('Image shared between fit groups')
            pred[va]=np.column_stack(list(candidates(x[tr],y[tr],x[va])))
        options={'pair_boost':[1,0,0],'context_boost':[0,1,0],
                 'context_trees':[0,0,1],'mean':[1/3]*3}
        cv={k:score(y,pred@w) for k,w in options.items()}
        best=min(cv,key=lambda k:cv[k]['wrong'])
        lock=dict(method='Layout only, no Patram. Exploratory replay. Complete packets required.',
                  code_sha256=digest,development_groups=len(set(g)),development=cv,
                  selected=best,weights=options[best])
        print(best,[(k,v['accuracy']) for k,v in cv.items()])
        OUT.write_text(json.dumps(lock,indent=2)+'\n')
        return
    lock=json.loads(OUT.read_text())
    if digest!=lock['code_sha256']:
        raise ValueError('Model selection code changed')
    seen={a['sha256'] for a in m}
    families=set(g)
    tests={}
    for name in ['openpss','unseen']:
        td,tm,ti,t,tg=load(name)
        if seen.intersection(a['sha256'] for a in tm) or families.intersection(tg):
            raise ValueError('Image or family overlap')
        seen.update(a['sha256'] for a in tm)
        families.update(tg)
        p=np.column_stack(list(candidates(x,y,t)))@lock['weights']
        labels=target(td,tm,ti)
        tests[name]={str(q):score(labels,p,q) for q in (.5,.7,.8,1)}
        print(name,tests[name]['0.7'])
    lock['evaluation']=tests
    OUT.write_text(json.dumps(lock,indent=2)+'\n')

if __name__=='__main__':
    main()
