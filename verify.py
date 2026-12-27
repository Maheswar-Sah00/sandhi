"""Transparent verification from the two pair readings and independent page cues."""
from score import signal,route
from review import releasable,prioritize
def verify(f):
    a,b=f['left'],f['top']
    if f['ref']==1 and f['seq']!=-1 and not f['reset'] and not f['aspect_change']:
        return 0,5,'Matching reference and compatible page geometry'
    if f['seq']==1 and f['ref']!=-1 and not f['reset'] and not f['aspect_change'] and f['lang']!=-1:
        return 0,4,'Consecutive page numbers and compatible geometry'
    if f['reset'] and f['ref']==-1 and (a==1 or b==1):
        return 1,5,'Reference changed at a new first page'
    if f['aspect_change'] and f['ref']!=1 and f['seq']!=1 and a==1:
        if b==1 or f['lang']==-1 or f['seq']==-1 or f['ref']==-1:
            return 1,5,'Page shape changed with multiple split cues'
        return 1,4,'Page shape changed and horizontal pair indicated split'
    if a==1 and b==1 and f['seq']!=1 and f['ref']!=1:
        return 1,4,'Both pair readings indicate a split'
    if f['reset'] and f['seq']==-1 and f['ref']!=1 and (a==1 or b==1) and f['count']!=0:
        return 1,4,'Printed page reset with explicit totals and split cue'
    action,grade,why=route(f)
    return action,min(3,grade),why
def infer(features,cut=4,original=False):
    rows=[];edges=[]
    for j,f in enumerate(features,2):
        y,g,reason=(route if original else verify)(f)
        status='abstain' if y is None else 'accept' if g>=cut else 'send for review'
        rows.append(dict(before_page=j,answer={1:'new',0:'continue',None:None}[y],status=status,strength=g,reason=reason))
        edges.append(y if status=='accept' else None)
    return dict(answers=rows,released=releasable(edges),questions=prioritize(edges))
def live_scan(images,reader,cut=4):
    from sandhi import Q1,Q2,Q3,pair
    pages=[reader(im,Q3) for im in images]
    feats=[signal(pages[j],pages[j+1],reader(pair(a,b,False),Q1),reader(pair(a,b,True),Q2)) for j,(a,b) in enumerate(zip(images,images[1:]))]
    for f,x,y in zip(feats,images,images[1:]):
        a=x.width/x.height;b=y.width/y.height;f['aspect_change']=int(max(a/b,b/a)>1.05)
    return infer(feats,cut)
def summarize(data):
    out=[]
    for name,check in [('pilot',lambda g:g=='dev'),('later',lambda g:g=='heldout'),('public',lambda g:g in ('dev','heldout')),('stress',lambda g:g not in ('dev','heldout'))]:
        for label,cut,original in [('broad',3,True),('verified',4,False),('strict',5,False)]:
            n=keep=wrong=review=merge=exact=released=docs=0
            for packet in data:
                if not check(packet['group']):continue
                rows=packet['rows'];pred=infer([r['features'] for r in rows],cut,original)
                gold=set(releasable([r['truth'] for r in rows]));docs+=len(gold)
                released+=len(pred['released']);exact+=len(gold.intersection(pred['released']))
                for a,row in zip(pred['answers'],rows):
                    n+=1
                    if a['status']=='accept':
                        keep+=1
                        if int(a['answer']=='new')!=row['truth']:wrong+=1;merge+=row['truth']
                    elif a['status']=='send for review':review+=1
            if not n:continue
            out.append(dict(dataset=name,policy=label,gaps=n,accepted=keep,wrong=wrong,merges=merge,review=review,abstentions=n-keep-review,accuracy=round(100*(keep-wrong)/keep,2) if keep else None,coverage=round(100*keep/n,2),exact=exact,released=released,documents=docs))
    return out
if __name__=='__main__':
    import json,sys
    from pathlib import Path
    data=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else 'sandhi-evidence.json').read_text())
    for row in summarize(data):print(*row.values())
