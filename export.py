"""Export the exact boundary signals used for replay, leaving free text and identifiers private."""
from pathlib import Path
import json,sys
from evaluate import parse,score,run
from collections import defaultdict
src=Path(sys.argv[1]);target=Path(sys.argv[2]);target.mkdir(exist_ok=True)
obs=json.loads((src/'observations.json').read_text())
assert len(obs)==32
signals=[]
for s in obs:
    ids={};pages=[]
    for p in s['pages']:
        r=parse(p['raw'])
        if r:
            r.pop('title')
            if r['id']:r['id']=ids.setdefault(r['id'],'REF'+str(len(ids)+1))
            r['start']=r['start'] if r['start'] in ['FIRST','CONTINUE'] else 'UNKNOWN'
        pages.append(dict(truth=p['truth'],hash=p['hash'],raw=json.dumps(r) if r else ''))
    signals.append(dict(s,pages=pages))
for c in range(5):
    assert score(obs,c,c==0)==score(signals,c,c==0)
(target/'observations.json').write_text(json.dumps(signals,indent=1))
if (src/'run.json').exists():(target/'run.json').write_bytes((src/'run.json').read_bytes())
else:(target/'run.json').write_text(json.dumps(dict(backend='BharatGen hosted API',model='patram1.5-7B',max_tokens=100,temperature=0),indent=2))
run(target)
