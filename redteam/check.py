"""Read only a named development manifest, optional cache. Never read truth or score."""
import argparse
from pathlib import Path
import json
import hashlib
from collections import Counter

def check(ok, message):
    if not ok:
        raise ValueError(message)

def rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8-sig").splitlines() if line.strip()]

def check_manifest(path, allow_missing=False):
    base=Path(path).resolve().parent
    entries=rows(path)
    seen=set()
    groups=Counter()
    hashes=Counter()
    local=0
    for row in entries:
        check(set(row)=={"page_id","position","bundle_id","image","sha256"},"Unexpected manifest columns")
        check(row["page_id"] not in seen,"Repeated page ID")
        seen.add(row["page_id"])
        groups[row["bundle_id"]]+=1
        check(groups[row["bundle_id"]]==row["position"],"Position discontinuity")
        h=row["sha256"]
        check(len(h)==64 and all(c in "0123456789abcdef" for c in h),"Bad digest")
        hashes[h]+=1
        image=(base/row["image"]).resolve()
        check(image.is_relative_to(base),"Image path escapes the packet")
        if image.exists() or not allow_missing:
            check(hashlib.sha256(image.read_bytes()).hexdigest()==h,"Image mismatch")
            local+=1
    check(seen,"Empty input")
    print(json.dumps(dict(pages=len(entries),images_verified=local,unique_hashes=len(hashes),
          extra_copies=sum(n-1 for n in hashes.values()),bundles=len(groups),
          boundaries=len(entries)-len(groups),bundle_lengths=dict(Counter(groups.values())))))
    return entries

def check_cache(path,entries):
    from reader import parse, digest, PROMPT, SECOND_PROMPT, MODEL, REV
    cache=rows(path)
    mapping={r["page_id"]:r for r in cache}
    check(len(mapping)==len(cache)==len(entries),"Missing or duplicate IDs")
    for e in entries:
        r=mapping[e["page_id"]]
        check(r["sha256"]==e["sha256"] and r["revision"]==REV and r["model"]==MODEL,"Reader provenance drift")
        check(r["prompt_hash"]==digest(PROMPT),"Unexpected prompt")
        check(not set(r).intersection({"labels","condition","label","truth","expected","ocr","ground_truth"}),"Untrusted metadata")
        for k,v in parse(r["raw"]).items():
            check(r[k]==v,"Stored fields disagree with raw Patram output")
        if "second_reading" in r and r["second_reading"]:
            rec=r["second_reading"]
            check(rec["prompt_hash"]==digest(SECOND_PROMPT),"Unexpected followup prompt")
            parsed=parse(rec["raw"])
            for k,target in [("fields","second"),("start","second_start"),("text","second_text")]:
                check(parsed[k]==r.get(target),"Second read differs from raw output")
        else:
            check(not any(r.get(k) is not None for k in ("second","second_start")) and not r.get("second_text"),
                  "Second read missing raw evidence")
    print("Open-weight readings matched raw responses and the pinned reader.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("--readings",type=Path)
    p.add_argument("--allow-missing",action="store_true")
    args=p.parse_args()
    entries=check_manifest(args.manifest,args.allow_missing)
    if args.readings:
        check_cache(args.readings,entries)
