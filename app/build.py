"""Generate a self-contained replay from one or more whole bundles."""
from pathlib import Path
from collections import defaultdict
import json
import base64
import hashlib
import sys
import argparse

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import conflicts, decide
from transfer.counters import checked

def encode(raw):
    return base64.b64encode(raw).decode("ascii")

def parse(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8-sig").splitlines() if line.strip()]

def grouped(manifest,readings):
    reads={r["page_id"]:r for r in parse(readings)}
    bundles=defaultdict(list)
    for row in parse(manifest):
        if set(row)!={"page_id","bundle_id","image","sha256","position"}:
            raise ValueError("Unexpected manifest fields")
        bundles[row["bundle_id"]].append(row)
    for bid,rows in bundles.items():
        rows.sort(key=lambda x:x["position"])
        if not all(r["page_id"] in reads for r in rows):
            continue
        images=[]
        for row in rows:
            p=(Path(manifest).parent / row["image"]).resolve()
            if not p.is_relative_to(Path(manifest).resolve().parent):
                raise ValueError("Path outside manifest directory")
            images.append(p.read_bytes())
            if hashlib.sha256(images[-1]).hexdigest()!=row["sha256"]:
                raise ValueError("Manifest checksum mismatch")
        yield package(bid,images,[reads[r["page_id"]] for r in rows], policy=decide)

def package(bid,images,reads,policy=checked):
    safe=[]
    for raw,r in zip(images,reads,strict=True):
        if hashlib.sha256(raw).hexdigest()!=r["sha256"]:
            raise ValueError("Page differs from the saved reading")
        mime="png" if raw.startswith(b"\x89PNG") else "jpeg" if raw.startswith(b"\xff\xd8") else None
        if not mime:
            raise ValueError("Use PNG or JPEG pages")
        safe.append(dict(image=encode(raw),mime=mime,**{k:r.get(k) for k in ("model","revision","prompt_hash","page_id","sha256","text","second_text","fields","second","start","second_start")}))
    return dict(bundle=bid,readings=safe,decisions=policy(reads),conflicts=conflicts(reads))

def render(bundles,source="Saved Patram readings"):
    if not bundles:
        raise ValueError("No complete bundle has saved readings")
    folder=ROOT/"site"
    payload=json.dumps(dict(source=source,bundles=bundles),ensure_ascii=True).replace("<","\\u003c")
    return ((folder/"template.html").read_text(encoding="utf-8")
        .replace("__FONT__",encode((folder/"Manrope.ttf").read_bytes()))
        .replace("__LICENSE__", (folder/"OFL.txt").read_text(encoding="utf-8"))
        .replace("__PAYLOAD__",payload))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest",default="data/dev/manifest.jsonl")
    parser.add_argument("--readings",default="data/dev/readings.jsonl")
    parser.add_argument("--output",default="docs/index.html")
    parser.add_argument("--limit",type=int,default=3)
    args=parser.parse_args()
    from itertools import islice
    bundles=list(islice(grouped(args.manifest,args.readings),args.limit))
    Path(args.output).write_text(render(bundles),encoding="utf-8")
    print("Exported",len(bundles),"bundles to",args.output)




