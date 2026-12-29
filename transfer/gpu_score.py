"""Score private Kaggle exports from repository root. Only aggregate metrics leave the machine."""
from pathlib import Path
from collections import defaultdict
import json, sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import normalize
from reader import MODEL, REV, PROMPT, SECOND_PROMPT, digest, parse
from engine import decide
from eval import metrics
from .fit import inputs, rows, target, choose
from .counters import checked

def verify(folder, name):
    d = Path("data", "transfer", name) if name in ("fit","unseen") else Path("data",name)
    m, idx = inputs(d)
    reads = rows(folder,name)
    for a,b in zip(m,reads,strict=True):
        if any(a[k]!=b[k] for k in ("page_id","sha256")):
            raise ValueError("Wrong page or order in "+name)
    if not len(idx):
        raise ValueError("Empty split")
    return d,m,idx,reads

def original(folder, name):
    d,m,idx,reads = verify(folder,name)
    groups = defaultdict(list)
    for a,b in zip(m,reads):
        if (b["model"],b["revision"],b["prompt_hash"]) != (MODEL,REV,digest(PROMPT)):
            raise ValueError("Unexpected model or prompt")
        if any(b[k]!=v for k,v in parse(b["raw"]).items()):
            raise ValueError("Inconsistent raw output")
        if b.get("second_reading") and b["second_reading"]["prompt_hash"]!=digest(SECOND_PROMPT):
            raise ValueError("Unexpected crop prompt")
        groups[a["bundle_id"]].append(b)
    predictions = {fn.__name__:{r["page_id"]:r["boundary"] for seq in groups.values()
                                 for r in fn(seq)[1:]} for fn in (decide,checked)}
    y = target(d,m,idx)
    return {k:metrics([(p[m[j]["page_id"]],bool(v)) for j,v in zip(idx,y,strict=True)])
            for k,p in predictions.items()}

def curve(p,y):
    out={}
    for fraction in (.5,.7,.8,1.0,None):
        selected = np.abs(p-.5)>=.49
        if fraction:
            selected[:] = False
            selected[choose(p)[:int(np.ceil(len(p)*fraction))]] = True
        out[str(fraction or "score_0.99")] = metrics([
            (dict(status="accept" if keep else "review",value=bool(v>=.5)),bool(label))
            for v,label,keep in zip(p,y,selected,strict=True)])
    return out

def representation(folder):
    meta=json.loads((folder/"runtime.json").read_text())
    if (meta["model"],meta["revision"])!=(MODEL,REV):
        raise ValueError("Wrong weights")
    def load(name):
        d,m,i,r=verify(folder,name)
        x=np.load(folder/(name+".npy")).astype("float32")
        if len(x)!=len(m) or not np.isfinite(x).all():
            raise ValueError("Missing or invalid vectors")
        if any(m[j-1]["bundle_id"]!=m[j]["bundle_id"] for j in i):
            raise ValueError("Invalid page pairing")
        return d,m,i,x
    train=[load(n) for n in ("fit","dev","official-dev")]
    hashes={a["sha256"] for _,m,_,_ in train for a in m}
    center=np.vstack([x for _,_,_,x in train]).mean(0)
    def pair(d,m,i,x):
        z=normalize(x-center)
        return np.hstack([z[i],.5*z[i-1],.5*normalize(z[i]-z[i-1]),
                          (z[i]*z[i-1]).sum(1,keepdims=True)])
    model=LogisticRegression(C=10,max_iter=1000).fit(
        np.vstack([pair(*t) for t in train]),np.concatenate([target(*t[:3]) for t in train]))
    out={}
    for name in ("openpss","unseen","gst","sample","bilingual-dev"):
        d,m,i,x=load(name)
        if hashes.intersection(a["sha256"] for a in m):
            raise ValueError("Training overlap: "+name)
        p=model.predict_proba(pair(d,m,i,x))[:,1]
        out[name]=curve(p,target(d,m,i))
    return out

if __name__=="__main__":
    folder=Path(sys.argv[1])
    result=representation(folder) if folder.name=="transfer-run" else {
        f.stem:original(folder,f.stem) for f in sorted(folder.glob("*.jsonl"))}
    if not result:
        raise ValueError("No exports")
    print(json.dumps(result,indent=2,allow_nan=False))
