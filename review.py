"""Prioritize a single question by the pages it could resolve in both outcomes."""
def releasable(edges):
    # +1 split, 0 continue, None unresolved. Index 0 is the first internal gap.
    cuts=[0]+[i for i,e in enumerate(edges,1) if e==1]+[len(edges)+1]
    return [(a+1,b) for a,b in zip(cuts,cuts[1:]) if None not in edges[a:b-1]]
def prioritize(edges):
    def count(x):return sum(b-a+1 for a,b in releasable(x))
    base=count(edges);result=[]
    for i,e in enumerate(edges):
        if e is not None:continue
        gains=[count(edges[:i]+[v]+edges[i+1:])-base for v in [0,1]]
        result.append(dict(before_page=i+2,join_gain=gains[0],split_gain=gains[1],minimum=min(gains)))
    return sorted(result,key=lambda r:(-r['minimum'],-r['split_gain']-r['join_gain'],r['before_page']))
if __name__=='__main__':
    import json,sys
    from pathlib import Path
    for f in Path(sys.argv[1]).glob('*-calibrated.json'):
        rows=json.loads(f.read_text());n=0;score=[0,0];wrong=[0,0]
        for s in rows:
            a=s['answers']
            edges=[int(r['answer']=='new') if r['status']=='accept' else None for r in a]
            assert [list(z) for z in releasable(edges)]==s['released_pages']
            order=prioritize(edges)
            if not order:continue
            n+=1;truth=set(releasable([int(r['expected']=='new') for r in a]))
            for j,i in enumerate([edges.index(None),order[0]['before_page']-2]):
                resolved=edges.copy();resolved[i]=int(a[i]['expected']=='new')
                extra=set(releasable(resolved))-set(releasable(edges))
                score[j]+=sum(b-a+1 for a,b in extra&truth)
                wrong[j]+=sum(b-a+1 for a,b in extra-truth)
        print(f,n,'one oracle answer per unresolved stream, [first, prioritized], extra exact pages',score,'extra wrongly grouped pages',wrong)
