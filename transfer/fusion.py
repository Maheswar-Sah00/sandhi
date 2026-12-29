"""Exploratory archived Patram-vector + layout test on complete packets.

python -m transfer.fusion <transfer-run directory>
python -m transfer.fusion <transfer-run directory> --score

The first command chooses weights on grouped development folds and writes a
reproducibility lock. The second validates that lock before opening evaluation
inputs. Evaluation scores describe previously studied domains. No policy here
is enabled for document release. Requires paired_control dependencies.
"""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='2'
from pathlib import Path
from hashlib import sha256
import sys, json
import numpy as np
from scipy.special import expit
from scipy.stats import rankdata
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import normalize
from sklearn.svm import SVC
from .paired_control import load, SEED, score, target
from .gpu_score import verify, MODEL, REV, VECTOR_PROMPT, curve

OUT=Path('results/transfer/fusion.json')
# Predeclared component order. Each eligible fusion gives at least 25% weight
# to the explicit Patram kernel or Patram-augmented forest.
WEIGHTS={
    'layout_reference':[1,0,0,0],
    'patram_reference':[0,0,.5,.5],
    'augmented_trees':[0,1,0,0],
    'layout_heavy':[.5,.25,.125,.125],
    'even':[.25,.25,.25,.25],
    'vector_heavy':[.125,.125,.375,.375],
    'local_contrast':[.25,.25,0,.5],
    'global_contrast':[.25,.25,.5,0],
}

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def prepare(folder,name):
    d,m,i,layout,groups=load(name)
    _,source,idx,reads=verify(folder,name)
    if [(r['page_id'],r['sha256'],r['bundle_id'],r['position']) for r in m]!=[
        (r['page_id'],r['sha256'],r['bundle_id'],r['position']) for r in source]:
        raise ValueError('Wrong manifest')
    x=np.load(folder/(name+'.npy')).astype('f')
    logits=np.array([r['ab_logits'] for r in reads])
    if x.shape!=(len(m),8192) or not np.isfinite(x).all() or not np.isfinite(logits).all():
        raise ValueError('Invalid model output')
    for j in i:
        if m[j-1]['bundle_id']!=m[j]['bundle_id']:
            raise ValueError('Invalid adjacent page')
    bundle=np.array([r['bundle_id'] for r in m])
    delta=logits[:,0]-logits[:,1]
    extras=np.zeros((len(m),27),dtype='f')
    # Context uses unlabeled pages from this packet, never other packets.
    for b in np.unique(bundle):
        ids=np.flatnonzero(bundle==b)
        z=x[ids]
        cues=[delta[ids],logits[ids,0],logits[ids,1]]
        for h in np.hsplit(z,2):
            u=normalize(h-h.mean(0))
            gap=np.linalg.norm(np.diff(h,axis=0),axis=1)
            cos=(u[1:]*u[:-1]).sum(1)
            cues.extend([np.r_[gap[0],gap],np.r_[cos[0],cos],np.linalg.norm(h-h.mean(0),axis=1)])
        v=np.column_stack(cues)
        extras[ids]=np.hstack([v,rankdata(v,axis=0)/len(ids),np.diff(v,axis=0,prepend=v[:1])])
    augmented=np.hstack([layout,extras[i],extras[i-1]])
    return d,m,i,augmented,groups,x,bundle

def kernel(x,i,bundle,train,local):
    # Similarity of the current page, its predecessor and their difference.
    # Split the two layers and avoid forming a dense concatenated design matrix.
    k=np.zeros((len(i),len(i)),dtype='f')
    pages=np.unique(np.r_[i[train],i[train]-1])
    for h in np.hsplit(x,2):
        z=h.copy()
        if local:
            for b in np.unique(bundle):
                ids=np.flatnonzero(bundle==b)
                z[ids]-=z[ids].mean(0)
        else:
            z-=z[pages].mean(0)
        z=normalize(z,copy=False)
        a=z[i]
        b=z[i-1]
        change=normalize(a-b,copy=False)
        k+=.5*(.55*(a@a.T)+.25*(b@b.T)+.20*(change@change.T))
    return .65*k+.35*np.exp(1.5*(k-1))

def components(x,i,bundle,layout,y,tr,va):
    parts=[]
    for width in (708,layout.shape[1]):
        clf=ExtraTreesClassifier(n_estimators=220,min_samples_leaf=2,
            max_features=.15,n_jobs=2,random_state=SEED)
        clf.fit(layout[tr,:width],y[tr])
        parts.append(clf.predict_proba(layout[va,:width])[:,1])
    for local in (False,True):
        k=kernel(x,i,bundle,tr,local)
        svm=SVC(kernel='precomputed',C=3,cache_size=32)
        svm.fit(k[np.ix_(tr,tr)],y[tr])
        parts.append(expit(2*svm.decision_function(k[np.ix_(va,tr)])))
    return np.column_stack(parts)

def check(m,i,tr,va):
    hashes=lambda ids:{m[i[j]-offset]['sha256'] for j in ids for offset in (0,1)}
    if hashes(tr)&hashes(va):
        raise ValueError('Image overlap')

def main():
    folder=Path(sys.argv[1])
    meta=json.loads((folder/'runtime.json').read_text())
    if (meta['model'],meta['revision'],meta['prompt'])!=(MODEL,REV,VECTOR_PROMPT):
        raise ValueError('Unexpected model or prompt')
    d,m,i,layout,g,x,bundle=prepare(folder,'fit')
    y=target(d,m,i)
    files=[Path(__file__).with_name(f+'.py') for f in ['fusion','paired_control','gpu_score','fit']]
    files+=[folder/'fit.npy',folder/'fit.jsonl',d/'labels.jsonl',d/'layout.npz',d/'manifest.jsonl']
    signatures={f.name:digest(f) for f in files}
    if '--score' not in sys.argv:
        pred=np.empty((len(y),4))
        for tr,va in GroupKFold(4).split(layout,y,g):
            check(m,i,tr,va)
            pred[va]=components(x,i,bundle,layout,y,tr,va)
        cv={k:score(y,pred@w) for k,w in WEIGHTS.items()}
        best=min((k for k in cv if not k.endswith('reference')),key=lambda k:cv[k]['wrong'])
        lock=dict(method='Exploratory. Patram 1.5 frozen vectors plus packet layout. No automatic release.',
                  risk='Known domains. Grouped fit estimates are used for selection. Quotas are diagnostic, not safe thresholds.',
                  signatures=signatures,groups=len(set(g)),model=MODEL,revision=REV,development=cv,
                  selected=best,weights=WEIGHTS[best],development_curve=curve(pred@WEIGHTS[best],y))
        print(best,[(k,v['accuracy']) for k,v in cv.items()])
        OUT.write_text(json.dumps(lock,indent=2,allow_nan=False)+'\n')
        return
    lock=json.loads(OUT.read_text())
    best=min((k for k in lock['development'] if not k.endswith('reference')),
             key=lambda k:lock['development'][k]['wrong'])
    if signatures!=lock['signatures'] or best!=lock['selected'] or WEIGHTS[best]!=lock['weights']:
        raise ValueError('Code, data or selection changed')
    seen={a['sha256'] for a in m}
    families=set(g)
    tr=np.arange(len(i))
    tests={}
    for name in ('openpss','unseen'):
        td,tm,ti,t,tg,tx,tb=prepare(folder,name)
        if seen.intersection(a['sha256'] for a in tm) or families.intersection(tg):
            raise ValueError('Image or source overlap')
        seen.update(a['sha256'] for a in tm)
        families.update(tg)
        va=np.arange(len(ti))+len(i)
        parts=components(np.vstack([x,tx]),np.r_[i,ti+len(m)],np.r_[bundle,tb],
                         np.vstack([layout,t]),y,tr,va)
        p=parts@WEIGHTS[best]
        labels=target(td,tm,ti)
        tests[name]=dict(fusion=curve(p,labels),layout=score(labels,parts[:,0]),
                         patram_only=score(labels,parts@WEIGHTS['patram_reference']),
                         vectors_sha256=digest(folder/(name+'.npy')))
        print(name,tests[name]['fusion']['0.7'])
        del tx
    lock['evaluation']=tests
    OUT.write_text(json.dumps(lock,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':
    main()
