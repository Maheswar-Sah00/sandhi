import json
from pathlib import Path
from collections import defaultdict
from eval import metrics
from .counters import checked
def check(d,out=None):
 def read(k):return list(map(json.loads,(d/(k+'.jsonl')).read_text(encoding='utf8').splitlines()))
 groups=defaultdict(list)
 for m,r in zip(read('manifest'),read('readings'),strict=True):
  assert m['sha256']==r['sha256'] and m['page_id']==r['page_id']
  groups[m['bundle_id']].append(r)
 answers=[r for seq in groups.values() for r in checked(seq)[1:]]
 if out:out.write_text(''.join(json.dumps(r,ensure_ascii=True)+'\n' for r in answers))
 labels={a['page_id']:a['start'] for a in read('labels')}
 pairs=[(a['boundary'],labels[a['page_id']]) for a in answers]
 return metrics(pairs)
if __name__=='__main__':
 import sys
 names=['dev','official-dev'] if '--validation' not in sys.argv else ['gst','sample','openpss','bilingual-dev']
 dst=Path('results/transfer')
 result={k:check(Path('data')/k,dst/(k+'-checked.jsonl')) for k in names}
 (dst/('development.json' if 'dev' in names else 'validation.json')).open('x').write(json.dumps(result,indent=2))
 print([(k,a['correct'],a['wrong'],a['coverage']) for k,a in result.items()])
