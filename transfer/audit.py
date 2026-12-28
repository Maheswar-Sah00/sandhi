"""Reproduce exploratory follow-up without changing the frozen test scores."""
from pathlib import Path
from collections import defaultdict
import json,numpy as np
from eval import metrics
from .guard import guarded
from .fit import inputs,rows,target,trees,choose,GroupKFold
D=Path('data/transfer')
def score(p,y):
 idx=set(choose(p)[:int(np.ceil(len(p)*.70))])
 return metrics([(dict(status='accept' if i in idx else 'review',value=bool(v>=.5)),bool(label)) for i,(v,label) in enumerate(zip(p,y,strict=True))])
def audit():
 d=D/'fit';m,i=inputs(d);x=np.load(d/'layout.npz')['x'];y=target(d,m,i)
 groups=[m[j]['bundle_id'] for j in i]
 p=np.zeros(len(y))
 for tr,va in GroupKFold(4).split(x,y,groups):
  p[va]=trees().fit(x[tr],y[tr]).predict_proba(x[va])[:,1]
 result={'grouped_layout_development':score(p,y)}
 model=trees().fit(x,y)
 hashes={r['sha256'] for r in m}
 for name in ['openpss','unseen']:
  d=D/name;m,i=inputs(d)
  assert not hashes.intersection(r['sha256'] for r in m)
  hashes.update(r['sha256'] for r in m)
  p=model.predict_proba(np.load(d/'layout.npz')['x'])[:,1]
  result[name+'_layout_only']=score(p,target(d,m,i))
 for name in ['gst','sample','openpss']:
  d=Path('data')/name;m,i=inputs(d);r=rows(d,'readings')
  g=defaultdict(list)
  for a,b in zip(m,r,strict=True):
   assert a['sha256']==b['sha256'] and a['page_id']==b['page_id']
   g[a['bundle_id']].append(b)
  dec=[item['boundary'] for group in g.values() for item in guarded(group)[1:]]
  result[name+'_packet_guard']=metrics([(a,bool(y)) for a,y in zip(dec,target(d,m,i),strict=True)])
 return result
if __name__=='__main__':
 print(json.dumps(audit(),indent=2))
