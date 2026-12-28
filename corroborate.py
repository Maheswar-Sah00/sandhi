"""Selective layout corroboration for Patram. Fit by stream, never by page."""
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from verify import verify
from review import releasable,prioritize

def read(name):
    return json.loads(Path(name+'.json').read_text())

def features(v,f):
    keys='left top ref lang kind topic seq reset count aspect_change'.split()
    return v+[f[k] if f[k]!=None else -2 for k in keys]

def join(g,e):
    assert g['hashes']==e['hashes'] and g['y']==[r['truth'] for r in e['rows']]
    return dict(g,f=[r['features'] for r in e['rows']])

def train(pool,test,tiny=False):
    excluded={h for s in test for h in s['hashes']}
    X=[];Y=[]
    for s in pool:
        if excluded.intersection(s['hashes']):continue
        for i,v in enumerate(s['x']):
            X.append(v if tiny else features(v,s['f'][i]))
            Y.append(s['y'][i])
    model=ExtraTreesClassifier(n_estimators=250,random_state=47,min_samples_leaf=2,n_jobs=2)
    return model.fit(X,Y).set_params(n_jobs=1)

def predict(model,x,signals,tiny):
    a=np.array([v if tiny else features(v,f) for v,f in zip(x,signals)])
    return model.predict_proba(a)[:,1].tolist()

def decide(f,p,tiny,threshold):
    y,g,why=verify(f)
    if not tiny and f['ref'] and g>=5:
        return y,why
    proposal=int(p>=.5)
    if max(p,1-p)>=threshold[proposal] and proposal in (f['left'],f['top']):
        return proposal,'Layout classifier corroborates Patram'
    return None,'Weak evidence or incompatible readings'

def datasets():
    g,e=read('geometry'),read('sandhi-evidence')
    assert len(g)==len(e)==208
    return [join(a,b) for a,b in zip(g,e)],read('tiny')

def resolve(fs,probs,tiny,threshold,school=False,heads=None):
    answers=[];edges=[]
    for j,(f,p) in enumerate(zip(fs,probs),2):
        y,grade,why=verify(f)
        if school:
            if grade<4:
                cue=heads[j-1]
                if cue is not None and cue in (f['left'],f['top']):
                    y,why=cue,'Cropped delivery heading matches one pair reading'
                else:
                    y,why=None,'No confirmed delivery heading'
        else:
            y,why=decide(f,p,tiny,threshold)
        missing=f['left'] is None and f['top'] is None and grade<4
        if missing:y=None
        edges.append(y)
        answers.append(dict(before_page=j,answer={1:'new',0:'continue',None:None}[y],
            status='accept' if y is not None else 'abstain' if missing else 'send for review',
            reason=why,split_score=None if school else round(p,5)))
    return dict(answers=answers,released=releasable(edges),questions=prioritize(edges))

def live(images,reader,school=False,strict=False):
    from geometry import page,visual
    from sandhi import Q1,Q2,Q3,pair,fingerprint
    from score import signal
    from heading import heading
    signatures=[reader(im,Q3) for im in images]
    fs=[]
    for i,(a,b) in enumerate(zip(images,images[1:])):
        f=signal(signatures[i],signatures[i+1],reader(pair(a,b,False),Q1),reader(pair(a,b,True),Q2))
        ratio=(a.width*b.height)/(b.width*a.height)
        f['aspect_change']=int(max(ratio,1/ratio)>1.05)
        fs.append(f)
    if school:
        return resolve(fs,[0]*len(fs),False,0,True,[None]+[heading(im,reader) for im in images[1:]])
    tiny=all(max(im.size)<=256 for im in images)
    full,_=datasets()
    model=train(read('training') if tiny else full[:200],[dict(hashes=[fingerprint(im) for im in images])],tiny)
    z=[page(im) for im in images]
    probs=predict(model,[visual(a,b) for a,b in zip(z,z[1:])],fs,tiny)
    return resolve(fs,probs,tiny,cutoff(tiny,strict))

def cutoff(tiny,strict=False):
    if tiny:return (.95,.8) if strict else (.9,.65)
    return (.925,.925) if strict else (.8,.8)

def report(name,part,tiny=False,school=False,strict=False):
    details=[]
    heads=read('headings') if school else {}
    for s in part:
        signals=[heads[h] for h in s['hashes']] if school else None
        result=resolve(s['f'],s.get('p',[0]*len(s['f'])),tiny,cutoff(tiny,strict),school,signals)
        for a,y in zip(result['answers'],s['y']):
            a['expected']='new' if y else 'continue'
        details.append(dict(stream=s['stream'],**result))
    allrows=[r for x in details for r in x['answers']]
    auto=[r for r in allrows if r['status']=='accept']
    n=len(allrows);k=len(auto)
    wrong=[r for r in auto if r['expected']!=r['answer']]
    out=dict(dataset=name,decisions=n,accepted=k,correct=k-len(wrong),
        accuracy=round(100*(k-len(wrong))/k,2) if k else None,coverage=round(100*k/n,2),
        review=sum(r['status']=='send for review' for r in allrows),abstain=sum(r['status']=='abstain' for r in allrows),
        missed=sum(r['answer']=='continue' for r in wrong),false_splits=sum(r['answer']=='new' for r in wrong),
        splits_accepted_correctly=sum(r['answer']==r['expected']=='new' for r in auto),
        actual_splits=sum(r['expected']=='new' for r in allrows))
    print(out,flush=True)
    Path('reports/v2-'+name+'.json').write_text(json.dumps(details))
    return out

def run():
    full,small=datasets()
    for i in range(5):
        test=full[i:200:5]
        model=train(full[:200],test)
        for s in test:s['p']=predict(model,s['x'],s['f'],False)
    results=[report('public',full[:200]),report('strict',full[:200],strict=True),report('school',full[200:],school=True)]
    model=train(read('training'),small,True)
    for name,start in [('external',0),('fresh',20)]:
        part=[join(s,e) for s,e in zip(small[start:start+20],read(name),strict=True)]
        for s in part:s['p']=predict(model,s['x'],s['f'],True)
        results.append(report(name,part,True))
        results.append(report(name+'-strict',part,True,strict=True))
    Path('reports/v2.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':run()
