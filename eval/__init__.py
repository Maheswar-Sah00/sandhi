"""Offline scorer. Decision generation finishes before this module opens the labels."""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import csv
import hashlib
import json
import math
import unicodedata
import statistics

VARIANTS = ("plain", "unknown", "rules", "no_guard", "no_second", "full")
FIELDS = ("type", "title", "holder", "ref", "date", "page", "total")
KEEP = ("text", "second_text", "start", "second_start", "confidence")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(path):
    rows = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        pid = row["page_id"]
        require(pid and pid not in rows, f"Missing or duplicate page ID in {path}")
        rows[pid] = row
    require(rows, f"Empty input: {path}")
    return rows


def prepare(manifest, readings, strict):
    pages, reads = table(manifest), table(readings)
    require(pages.keys() == reads.keys(), "Missing or extra readings")
    bundles = defaultdict(list)
    checked = 0
    base = manifest.resolve().parent
    for pid, page in pages.items():
        bundle = bundles[page["bundle_id"]]
        require(page["position"] == len(bundle)+1, "Nonconsecutive positions")
        bundle.append(pid)
        r = reads[pid]
        h = page["sha256"]
        require(len(h)==64 and all(c in "0123456789abcdef" for c in h) and h == r["sha256"],
                f"Image digest mismatch: {pid}")
        image = (base / page["image"]).resolve()
        if image.is_file() or strict:
            require(image.is_file() and sha(image) == h, f"Missing or modified image: {pid}")
            checked += 1
        require(all(r.get(k) for k in ("model","revision","prompt_hash")), "Missing provenance")
        require(not {"label","labels","truth","expected","condition","ocr","ground_truth"} & r.keys(),
                "Unexpected target or OCR metadata in reading")
        c = r.get("confidence")
        require(c is None or math.isfinite(c), "Invalid confidence")
    return pages, reads, bundles, checked


def project(r, index):
    # Engine never gets file paths, hashes, IDs, labels or manifest fields.
    x = {k:r[k] for k in KEEP if k in r}
    x["page_id"] = str(index)
    for key in ("fields","second"):
        v = r.get(key)
        x[key] = {k:v.get(k) for k in FIELDS} if v is not None else None
    return x


def predict(reads, bundles, decide):
    pred = {name:{} for name in VARIANTS}
    for ids in bundles.values():
        for name in VARIANTS:
            rows = decide([project(reads[pid],i) for i,pid in enumerate(ids)], variant=name)
            for i,(pid,row) in enumerate(zip(ids,rows,strict=True)):
                require(row["page_id"] == str(i), "Decision order changed")
                a = row["boundary"]
                require(a["status"] in {"accept","review","abstain"}, "Bad status")
                require(a["status"]!="accept" or isinstance(a["value"],bool), "Non-boolean accept")
                pred[name][pid] = dict(row,page_id=pid)
    all_ids = [pid for ids in bundles.values() for pid in ids[1:]]
    pred["always_continue"] = {p:{"boundary":{"value":False,"status":"accept"}} for p in all_ids}
    if all_ids and all(reads[p].get("confidence") is not None for p in all_ids):
        # Resolve ties by manifest order, before labels are loaded.
        k = sum(pred["full"][p]["boundary"]["status"]=="accept" for p in all_ids)
        kept = set(sorted(all_ids,key=lambda p:-reads[p]["confidence"])[:k])
        pred["confidence_matched"] = {
            p:{"boundary":dict(pred["plain"][p]["boundary"],status="accept" if p in kept else "review")}
            for p in all_ids}
    return pred


def pct(a,b):
    return round(100*a/b,4) if b else None


@lru_cache(None)
def upper(k,n):
    """One-sided exact Clopper-Pearson upper error limit, as a percentage."""
    if not n:
        return None
    if k==n:
        return 100.
    logs = [math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1) for i in range(k+1)]
    lo,hi = 0.,1.
    for _ in range(48):
        p = (lo+hi)/2
        a,b = math.log(p),math.log1p(-p)
        cdf = math.fsum(math.exp(x+i*a+(n-i)*b) for i,x in enumerate(logs))
        if cdf > .05:
            lo=p
        else:
            hi=p
    return math.ceil(hi*1e6)/1e4


def norm(value):
    if value is None:
        return None
    return " ".join(unicodedata.normalize("NFKC",str(value)).casefold().split())


def metrics(rows, boundary=True, bounds=True):
    n=len(rows)
    accepted=[(a["value"],y) for a,y in rows if a["status"]=="accept"]
    k=len(accepted)
    review=sum(a["status"]=="review" for a,y in rows)
    abstain=sum(a["status"]=="abstain" for a,y in rows)
    require(n==k+review+abstain,"Invalid status")
    c=sum(norm(v)==norm(y) for v,y in accepted)
    out=dict(n=n,accepted=k,correct=c,wrong=k-c,review=review,abstain=abstain,
             accuracy=pct(c,k),coverage=pct(k,n),review_pct=pct(review,n),
             abstain_pct=pct(abstain,n),unresolved_pct=pct(n-k,n))
    if bounds:
        out["upper_error_95"]=upper(k-c,k)
    if boundary:
        out.update(true_starts=sum(y for a,y in rows), caught=sum(y and v for v,y in accepted),
                   missed=sum(y and not v for v,y in accepted),
                   false_splits=sum(not y and v for v,y in accepted))
    return out


def spans(edges):
    cuts = [0]+[i for i,v in enumerate(edges,1) if v is True]+[len(edges)+1]
    return {(a+1,b) for a,b in zip(cuts,cuts[1:]) if None not in edges[a:b-1]}


def jsonl(path,rows):
    path.write_text("".join(json.dumps(r,ensure_ascii=False,allow_nan=False)+"\n" for r in rows), encoding="utf-8", newline="")


def run(manifest,readings,labels,out,require_images=False,once=False,decide=None):
    if decide is None:
        from engine import decide
    if once and out.exists() and any(out.iterdir()):
        raise FileExistsError(f"Existing score directory {out}")
    pages,reads,groups,checked=prepare(manifest,readings,require_images)
    pred=predict(reads,groups,decide)
    out.mkdir(parents=True,exist_ok=True)
    jsonl(out/"decisions.jsonl", (pred["full"][i] for i in pages))
    # The single scoring boundary. All decisions, including confidence cuts, now exist.
    targets=table(labels)
    require(targets.keys()==pages.keys(),"Missing or extra labels")
    require(all(isinstance(v["start"],bool) for v in targets.values()),"Invalid boundary target")
    ids=[p for g in groups.values() for p in g[1:]]
    def pairs(name,ps):
        return [(pred[name][p]["boundary"],targets[p]["start"]) for p in ps]
    scores={name:metrics(pairs(name,ids)) for name in pred}
    errors=[]; stats=[]; cond=defaultdict(list); fields=defaultdict(list)
    for bundle,seq in groups.items():
        rows=pairs("full",seq[1:])
        actual=spans([y for a,y in rows])
        from engine import release
        released={(d["first"],d["last"]) for d in release([pred["full"][p] for p in seq])}
        stats.append(dict(bundle_id=bundle,**metrics(rows),true_documents=len(actual),
                          released=len(released),exactly_released=len(actual&released)))
        for p in seq:
            label=targets[p];row=pred["full"][p]
            answers=[]
            if p!=seq[0]:
                cond[label["condition"]].append(p)
                answers.append(("boundary",row["boundary"],label["start"]))
            for f,y in label.get("fields",{}).items():
                require(f in FIELDS,"Unknown target field")
                a=row["fields"].get(f,dict(status="abstain",value=None))
                fields[f].append((a,y))
                answers.append((f,a,y))
            for key,a,y in answers:
                if a["status"]=="accept" and norm(a["value"])!=norm(y):
                    errors.append(dict(bundle_id=bundle,page_id=p,task=key,condition=label["condition"],
                                       expected=y,decision=a))
    bad=sum(x["wrong"]>0 for x in stats)
    bundles=dict(n=len(stats),any_silent_error=bad,upper_error_95=upper(bad,len(stats)),
                 **{k:sum(s[k] for s in stats) for k in ("true_documents","released","exactly_released")})
    jsonl(out/"errors.jsonl",errors)
    jsonl(out/"bundles.jsonl",stats)
    conditions={key:metrics(pairs("full",ps)) for key,ps in cond.items()}
    fields_report={key:metrics(rows,False) for key,rows in fields.items()}
    direct_fields={}
    for key in fields:
        pairs_field=[]
        for p in pages:
            ys=targets[p].get("fields",{})
            if key not in ys:
                continue
            v=(reads[p].get("fields") or {}).get(key)
            pairs_field.append((dict(value=v,status="accept" if v is not None else "abstain"),ys[key]))
        direct_fields[key]=metrics(pairs_field,False)
        direct_fields[key]["correct_over_all_pct"]=pct(direct_fields[key]["correct"],len(pairs_field))
    full=pairs("full",ids)
    curve=[]
    for cut in sorted({a["strength"] for a,y in full if a["status"]=="accept"}):
        rows=[(dict(a,status="review") if a["status"]=="accept" and a["strength"]<cut else a,y) for a,y in full]
        curve.append(dict(min_strength=cut,**metrics(rows,bounds=False)))
    with (out/"curve.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=["min_strength",*metrics([],bounds=False)])
        writer.writeheader();writer.writerows(curve)
    times=[r["seconds"] for r in reads.values() if r.get("seconds") is not None]
    provenance=dict(pages=len(pages),images_verified=checked,
                    seconds_recorded=len(times),seconds_total=round(sum(times),4),
                    seconds_median=statistics.median(times) if times else None,
                    second_reads=sum(r.get("second") is not None for r in reads.values()),
                    pages_with_confidence=sum(r.get("confidence") is not None for r in reads.values()),
                    parse_failures=sum(r.get("parse_ok") is False for r in reads.values()),
                    models=sorted({r["model"] for r in reads.values()}),
                    revisions=sorted({r["revision"] for r in reads.values()}),
                    prompts=sorted({r["prompt_hash"] for r in reads.values()}),
                    hashes={key:sha(path) for key,path in dict(manifest=manifest,readings=readings,labels=labels,
                        decisions=out/"decisions.jsonl").items()})
    summary=dict(boundary=scores,bundles=bundles,conditions=conditions,fields=fields_report,direct_fields=direct_fields,provenance=provenance,
                 note="Percentages. One-sided exact 95% upper limits assume independent trials. Within-bundle errors can cluster. First pages excluded from boundary metrics.")
    (out/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False),encoding="utf-8")
    return summary
