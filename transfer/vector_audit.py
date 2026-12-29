"""Recompute the risk/coverage curves from the published Patram scores without a GPU."""
from pathlib import Path
import json,math
from eval import metrics
from .ledger import read

ROOT=Path("results/vectors")
def rank(scores,fraction):
    if fraction=="score_0.99":
        return {i for i,p in enumerate(scores) if abs(p-.5)>=.49}
    return set(sorted(range(len(scores)),key=lambda i:-abs(scores[i]-.5))[:math.ceil(float(fraction)*len(scores))])

def predictions(rows,fraction):
    scores=[r["start_score"] for r in rows]
    if not all(0<=p<=1 for p in scores):raise ValueError("Invalid probability")
    keep=rank(scores,fraction)
    for i,r in enumerate(rows):
        yield dict(page_id=r["page_id"],status="accept" if i in keep else "review",
                   value=bool(scores[i]>=.5) if i in keep else None)

def audit():
    expected=json.loads((ROOT/"scores.json").read_bytes())
    for name,curves in expected.items():
        d=Path("data/transfer" if name in ("unseen","holdout") else "data",name)
        rows=read(ROOT/(name+".jsonl"))
        pages=[r for r in read(d/"manifest.jsonl") if r["position"]!=1]
        if any(a[k]!=b[k] for a,b in zip(rows,pages,strict=True) for k in ("page_id","sha256")):
            raise ValueError("Page mismatch")
        labels={r["page_id"]:r["start"] for r in read(d/"labels.jsonl")}
        for q,record in curves.items():
            m=metrics([(r,labels[r["page_id"]]) for r in predictions(rows,q)])
            if m!=record:raise ValueError((name,q))
            if q=="0.7":print(name,m["correct"],m["accepted"],m["coverage"],m["caught"],m["true_starts"])
if __name__=="__main__":audit()
