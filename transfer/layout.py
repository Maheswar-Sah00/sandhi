"""Structural corroboration only. No recogniser, text or metadata features."""
import numpy as np
from PIL import Image
def layout(im):
 g=np.asarray(im.convert("L").resize((112,144)),dtype=np.float32)
 a=np.clip((np.quantile(g,.93)-g)/160,0,1)
 ink=a>.19
 y,x=np.nonzero(ink)
 s=[]
 for z in (y/144,x/112):
  s.extend(np.quantile(z if len(z) else [0],[0,.01,.05,.2,.5,.8,.95,.99,1]))
 for z in [a,a[:36],a[-36:],a[36:108]]:
  s.extend([z.mean(),z.std(),(z>.7).mean(),(z>.1).mean()])
  for k in [0,1]:
   c=z.mean(k)
   s.extend([c.std(),c.max(),(c<.005).mean(),np.abs(np.diff(z,axis=k)).mean()])
 s.extend(a.reshape(12,12,7,16).mean((1,3)).ravel())
 return np.asarray(s,dtype='f'),a
def features(prev,cur):
 x,a=prev;y,b=cur
 f=[]
 for u,v in [(a,b),(a[:36],b[:36]),(a[-36:],b[-36:]),(a.mean(0),b.mean(0)),(a.mean(1),b.mean(1)),(a[-36:],b[:36])]:
  f.extend([np.abs(u-v).mean(),np.minimum(u,v).sum()/(np.maximum(u,v).sum()+1e-6),np.sum(u*v)/(np.linalg.norm(u)*np.linalg.norm(v)+1e-6)])
 return np.r_[x,y,np.abs(x-y),f].astype('f')
def extract(d):
 import hashlib,json
 records=[];last=None
 for r in map(json.loads,(d/'manifest.jsonl').read_text().splitlines()):
  f=d/r['image'];assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
  with Image.open(f) as im:cur=layout(im)
  if r['position']!=1:records.append(features(last,cur))
  last=cur
 return np.stack(records)
if __name__=='__main__':
 import sys
 from pathlib import Path
 for name in sys.argv[1:]:
  d=Path(name);x=extract(d);print(name,x.shape,flush=True)
  np.save(d/'layout.npy',x)
