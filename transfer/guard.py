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
    return predictions
