"""Locked OpenPSS validation. No holdout labels are read until scores exist.

Primary: 13 new dossier families. Secondary: all 16 streams and the three
related to development dossiers. Select the most confident 70% within each
cohort, using the original stable tie order. Also report 50%, 80%, 100%,
and the fixed 0.99 cutoff. These comparisons are diagnostics, not filing rules.
Run python -m transfer.fusion_holdout TRAIN_EXPORT HOLDOUT_EXPORT.
"""
from . import fusion as f
from .fit import rows, inputs, choose
from pathlib import Path
from hashlib import sha256
import json, sys
import numpy as np

BASE=Path('data/transfer')
D=BASE/'holdout'
OUT=Path('results/transfer/holdout_fusion.json')
LOCK='c55f61d66d7e3e1dbe897369c39546b4cfad8a240230e53311a284ed2180d332'
MANIFEST='cb66aeea7433bcf2e92a08e50c7e949e05a4cebab5ebb7239f4a44945ef3fba7'
LAYOUT='f359feae71227650d4e843b016538ddd57b1be01e5fb46ae04b2227bdef24aaf'

def require(test, message):
    if not test:
        raise ValueError(message)

def text_hash(path):
    return sha256(path.read_text(encoding='utf8').encode()).hexdigest()

def check_fit(folder):
    require(text_hash(f.OUT)==LOCK,'Fusion lock changed')
    lock=json.loads(f.OUT.read_text())
    require(lock['selected']=='local_contrast' and lock['weights']==[.25,.25,0,.5],'Different model')
    paths=[Path(__file__).with_name(k+'.py') for k in ('fusion','paired_control','gpu_score','fit')]
    paths.extend([folder/'fit.npy',folder/'fit.jsonl',BASE/'fit'/'manifest.jsonl',
                  BASE/'fit'/'labels.jsonl',BASE/'fit'/'layout.npz'])
    for p in paths:
        raw=p.read_bytes()
        if p.suffix in ('.py','.jsonl'):
            # Reconstruct the original checkout line endings for byte comparison.
            raw=raw.replace(b'\r\n',b'\n')
            if p.name in ('gpu_score.py','manifest.jsonl','labels.jsonl'):
                raw=raw.replace(b'\n',b'\r\n')
            elif p.suffix=='.py' and raw.endswith(b'\n'):
                raw=raw[:-1]+b'\r\n'
        require(sha256(raw).hexdigest()==lock['signatures'][p.name],'Changed fit input '+p.name)
    return lock

def verify_holdout(folder,name):
    # gpu_score.verify defaults unknown names to data/<name>. This manifest
    # lives under data/transfer instead. Keep the same strict row checks.
    require(name=='holdout','Unexpected split')
    m,i=inputs(D)
    r=rows(folder,name)
    for a,b in zip(m,r,strict=True):
        require((a['page_id'],a['sha256'])==(b['page_id'],b['sha256']),'Wrong image/order')
    return D,m,i,r

def check_holdout():
    require(text_hash(D/'manifest.jsonl')==MANIFEST,'Changed holdout manifest')
    x=np.load(D/'layout.npz')['x']
    require(sha256(x.tobytes()).hexdigest()==LAYOUT,'Changed holdout layout')
    m,i=inputs(D)
    require(len(m)==1264 and len(i)==1248 and len({a['page_id'] for a in m})==1264,'Incomplete holdout')
    for split in ('fit','openpss','unseen'):
        known=rows(BASE/split,'manifest')
        for field in ('sha256','bundle_id'):
            require(not {r[field] for r in known}.intersection(r[field] for r in m),'Overlap '+field)
    return m,i

def predict(train,test):
    lock=check_fit(train)
    check_holdout()
    for folder in (train,test):
        meta=json.loads((folder/'runtime.json').read_text())
        require((meta['model'],meta['revision'],meta['prompt'],meta['options'])==
                (f.MODEL,f.REV,f.VECTOR_PROMPT,[32,33]),'Unexpected weights, prompt or A/B tokens')
    d,m,i,layout,g,x,bundle=f.prepare(train,'fit')
    y=f.target(d,m,i)
    original=f.verify
    try:
        f.verify=verify_holdout
        _,tm,ti,t,tg,tx,tb=f.prepare(test,'holdout')
    finally:
        f.verify=original
    fresh=~np.isin(tg,g)
    require(fresh.sum()==1086 and len(set(tg[fresh]))==13 and len(set(tg))==16,'Unexpected families')
    parts=f.components(np.vstack([x,tx]),np.r_[i,ti+len(m)],np.r_[bundle,tb],
                       np.vstack([layout,t]),y,np.arange(len(i)),np.arange(len(ti))+len(i))
    p=parts@lock['weights']
    require(np.isfinite(p).all() and len(p)==1248,'Invalid scores')
    masks={'primary_13':fresh,'all_16':np.ones(len(p),bool),'related_3':~fresh}
    record=dict(protocol=text_hash(Path(__file__)),model=f.MODEL,revision=f.REV,
                fusion_lock=LOCK,manifest=MANIFEST,layout=LAYOUT,weights=lock['weights'],
                vector_sha256=f.digest(test/'holdout.npy'),readings_sha256=f.digest(test/'holdout.jsonl'),
                notes='70% quota per cohort, ranked by distance from 0.5. Scores are not calibrated probabilities. '
                      'No automatic filing. 1,264 pages include 1,225 unique image hashes.',
                scores=[dict(page_id=tm[j]['page_id'],family_disjoint=bool(fresh[k]),score=float(p[k]),
                             start=bool(p[k]>=.5)) for k,j in enumerate(ti)])
    for key,mask in masks.items():
        idx=np.flatnonzero(mask)
        keep=set(idx[choose(p[mask])[:int(np.ceil(len(idx)*.7))]])
        for k in idx:
            record['scores'][k][key]='accept' if k in keep else 'review'
    return record,tm,ti,masks

def main():
    train,test=map(Path,sys.argv[1:])
    result,m,i,masks=predict(train,test)
    raw=json.dumps(result,indent=2,allow_nan=False)+'\n'
    OUT.write_text(raw,encoding='utf8')
    print('Scores written before label access:',text_hash(OUT),flush=True)
    if not (D/'labels.jsonl').exists():
        print('No labels available. Predictions only.')
        return
    labels=rows(D,'labels')
    by={r['page_id']:r['start'] for r in labels}
    require(len(labels)==len(by)==len(m) and set(by)=={r['page_id'] for r in m}
            and all(type(v) is bool for v in by.values()),'Incomplete or invalid labels')
    y=np.array([by[m[j]['page_id']] for j in i])
    p=np.array([r['score'] for r in result['scores']])
    result['predictions_sha256']=text_hash(OUT)
    result['evaluation']={key:f.curve(p[mask],y[mask]) for key,mask in masks.items()}
    OUT.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf8')
    for key,curve in result['evaluation'].items():
        print(key,curve['0.7'])

if __name__=='__main__':
    main()
