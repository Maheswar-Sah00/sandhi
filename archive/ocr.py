"""Optional real OCR sidecar verification. No labels, filenames or positions in features."""
import re,sys,collections,json
import pyarrow.parquet as pq
from pathlib import Path
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
def tokens(t):return set(re.findall(r'\w{3,}',t.lower()))
def sim(a,b):return len(a&b)/max(1,len(a|b))
def parse(text):
 t=text.lower().strip()
 head=t[:350]
 nums=set(re.findall(r'(?m)^\s*(\d{5,9})\s*$',t[:180]))
 stats=[len(t),len(t.splitlines()),len(t.partition('\n')[0]),int(t[:1].isdigit()),int(text.strip()[:1].isupper()),len(nums)]
 for pat in [r'(?:to|aan|from|van)\s*[:;]',r'(?:subject|onderwerp|verzonden|sent|datum|date|cc|bcc)\s*[:;]',r'@',r'\d{2}[-/]\d{2}',r'(?:pagina|page)\s*1\b',r'(?:pagina|page)\s*[2-9]',r'(?:dear|geachte|beste|betreft|nota|memo|advies|vergadering|agenda|verslag)\b',r'\d{5,}',r'\b1[. ]',r'\b[2-9]\.']:
  stats.extend([len(re.findall(pat,head[:50])),len(re.findall(pat,head))])
 return np.array(stats),nums,tokens(head),tokens(t),tokens(t[-300:]),t[:45]
def pair(a,b):
 x,i,u,v,w,h=a;y,j,p,q,r,g=b
 return [*x,*y,*abs(x-y),int(bool(i&j)),int(bool(i and j and not i&j)),sim(u,p),sim(v,q),sim(w,p),sim(w,r),int(g==h),len(v&q)]
def loadtext(files,ids=None):
 groups=collections.defaultdict(list)
 for f in files:
  for batch in pq.ParquetFile(f).iter_batches(batch_size=512,columns=['stream_id','text','label','position']):
   for r in batch.to_pylist():
    k=r['stream_id']
    if ids is None or k in ids:groups[k].append((r['position'],r['text'] or '',r['label']))
 return groups
def fit(root):
 from read import packets
 test=list(packets(root+'/long.parquet',10));ids=[s[0] for s in test]
 d=loadtext([root+'/long.parquet'],ids);tr=loadtext([root+'/longtrain.parquet',root+'/longtrain2.parquet'])
 assert not set(ids)&set(tr)
 seen={t for g in d.values() for _,t,_ in g if t}
 X=[];Y=[]
 for k,rows in tr.items():
  last=None
  for _,t,y in sorted(rows):
   if t in seen:last=None;continue
   a=parse(t)
   if last is not None:X.append(pair(last,a));Y.append(y)
   last=a
 print(len(X),len(tr),flush=True)
 m=ExtraTreesClassifier(n_estimators=128,min_samples_leaf=3,random_state=77,n_jobs=3).fit(X,Y)
 return m,d,test
def generate(root):
 from read import digest
 m,d,test=fit(root)
 probs=[]
 for sid,ps in test:
  arr=[parse(t) for _,t,y in sorted(d[sid])]
  probs.append(m.predict_proba([pair(a,b) for a,b in zip(arr,arr[1:])])[:,1].tolist())
 Path('text_scores.json').write_text(json.dumps(probs))
 Path('holdout.json').write_text(json.dumps([dict(stream=sid,h=[digest(im) for _,im in ps],y=[y for y,_ in ps[1:]]) for sid,ps in test[7:]]))
if __name__=='__main__':generate(sys.argv[1])
