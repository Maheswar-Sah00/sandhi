"""Audit-only packet guard for repeated page-one claims. No labels, file names or metadata."""
from engine import decide
def guarded(readings):
    predictions=decide(readings)
    claimed=sum((r.get("fields") or {}).get("page")==1 for r in readings)
    suspect=len(readings)>=5 and claimed/len(readings)>=.8
    if suspect:
        for d in predictions[1:]:
            b=d["boundary"]
            if b["status"]=="accept":
                d["boundary"]=dict(status="review",value=None,strength=0,
                   reason="Repeated page-one claims across the packet. Verify the original scans.",
                   evidence=f"{claimed}/{len(readings)} page-one claims. Original evidence: "+b["evidence"])
    for d,r in zip(predictions,readings,strict=True):protect_reference(d,r)
    return predictions
import re
from engine import norm
CIRC=re.compile(r'\bcircular\s*(?:no\.?|number)?[.: -]*([0-9]+/[0-9]+/[0-9]{4}(?:-[a-z]+)?)\b',re.I)
def protect_reference(d,r):
    """Require a circular label in the same reading. Never correct digits by inference."""
    ans=d['fields']['ref']
    if ans['status']!='accept':return
    views=[(r.get('fields') or {},r.get('text') or ''),(r.get('second') or {},r.get('second_text') or '')]
    if not any(v.get('type')=='circular' or CIRC.search(t) for v,t in views):return
    printed={norm(m.group(1)) for _,t in views for m in CIRC.finditer(t)}
    if printed!={norm(ans['value'])}:
        ans.update(status='review',value=None,strength=0,reason='Reference does not match a unique printed circular number')

