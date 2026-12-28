"""Offline replay. Write into a fresh, temporary directory by default."""
import json,tempfile,sys
from pathlib import Path
from eval import run
SETS=('sample','gst','openpss')
def report(name,s):
 print(name,s['provenance']['pages'],'pages')
 for v,m in s['boundary'].items():
  print(v, *(f'{k}={m[k]}' for k in ('n','accepted','wrong','accuracy','coverage','review_pct','abstain_pct','upper_error_95')))
 print('Documents',s['bundles'])
 for k,m in s['fields'].items():print(k,m['accepted'],m['wrong'],m['accuracy'],m['coverage'])
 for k,m in s['conditions'].items():print(k,m['n'],m['wrong'],m['coverage'])
if __name__=='__main__':
 for name in SETS:
  d=Path('data')/name
  if '--print' in sys.argv:
   report(name,json.loads((Path('results')/name/'summary.json').read_text()))
   continue
  with tempfile.TemporaryDirectory() as tmp:
   s=run(d/'manifest.jsonl',d/'readings.jsonl',d/'labels.jsonl',Path(tmp),require_images=name=='sample')
   gold=json.loads((Path('results')/name/'summary.json').read_text())
   for k in ('boundary','fields','conditions','bundles'):assert s[k]==gold[k],(name,k)
   assert s['provenance']['hashes']==gold['provenance']['hashes']
   report(name,s)
