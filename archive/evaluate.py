from read import *
from sklearn.ensemble import ExtraTreesClassifier
from review import prioritize,releasable
def data(p):return json.loads(Path(p+'.json').read_text())
def model():
 ids={h for s in data('test') for h in s['h']}
 pairs=[(x,y) for s in data('train') for a,b,x,y in zip(s['h'],s['h'][1:],s['x'],s['y']) if a not in ids and b not in ids]
 return ExtraTreesClassifier(n_estimators=200,min_samples_leaf=2,random_state=7).fit(*zip(*pairs))
def decide(fs,reads,m,cut=.8):
 scores=m.predict_proba(fs)[:,1]
 answers=[];edges=[]
 for j,(p,v) in enumerate(zip(scores,reads[1:],strict=True),2):
  k={'START':1,'CONTINUE':0}.get(v)
  ok=k!=None and (cut==0 or (p if k else 1-p)>=cut)
  edges.append(k if ok else None)
  answers.append(dict(before_page=j,Patram=v,layout_split_score=round(float(p),3),answer=v if ok else None,status='accept' if ok else 'abstain' if k==None else 'send for review'))
 return dict(answers=answers,released=releasable(edges),questions=prioritize(edges))
def run(source):
 m=model();cache=data(source);results=[]
 for cut in [0,.65,.8,.9]:
  rows=[];streams=[]
  for s in data('test'):
   r=decide(s['x'],[cache[h] for h in s['h']],m,cut)
   streams.append(r)
   for a,y,x in zip(r['answers'],s['y'],s['x']):
    rows.append((a,y,x[12]<.06))
  for name,z in [('all',rows),('low contrast',[r for r in rows if r[2]])]:
   auto=[(a['answer']=='START',y) for a,y,_ in z if a['status']=='accept']
   k=len(auto);c=sum(p==y for p,y in auto)
   out=dict(cut=cut,sample=name,n=len(z),accepted=k,correct=c,accuracy=round(100*c/k,2) if k else None,coverage=round(100*k/len(z),2) if z else None,review=sum(a['status']=='send for review' for a,_,_ in z),abstain=sum(a['status']=='abstain' for a,_,_ in z),missed=sum(not p and y for p,y in auto),false_split=sum(p and not y for p,y in auto),true_splits=sum(y for a,y,_ in z))
   print(out);results.append(out)
  if cut==.8:Path(source+'-audit.json').write_text(json.dumps(streams,indent=2))
 Path(source+'-scores.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'reads')
