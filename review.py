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
