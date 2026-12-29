"""Export minimal decisions and recompute metrics offline. No scan text is published."""
import json, sys, hashlib
from pathlib import Path
from collections import defaultdict
from eval import metrics

OUT=Path("results/gpu")
def read(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]

def export(source):
    from .gpu_score import original,verify,decide,checked
    OUT.mkdir(exist_ok=True)
    for f in sorted(source.glob("*.jsonl")):
        name=f.stem
        expected=original(source,name)
        d,m,idx,readings=verify(source,name)
        groups=defaultdict(list)
        for a,r in zip(m,readings,strict=True):
            groups[a["bundle_id"]].append(r)
        records={}
        for seq in groups.values():
            for r,b,c in zip(seq,decide(seq),checked(seq),strict=True):
                if r["page_id"]!=b["page_id"] or b["page_id"]!=c["page_id"]:
                    raise ValueError("Mismatched decision")
                item=dict(page_id=r["page_id"],sha256=r["sha256"],
                          page_one=r["fields"]["page"]==1,crop=bool(r.get("second_reading")))
                for key,output in (("decide",b),("checked",c)):
                    decision=output["boundary"]
                    item[key]={k:decision[k] for k in ("status","value")}
                records[item["page_id"]]=item
        (OUT/f.name).write_text("".join(json.dumps(records[r["page_id"]])+"\n" for r in m),encoding="utf8")
        header={k:readings[0][k] for k in ("runtime","model","revision","prompt_hash")}
        header.update(source_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),scores=expected,
                      pages=len(m),page_one=sum(r["page_one"] for r in records.values()),
                      crops=sum(r["crop"] for r in records.values()))
        (OUT/(name+".json")).write_text(json.dumps(header,indent=2)+"\n",encoding="utf8")

def audit():
    files=sorted(OUT.glob("*.jsonl"))
    if not files:raise ValueError("Missing ledgers")
    for f in files:
        d=Path("data",f.stem)
        meta=json.loads(f.with_suffix(".json").read_bytes())
        labels={r["page_id"]:r["start"] for r in read(d/"labels.jsonl")}
        rows=read(f)
        pairs=[]
        for m,r in zip(read(d/"manifest.jsonl"),rows,strict=True):
            if any(r[k]!=m[k] for k in ("page_id","sha256")):raise ValueError(f.name)
            if m["position"]!=1:pairs.append((r,labels[r["page_id"]]))
        if (len(rows),sum(r["page_one"] for r in rows),sum(r["crop"] for r in rows))!=(meta["pages"],meta["page_one"],meta["crops"]):
            raise ValueError("Page totals disagree")
        for k in ("decide","checked"):
            result=metrics([(r[k],v) for r,v in pairs])
            if result!=meta["scores"][k]:raise ValueError(f.name+" "+k)
            print(f.stem,k,result["correct"],result["accepted"],result["review"])

if __name__=="__main__":
    if len(sys.argv)>1:export(Path(sys.argv[1]))
    audit()
