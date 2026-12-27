"""Matched-packet cross-check. Open-weight signatures replace the hosted page read."""
from pathlib import Path
from evaluate import parse
from verify import infer,summarize
from replay import test
from score import signal
import json
def combine(hosted,weights):
    packet={row['stream']:row for row in hosted};out=[]
    for s in weights:
        h=packet[s['key']]
        assert len(h['rows'])+1==len(s['pages'])
        pages=[]
        for r in s['pages']:
            x=parse(r['raw']);pages.append(json.dumps({'p':x.get('page'),'n':x.get('total'),'ref':x.get('id')}))
        rows=[]
        for j,(a,b) in enumerate(zip(pages,pages[1:])):
            pair=h['rows'][j]['features']
            assert h['rows'][j]['truth']==s['pages'][j+1]['truth']
            f=signal(a,b,'','')
            for k in ('left','top','aspect_change'):f[k]=pair[k]
            rows.append(dict(features=f,truth=s['pages'][j+1]['truth']))
        out.append(dict(stream=h['stream'],group=h['group'],rows=rows))
    return out
if __name__=='__main__':
    data=combine(json.loads(Path('sandhi-evidence.json').read_text()),json.loads(Path('weights-evidence/observations.json').read_text()))
    results=[]
    for name,rows in [('public',data[:24]),('stress',data[24:])]:
        for method in ['verified','strict']:
            r,d=test(rows,name,method);print(r);results.append(r)
            if method=='verified':Path('reports/hybrid-'+name+'.json').write_text(json.dumps(d,indent=2))
    Path('reports/hybrid.json').write_text(json.dumps(results,indent=2))
