"""One-command replay. No gold labels are passed to the decision function."""
import argparse,json,re
from pathlib import Path
from review import releasable,prioritize

def parse(raw):
    try:
        obj=json.loads(raw[raw.index('{'):raw.rindex('}')+1])
        if not isinstance(obj,dict):return {}
    except (TypeError,ValueError,AttributeError):return {}
    def number(k):
        v=str(obj.get(k,'')).strip()
        return int(v) if re.fullmatch(r'[1-9][0-9]{0,5}',v) else None
    def norm(k):
        v=re.sub(r'[^A-Z0-9]','',str(obj.get(k,'')).upper())
        return v if v not in {'','NULL','UNKNOWN','NONE','NA'} else ''
    return dict(page=number('page'),total=number('total'),id=norm('id'),start=norm('start'),title=norm('title'))

def edge(a,b):
    if not a or not b:return None,0,'Missing or invalid page reading'
    x,y=a['page'],b['page']
    same=bool(a['id'] and a['id']==b['id'])
    diff=bool(a['id'] and b['id'] and a['id']!=b['id'])
    end=bool(x and x==a['total'])
    nextpage=bool(x and y and y==x+1)
    first=b['start']=='FIRST'
    cont=b['start']=='CONTINUE'
    if (x and a['total'] and x>a['total']) or (y and b['total'] and y>b['total']):
        return None,0,'Page count contradicts printed index'
    if same and (y==1 or end or (x and y and not nextpage)):
        return 1,1,'Repeated identifier conflicts with pagination'
    if diff and nextpage and cont and not end:return 1,1,'ID change conflicts with continuation'
    if diff:return 1,4,'Different document references'
    if y==1 or end:return 1,4,'Page reset or preceding document finished'
    if nextpage:return 0,4 if same or cont else 3,'Consecutive printed pages'
    if x and y and y<=x:return 1,3,'Pagination restarted or reversed'
    if x and y and y>x+1:return 1,1,'Possible missing page or new excerpt'
    if same:return 0,4 if cont else 3,'Matching reference'
    if first:return 1,3,'Patram identified a first page'
    if cont:return 0,2,'Only continuation cue'
    return None,0,'No boundary evidence'

def predict(raw,cut=3,baseline=False):
    p=list(map(parse,raw));rows=[];edges=[]
    for i,(a,b) in enumerate(zip(p,p[1:]),2):
        value,strength,reason=edge(a,b)
        if baseline:
            value={'FIRST':1,'CONTINUE':0}.get(b.get('start'))
            strength=4 if value is not None else 0;reason='Direct Patram start label'
        status='abstain' if value is None else ('accept' if strength>=cut else 'send for review')
        rows.append(dict(before_page=i,answer={1:'new',0:'continue',None:None}[value],status=status,reason=reason,strength=strength))
        edges.append(value if status=='accept' else None)
    return dict(answers=rows,released=releasable(edges) if len(p)>1 else [],questions=prioritize(edges))

def score(streams,cut,base):
    accepted=wrong=review=abstain=merges=total=exact=released=gold_count=held=badpack=0
    details=[]
    for s in streams:
        result=predict([p['raw'] for p in s['pages']],cut,base)
        labels=[p['truth'] for p in s['pages'][1:]]
        gold=set(releasable(labels));out=set(result['released'])
        gold_count+=len(gold);released+=len(out);exact+=len(gold&out);badpack+=bool(out-gold)
        if not result['questions']:held+=len(gold&out)
        for r,y in zip(result['answers'],labels):
            total+=1;r['expected']='new' if y else 'continue'
            if r['status']=='accept':
                accepted+=1
                if r['answer']!=r['expected']:wrong+=1;merges+=y
            elif r['status']=='abstain':abstain+=1
            else:review+=1
        details.append(dict(stream=s['key'],group=s['group'],incorrect_releases=sorted(out-gold),**result))
    pct=lambda a,b:round(100*a/b,2) if b else None
    return dict(method='direct' if base else 'seam-'+str(cut),n=total,accepted=accepted,wrong=wrong,wrong_merges=merges,
        accuracy=pct(accepted-wrong,accepted),coverage=pct(accepted,total),review_pct=pct(review,total),abstain_pct=pct(abstain,total),
        released=released,exact=exact,gold=gold_count,exact_if_hold_packet=held,packets_with_bad_release=badpack),details

def run(folder):
    folder=Path(folder);obs=json.loads((folder/'observations.json').read_text());allstats={}
    for source in ['public','stress']:
        data=[s for s in obs if s['source']==source]
        if not data:continue
        stats=[]
        for cut in (0,1,2,3,4):
            r,d=score(data,cut,cut==0);stats.append(r)
            print(source,r['method'],*[r[k] for k in ('n','accepted','wrong','accuracy','coverage','review_pct','abstain_pct','exact','released')])
            if cut in (0,3):(folder/(source+'-'+r['method']+'.json')).write_text(json.dumps(d,indent=2))
        allstats[source]=stats
    (folder/'metrics.json').write_text(json.dumps(allstats,indent=2))
    return allstats
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('folder',nargs='?',default='evidence')
    print('set method gaps accepted wrong accuracy% coverage% review% abstain% exact released')
    run(ap.parse_args().folder)
