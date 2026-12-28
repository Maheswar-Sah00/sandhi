"""Verify the earlier Colab image-only audit separately. Does not run OCR or train a model."""
import json
from pathlib import Path
from collections import Counter
from eval import metrics
def check():
 def load(n):return json.loads((Path('archive')/(n+'.json')).read_text())
 reads=load('gpu');streams=load('test');audit=load('gpu-audit')
 pairs=[];decisions=[]
 for s,record in zip(streams,audit,strict=True):
  for i,(h,d) in enumerate(zip(s['h'][1:],record['answers'],strict=True),2):
   assert d['before_page']==i and reads[h]==d['Patram']
   status={'send for review':'review'}.get(d['status'],d['status'])
   if status=='accept':assert d['answer']==reads[h] and reads[h] in ('START','CONTINUE')
   decisions.append(dict(status=status,value=d['answer']=='START' if status=='accept' else None))
 labels=[bool(v) for s in streams for v in s['y']]
 out=metrics(list(zip(decisions,labels,strict=True)))
 saved=next(r for r in load('gpu-scores') if r['sample']=='all' and r['cut']==.8)
 for k in ('n','accepted','correct','review','abstain'):assert out[k]==saved[k]
 return dict(previous_colab_image_only=True,raw_counts=dict(Counter(reads.values())),pages=sum(len(s['h']) for s in streams),boundary=out)
if __name__=='__main__':print(json.dumps(check(),indent=2))
