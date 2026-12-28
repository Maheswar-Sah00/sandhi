"""Compare text-only, Patram agreement-only and gated OCR. All input pages are original scans."""
import json,sys
from pathlib import Path
from review import prioritize,releasable
def load(name):return json.loads(Path(name+'.json').read_text())
def vote(v):return {'START':1,'CONTINUE':0}.get(v,v if v in (0,1) else None)
def infer(scores,reads,mode='careful'):
 edges=[];answers=[]
 for i,(p,v) in enumerate(zip(scores,reads,strict=True),2):
  k=vote(v);proposal=int(p>=.5);strength=max(p,1-p)
  if mode=='text':cut=.8
  elif mode=='reader':cut=0;proposal=k
  elif mode=='agreement':cut=.65 if k==proposal else 2
  elif mode=='careful':cut=.80 if k==proposal else .84
  else:cut=.65 if k==proposal else .85
  y=proposal if strength>=cut else None
  edges.append(y)
  answers.append(dict(before_page=i,Patram={0:'CONTINUE',1:'START',None:'UNKNOWN'}[k],
    split_score=round(p,5),answer={0:'CONTINUE',1:'START',None:None}[y],
    status='accept' if y!=None else 'abstain' if k==None else 'send for review',
    source='OCR' if mode=='text' else 'Patram' if mode=='reader' else 'agreement' if k==proposal else 'OCR override' if y!=None else 'unresolved'))
 return dict(answers=answers,released=releasable(edges),questions=prioritize(edges))
def score(st,probs,reads,mode):
 cases=[];rows=[]
 for s,ps in zip(st,probs,strict=True):
  vs=[reads[h] for h in s['h'][1:]] if mode!='text' else [None]*len(ps)
  r=infer(ps,vs,mode)
  cases.append(dict(stream=s['stream'],**r))
  rows.extend(zip(r['answers'],s['y'],strict=True))
 n=len(rows);accepted=[(a,y) for a,y in rows if a['status']=='accept']
 k=len(accepted);miss=sum(a['answer']=='CONTINUE' and y for a,y in accepted)
 false=sum(a['answer']=='START' and not y for a,y in accepted)
 correct=k-miss-false
 return dict(policy=mode,n=n,accepted=k,correct=correct,accuracy=round(100*correct/k,2) if k else None,coverage=round(100*k/n,2),review=sum(a['status']=='send for review' for a,_ in rows),abstain=sum(a['status']=='abstain' for a,_ in rows),missed=miss,false_splits=false,starts=sum(y for a,y in rows),caught=sum(a['answer']=='START' and y for a,y in accepted),overrides=sum(a['source']=='OCR override' for a,y in accepted)),cases
def run():
 print('group reader policy n accepted correct accuracy coverage review abstain missed false_splits starts caught overrides')
 probs=load('rich_scores');out=[]
 for group,st,ps in [('original',load('test'),probs[:7]),('development',load('holdout'),probs[7:10]),('validation',load('validation'),probs[10:])]:
  for reader in ['text','reads','gpu','second']:
   if group=='development' and reader=='second':reader='extra'
   if group=='validation' and reader=='second':reader='validation_reads'
   if reader!='text' and not Path(reader+'.json').exists():continue
   cache=load(reader) if reader!='text' else {}
   if reader!='text' and any(h not in cache for s in st for h in s['h'][1:]):continue
   for mode in ['text'] if reader=='text' else ['reader','agreement','gated','careful']:
    result,cases=score(st,ps,cache,mode)
    print(group,reader,*result.values())
    out.append(dict(group=group,reader=reader,**result))
    if mode=='careful':Path(group+'-'+reader+'.json').write_text(json.dumps(cases,indent=2))
 Path('combined.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run()
