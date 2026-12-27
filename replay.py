"""One-command CPU replay with uncertainty and a direct comparator."""
import json,random,sys,math
from pathlib import Path
from verify import summarize,infer
def summarize_groups(data,source):
    if source=='OpenPSS':yield 'OpenPSS',data;return
    for group in ['public','pilot','later','stress']:
        part=[s for s in data if {'public':s['group'] in ('dev','heldout'),'pilot':s['group']=='dev','later':s['group']=='heldout','stress':s['group'] not in ('dev','heldout')}[group]]
        if part:yield group,part
def test(data,group,mode):
    pairs=[];details=[];wrong_splits=missed=review=abstain=0
    for s in data:
        inputs=[r['features'] for r in s['rows']]
        if mode=='no_shape':inputs=[dict(f,aspect_change=0) for f in inputs]
        result=infer(inputs,5 if mode=='strict' else 3 if mode=='broad' else 4,mode=='broad')
        if mode in ['always_split','horizontal','vertical','agreement']:
            from review import releasable,prioritize
            edges=[]
            for f in inputs:
                x,y=f['left'],f['top']
                edges.append({'always_split':1,'horizontal':x,'vertical':y,'agreement':x if x==y else None}[mode])
            result=dict(answers=[dict(before_page=i+2,answer={1:'new',0:'continue',None:None}[x],status='accept' if x is not None else 'abstain') for i,x in enumerate(edges)],released=releasable(edges),questions=prioritize(edges))
        correct=kept=0
        for a,r in zip(result['answers'],s['rows']):
            a['expected']='new' if r['truth'] else 'continue'
            if a['status']=='accept':
                kept+=1
                if a['answer']==a['expected']:correct+=1
                elif r['truth']:missed+=1
                else:wrong_splits+=1
            elif a['status']=='abstain':abstain+=1
            else:review+=1
        pairs.append((len(inputs),kept,correct))
        details.append(dict(stream=s['stream'],group=s['group'],**result))
    def calc(cols):
        n,k,c=map(sum,zip(*cols))
        return [round(100*c/k,2) if k else None,round(100*k/n,2)]
    acc,cov=calc(pairs);n,k,c=map(sum,zip(*pairs))
    assert n==k+review+abstain and k-c==missed+wrong_splits
    out=dict(dataset=group,policy=mode,decisions=n,accepted=k,correct=c,accuracy=acc,coverage=cov,review=review,review_pct=round(100*review/n,2),abstain=abstain,missed_split=missed,false_split=wrong_splits)
    if mode=='verified':
        rng=random.Random(7391);boot=[calc(rng.choices(pairs,k=len(pairs))) for _ in range(2000)]
        for i,name in enumerate(['accuracy','coverage']):
            values=sorted(a[i] for a in boot if a[i]!=None)
            out[name+'_interval']=[values[int(t*(len(values)-1))] for t in [.025,.975]] if values else []
    return out,details
if __name__=='__main__':
    folder=Path('reports');folder.mkdir(exist_ok=True)
    rows=[];ids=set()
    for fname,source in [('sandhi-evidence.json','Nutrient'),('external.json','OpenPSS')]:
        if not Path(fname).exists():continue
        data=json.loads(Path(fname).read_text())
        if source=='OpenPSS':
            common={h for s in data for h in s['hashes']}&ids
            print('Exact image overlap with Nutrient:',len(common))
        ids.update(h for s in data for h in s['hashes'])
        for group,part in summarize_groups(data,source):
            for mode in ['always_split','horizontal','vertical','agreement','broad','no_shape','verified','strict']:
                result,details=test(part,group,mode)
                if mode=='verified':
                    print(result)
                    (folder/(group+'-answers.json')).write_text(json.dumps(details,indent=1))
                rows.append(result)
    (folder/'comparison.json').write_text(json.dumps(rows,indent=2))
    for p in ['evidence','weights-evidence','gpu-evidence']:
        if Path(p,'observations.json').exists():
            import evaluate
            print('Legacy single-page run:',p);evaluate.run(p)
        if Path(p,'decisions.json').exists():
            print('Open-weight pair run:',p);print(summarize(json.loads(Path(p,'decisions.json').read_text())))
