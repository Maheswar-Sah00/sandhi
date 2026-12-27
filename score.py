import json,hashlib,re,sys
from pathlib import Path
from itertools import chain
from review import releasable,prioritize
def norm(v):
    s=re.sub(r'[^\w]','',str(v).casefold())
    return '' if s in ('none','null','unknown','na','unspecified','notvisible') else s
def signal(a,b,u,v):
    def attr(t):
        try:
            z=json.loads(t[t.index('{'):t.rindex('}')+1])
            return [norm(z.get(k)) for k in ('p','n','ref','lang','type','topic')]
        except Exception:return ['']*6
    p,n,i,l,t,s=attr(a);q,m,j,h,w,k=attr(b)
    def cmp(a,b):return (1 if a==b else -1) if a and b else 0
    seq=0
    if p.isdecimal() and q.isdecimal():seq=1 if int(q)==int(p)+1 else -1
    return dict(left={'SAME':0,'DIFFERENT':1}.get(u.strip().upper()),top={'NEXT':0,'NEW':1}.get(v.strip().upper()),ref=cmp(i,j),lang=cmp(l,h),kind=cmp(t,w),topic=cmp(s,k),seq=seq,reset=int(q=='1' or bool(p and p==n)),count=cmp(n,m))
def route(f):
    u,v=f['left'],f['top']
    if f['ref']==-1 and f['seq']!=1:return 1,4,'reference change'
    if f['ref']==1 and not f['reset']:return 0,4,'reference match'
    if f['seq']==1 and f['lang']!=-1:return 0,4,'consecutive pages'
    if f['seq']==-1 and f['ref']!=1:return 1,4,'discontinuous page numbers'
    if u is not None and u==v:return u,4,'pair agreement'
    if f['lang']==-1 and u==1:return 1,3,'language shift plus split vote'
    if f['topic']==-1 and u==1 and (f['kind']==-1 or f['reset']):return 1,3,'subject and format changed'
    if f['topic']==1 and f['lang']==1 and f['kind']==1 and v==0:return 0,3,'topic and format match'
    if u is not None:return u,2,'single side-by-side reading'
    if v is not None:return v,1,'only vertical reading'
    return None,0,'no reliable evidence'
def build(path,base):
    from sandhi import public_packets,stress_packets,fingerprint
    def get(k,h):
        f=Path(base)/str(k)/(hashlib.sha256(h.encode()).hexdigest()+'.json')
        return json.loads(f.read_text())
    out=[];seen=set();overlap=set()
    for sid,g,ps in chain(public_packets(path),stress_packets(path)):
        hashes=[fingerprint(im) for y,im in ps]
        if g=='dev':seen.update(hashes)
        if g=='heldout':overlap.update(seen.intersection(hashes))
        rows=[]
        for j,(a,b) in enumerate(zip(hashes,hashes[1:]),1):
            key=a+'_'+b;rows.append(dict(truth=ps[j][0],features=signal(get(3,a),get(3,b),get(1,key),get(2,key))))
        for row,(_,x),(_,y) in zip(rows,ps,ps[1:]):
            a=x.width/x.height;b=y.width/y.height;row['features']['aspect_change']=int(max(a/b,b/a)>1.05)
        out.append(dict(stream=sid,group=g,hashes=hashes,rows=rows))
    print('development/evaluation overlap',len(overlap))
    return out
def report(data):
    for group in ['dev','heldout','public','stress']:
        rows=[r for s in data if (s['group']==group or group=='public' and s['group'] in ('dev','heldout') or group=='stress' and s['group'] not in ('dev','heldout')) for r in s['rows']]
        if not rows:continue
        for mode in ['split','left','top','agreement',2,3,4]:
            accept=wrong=merge=abstain=0
            for r in rows:
                f=r['features'];a,z,_=route(f)
                if mode=='split':a=1
                if mode in ('left','top'):a=f[mode]
                if mode=='agreement':a=f['left'] if f['left']==f['top'] else None
                if a==None:abstain+=1;continue
                if type(mode)==int and z<mode:continue
                accept+=1;wrong+=int(a!=r['truth']);merge+=int(a==0 and r['truth']==1)
            print(group,mode,len(rows),accept,wrong,merge,abstain,round(100*(accept-wrong)/max(1,accept),2),round(100*accept/len(rows),2))
if __name__=='__main__':
    if len(sys.argv)>1:
        data=build(sys.argv[1],sys.argv[2]);Path(sys.argv[3]).write_text(json.dumps(data))
    else:data=json.loads(Path('sandhi-evidence.json').read_text())
    report(data)
