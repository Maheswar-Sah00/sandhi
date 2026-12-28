"""Discard a conflicting classifier vote only when a full printed counter is in the transcription."""
import copy
from engine import PAGE,decide,GUARD
from .guard import guarded,protect_reference
def checked(rows):
    old=guarded(rows)
    normalized=copy.deepcopy(rows)
    for r in normalized:
        refs={(int(m[1]),int(m[2])) for m in PAGE.finditer(r.get('text') or '') if m[2] and 1<=int(m[1])<=int(m[2])}
        if len(refs)!=1:continue
        p,n=next(iter(refs))
        f=r.get('fields') or {}
        if f.get('page') not in (None,p):continue
        # A counter is explicit in the original scan reading. Keep original field status unchanged.
        f['total']=n
        if r.get('start')==(p==1) and r.get('second_start')!=(p==1) and not (r.get('second') or {}).get('page'):
            r['second_start']=None
    candidate=guarded(normalized)
    for j,(a,b) in enumerate(zip(old,candidate)):
        reason=a['boundary']['reason']
        if not j or reason not in ('Start readings disagree','total readings disagree'):continue
        v=b['boundary']
        if v['status']!='accept':continue
        if any(GUARD.search((r.get('text') or '')+' '+(r.get('second_text') or '')) for r in rows[j-1:j+1]):continue
        if not any(k in v['reason'] for k in ['Previous last page','Consecutive pages','Type changed','Matching numbered record','ref','Title changed']):continue
        a['boundary']=dict(v,reason='Printed counter resolves '+reason+' / '+v['reason'])
    return old
