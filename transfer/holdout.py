"""Apply the locked linear probe before opening labels. Use only private Patram vectors."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.special import expit
from sklearn.preprocessing import normalize
from .ledger import read
from .vector_audit import ROOT
from .gpu_score import curve
from .fit import inputs,target

HEAD_SHA="4e54eae0c397c3f9c1c6bad0522a4a3e7d33e48e64039965d43b629d45aae1de"
def infer(folder,name,head):
    if hashlib.sha256(head.read_bytes()).hexdigest()!=HEAD_SHA:raise ValueError("Changed head")
    meta=json.loads((folder/"runtime.json").read_bytes())
    original=json.loads((ROOT/"runtime.json").read_bytes())
    if any(meta[k]!=original[k] for k in ("model","revision","prompt","options")):
        raise ValueError("Changed reader")
    d=Path("data/transfer" if name in ("holdout","unseen") else "data",name)
    m,i=inputs(d)
    rows=read(folder/(name+".jsonl"))
    if any(a[k]!=b[k] for a,b in zip(m,rows,strict=True) for k in ("sha256","page_id")):
        raise ValueError("Wrong manifest")
    x=np.load(folder/(name+".npy")).astype("float32")
    if len(x)!=len(m) or not np.isfinite(x).all():raise ValueError("Invalid vectors")
    if any(m[j]["bundle_id"]!=m[j-1]["bundle_id"] for j in i):raise ValueError("Wrong pairs")
    with np.load(head) as h:
        z=normalize(x-h["center"])
        pairs=np.hstack([z[i],.5*z[i-1],.5*normalize(z[i]-z[i-1]),(z[i]*z[i-1]).sum(1,keepdims=True)])
        p=expit(pairs@h["weight"]+h["bias"])
    return [dict(page_id=m[j]["page_id"],sha256=m[j]["sha256"],start_score=float(v))
            for j,v in zip(i,p,strict=True)]

if __name__=="__main__":
    folder,head=map(Path,sys.argv[1:3])
    if folder.name=="transfer-run":
        for name in ("openpss","unseen","gst","sample","bilingual-dev"):
            a=infer(folder,name,head)
            b=read(ROOT/(name+".jsonl"))
            assert all(abs(r["start_score"]-s["start_score"])<1e-6 for r,s in zip(a,b,strict=True))
            print(name,len(a))
    else:
        pred=infer(folder,"holdout",head)
        out=ROOT/"holdout.jsonl"
        out.write_text("".join(json.dumps(r)+"\n" for r in pred))
        d=Path("data/transfer/holdout")
        m,i=inputs(d)
        scores=curve(np.array([r["start_score"] for r in pred]),target(d,m,i))
        totals=json.loads((ROOT/"scores.json").read_bytes())
        totals["holdout"]=scores
        (ROOT/"scores.json").write_text(json.dumps(totals,indent=2)+"\n")
        print(scores["0.7"])
