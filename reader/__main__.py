"""Run with python -m reader --manifest data/dev/manifest.jsonl --output readings.jsonl"""
import argparse
import io
import json
import math
from pathlib import Path
from time import perf_counter
from PIL import Image
from . import PROMPT, SECOND_PROMPT, MODEL, REV, MAX_TOKENS, digest, parse, doubtful
from .model import Patram

def pages(manifest, limit=None):
    seen = set()
    with manifest.open(encoding="utf-8-sig") as fh:
        for line in fh:
            if not line.strip():
                continue
            if limit is not None and len(seen) >= limit:
                break
            row = json.loads(line)
            if set(row) != {"page_id", "image", "sha256", "bundle_id", "position"}:
                raise ValueError("Use the five-field public manifest, never labels.")
            if row["page_id"] in seen:
                raise ValueError("Duplicate page_id")
            seen.add(row["page_id"])
            content = (manifest.parent / row["image"]).read_bytes()
            if digest(content) != row["sha256"]:
                raise ValueError("Image hash mismatch for "+str(row["page_id"]))
            yield row["page_id"], row["sha256"], Image.open(io.BytesIO(content)).convert("RGB")
    if not seen:
        raise ValueError("Empty manifest")


def run(manifest, output, limit=None, second=False, cache_dir=None):
    output.parent.mkdir(parents=True,exist_ok=True)
    cache = cache_dir or output.parent / ".patram-cache"
    cache.mkdir(parents=True,exist_ok=True)
    model = None

    def call(image, sha, prompt, view):
        nonlocal model
        key = digest("|".join((sha,MODEL,REV,digest(prompt),view,str(MAX_TOKENS),"NF4")))
        path = cache / (key+".json")
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        if model is None:
            model = Patram()
        t = perf_counter()
        raw, logps = model(image, prompt)
        elapsed = perf_counter()-t
        if not all(math.isfinite(v) for v in logps):
            logps = []
        record = dict(raw=raw, token_logprobs=logps, seconds=round(elapsed,4),
            prompt_hash=digest(prompt), runtime=model.runtime, view=view,
            confidence=math.exp(sum(logps)/len(logps)) if logps else None)
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(record,ensure_ascii=False),encoding="utf-8")
        temp.replace(path)
        return record

    with output.open("w",encoding="utf-8") as f:
        for i,(pid,sha,im) in enumerate(pages(manifest,limit),1):
            r = call(im,sha,PROMPT,"full")
            row = dict(page_id=pid, sha256=sha, model=MODEL, revision=REV,
                       **r, **parse(r["raw"]), second=None, second_start=None, second_text="")
            if second and doubtful(row):
                header = im.crop((0,0,im.width,max(1,round(im.height*.4))))
                zoom = header.resize(tuple(round(d*1.5) for d in header.size), Image.Resampling.LANCZOS)
                detail = call(zoom,sha,SECOND_PROMPT,"header40-1.5x")
                reread = parse(detail["raw"])
                row.update(second=reread["fields"],second_start=reread["start"],
                           second_text=reread["text"],second_reading=detail,
                           seconds=round(row["seconds"]+detail["seconds"],4))
            f.write(json.dumps(row,ensure_ascii=False)+"\n")
            f.flush()
            print(i,pid,row["seconds"],"seconds", "json" if row["parse_ok"] else "malformed",flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--limit",type=int)
    p.add_argument("--second",action="store_true")
    p.add_argument("--cache-dir",type=Path)
    p.add_argument("--check",action="store_true",help="Verify inputs without loading weights.")
    a = p.parse_args()
    if a.check:
        print("Verified",sum(1 for _ in pages(a.manifest,a.limit)),"images")
    else:
        run(a.manifest,a.output,a.limit,a.second,a.cache_dir)
