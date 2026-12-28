"""Optional real OCR sidecar verification. No labels, filenames or positions in features."""
import re,sys,collections,json
import pyarrow.parquet as pq
from pathlib import Path
import os
os.environ.setdefault('OMP_NUM_THREADS','3')
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier,VotingClassifier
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
 for pat in [r'\b(?:to|aan|from|van|cc|date|datum|verzonden|sent|subject|onderwerp)\b',r'\d{1,2}:\d{2}',r'@',r'\b(?:re|fw|fwd|doorst)\s*:',r'^\s*\d{5,9}\s*$',r'\b(?:maandag|dinsdag|woensdag|donderdag|vrijdag|zaterdag|zondag)\b',r'\b(?:januari|februari|maart|april|mei|juni|juli|augustus|september|oktober|november|december)\b',r'\b(?:bijlage|versie|notitie|ministerie|kenmerk|directie|verslag|besluit|kamerbrief)\b',r'\b(?:groet|groeten|regards|sent from|telefoon|disclaimer)\b',r'\d{4,}',r'\d[.]\d']:
  match=re.search(pat,t,re.M)
  stats.extend([min(1500,match.start()) if match else 2000,len(re.findall(pat,t[:800],re.M))])
 lines=[l.strip() for l in t.splitlines() if l.strip()]
 stats.extend([len(lines),len(lines[0]) if lines else 0,len(lines[-1]) if lines else 0,len(set(lines)),sum(len(l)<18 for l in lines)])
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
 test=list(packets(root+'/long.parquet',13));ids=[s[0] for s in test]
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
 m=VotingClassifier([('trees',ExtraTreesClassifier(n_estimators=120,min_samples_leaf=3,random_state=77,n_jobs=3)),('boost',HistGradientBoostingClassifier(max_iter=150,max_leaf_nodes=20,l2_regularization=2,random_state=77))],voting='soft').fit(np.asarray(X,dtype=np.float32),Y)
 return m,d,test
def generate(root):
 from read import digest
 m,d,test=fit(root)
 probs=[]
 for sid,ps in test:
  arr=[parse(t) for _,t,y in sorted(d[sid])]
  probs.append(m.predict_proba([pair(a,b) for a,b in zip(arr,arr[1:])])[:,1].tolist())
 Path('rich_scores.json').write_text(json.dumps(probs))
 expected=sum([json.loads(Path(name+'.json').read_text()) for name in ['test','holdout','validation']],[])
 for s,(sid,ps) in zip(expected,test,strict=True):
  assert s['stream']==sid and s['h']==[digest(im) for _,im in ps]
if __name__=='__main__':generate(sys.argv[1])
