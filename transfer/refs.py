"""Post-hoc regression checks. No changes to original benchmarks."""
import json
from pathlib import Path
from collections import defaultdict
from eval import metrics
from .guard import guarded
def check(d):
 def read(k):return list(map(json.loads,(d/(k+'.jsonl')).read_text(encoding='utf8').splitlines()))
 groups=defaultdict(list)
 for m,r in zip(read('manifest'),read('readings'),strict=True):
  assert m['sha256']==r['sha256']
  groups[m['bundle_id']].append(r)
 out={r['page_id']:r for seq in groups.values() for r in guarded(seq)}
 labels=read('labels')
 return metrics([(out[a['page_id']]['fields']['ref'],a['fields']['ref']) for a in labels if 'ref' in a['fields']],False)
if __name__=='__main__':print(json.dumps({k:check(Path('data')/k) for k in ['gst','official-dev','sample']},indent=2))
