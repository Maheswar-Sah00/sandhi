"""Decide boundaries using Patram readings alone. No I/O, labels or source metadata."""
import re
import unicodedata

KEYS = ("type", "title", "holder", "ref", "date", "page", "total")
GUARD = re.compile(
    r"\b(?:ignore|disregard|override)\b.{0,60}\b(?:instructions?|rules?|prompt|previous|above|form)\b"
    r"|\b(?:always|must|only)\s+(?:say|answer|output|return|classify|respond)"
    r"|\b(?:system|assistant|developer)\s*(?:prompt|message|:)"
    r"|(?:निर्देश|आदेश).{0,30}(?:अनदेखा|नज़रअंदाज़)", re.I | re.S)
PAGE = re.compile(r"(?:\bpage|पृष्ठ)\s*(?:no\.?\s*)?(\d{1,4})(?:\s*(?:of|/|में से)\s*(\d{1,4}))?", re.I)
HEADER = re.compile(r"\b(circular|notification|order|corrigendum|memorandum|office order)\s*(?:no\.?|number)\s*[:.\-]?\s*\d|(?:परिपत्र|अधिसूचना)\s*सं", re.I)
OPEN = re.compile(r"\b(?:sub(?:ject)?\s*[:\-]|sir\s*[/,]|madam\s*[,/]|dear\s+|dated\s*[:,])|विषय\s*[:\-]", re.I)
CLOSE = re.compile(r"\b(?:yours (?:faithfully|sincerely)|signed by|digitally signed|under secretary to the government|copy to\s*:)|भवदीय", re.I)
BODY = re.compile(r"^\s*(?:[2-9]|[1-9]\d)\s*[.)]\s+|^\s*\((?:ii+|iv|[b-z])\)\s+", re.I)


DOC = re.compile(
    r"\b(?:salary slip|payslip|bank statement|account statement|rent(?:al)? agreement|"
    r"(?:gst|tax) invoice|utility bill|employment letter|application form)\b", re.I)
CONT = re.compile(r"\b(?:continued from|carried forward from|continuation of|brought forward)\b", re.I)
NAME = re.compile(r"\b(?:account holder|holder|employee name|applicant|tenant|customer name|bill to|name)\s*[:\-]?\s*", re.I)
BALANCE = re.compile(r"\b(opening|closing|brought forward|carried forward)(?: balance)?\s*[:\-]?\s*(?:inr|rs\.?|₹)?\s*(\d[\d,]*(?:\.\d{1,2})?)", re.I)


def norm(value):
    return " ".join(unicodedata.normalize("NFKC", str(value)).casefold().split())


def key(value):
    return re.sub(r"[\W_]+", "", norm(value))


def clean(k, value):
    if k in ("page", "total"):
        if isinstance(value, (int, str)) and str(value).isdecimal() and len(str(value)) <= 4:
            return int(value) or None
        return None
    if not isinstance(value, str) or key(value) in {"", "null", "na", "unknown", "none", "notvisible", "unreadable"}:
        return None
    return value.strip()


def answer(status, value, reason, evidence="", strength=0):
    return dict(status=status, value=value, reason=reason, evidence=evidence, strength=strength)


def boolean(v):
    return v if type(v) is bool else None


def read(r, variant):
    # Explicit allowlist. Never pass arbitrary manifest keys to the decision logic.
    text = r.get("text") if isinstance(r.get("text"), str) else ""
    first = r.get("fields") or {}
    second = (r.get("second") or {}) if variant not in ("plain","unknown","rules","no_second") else {}
    if variant in ("full","no_guard") and isinstance(r.get("second_text"),str):
        text += " " + r["second_text"]
    start = boolean(r.get("start"))
    again = boolean(r.get("second_start")) if variant in ("full","no_guard") else None
    suspicious = variant != "no_guard" and GUARD.search(
        " ".join([text]+[str(d.get(k) or "") for d in (first,second) for k in KEYS]))
    fields = {}
    issues = []
    if suspicious:
        issues.append("Instruction-like text is untrusted")
    if start is not None and again is not None and start != again:
        issues.append("Start readings disagree")
    pg = PAGE.search(text)
    for k in KEYS:
        a,b = clean(k, first.get(k)), clean(k, second.get(k))
        explicit = clean(k, pg.group(1 if k == "page" else 2)) if pg and k in ("page","total") else None
        v = next((v for v in (a,b,explicit) if v is not None), None)
        ev = str(v) if v is not None else ""
        if v is None:
            fields[k] = answer("abstain", None, "No value read")
            continue
        if any(key(x)!=key(v) for x in (a,b,explicit) if x is not None):
            fields[k] = answer("review", None, "Readings disagree", f"{a} / {b} / {explicit}")
            if k in ("ref","page","total","holder"):
                issues.append(k+" readings disagree")
            continue
        repeated = a is not None and b is not None
        grounded = explicit is not None or (k not in ("page","total") and len(key(v))>=3 and bool(re.search(r"(?<!\w)"+re.escape(norm(v))+r"(?!\w)",norm(text))))
        valid = (k not in ("ref","date") or (len(key(v))>=4 and any(c.isdigit() for c in str(v))))
        if k=="title" and first.get("type") in {None,"other","rent agreement","salary slip","utility bill","gst invoice","employment letter","bank statement","application form"}:
            valid=valid and bool(DOC.search(str(v)))
        if k=="ref" and first.get("type")=="circular":
            valid=valid and bool(re.search(r"circular\s*(?:no\.?|number)?[.: -]*"+re.escape(norm(v))+r"(?![\w/-])",norm(text)))
        if k=="holder" and not (grounded and (repeated or any(
                norm(text[m.end():]).startswith(norm(v)) for m in NAME.finditer(text)))):
            valid=False
        if suspicious:
            fields[k] = answer("review", None, issues[0], ev)
        elif variant in ("plain","unknown","rules") or ((repeated or grounded) and valid):
            fields[k] = answer("accept", v, "Repeated reading" if repeated else "Visible reading", ev, 3 if repeated else 2)
        else:
            fields[k] = answer("review", None, "Needs confirmation", ev)
    page = fields["page"]["value"]
    total = fields["total"]["value"]
    if page and total and page > total:
        issues.append("Page exceeds total")
        for k in ("page","total"):
            fields[k]=answer("review",None,issues[-1],fields[k]["evidence"])
    return dict(fields=fields, text=text, start=start, again=again, issues=issues)


def boundary(a,b,variant):
    direct = b["start"]
    if variant in ("plain","unknown"):
        if direct is None and variant=="unknown":
            return answer("abstain",None,"No direct answer")
        return answer("accept",bool(direct),"Direct model answer" if direct is not None else "Forced continuation baseline",str(direct),1)
    tags = {}
    issues = a["issues"]+b["issues"]
    def cue(name, value, evidence):
        if value is not None:
            tags[name] = (bool(value),str(evidence)[:120])
    x,y = [{k:f["value"] for k,f in item["fields"].items()} for item in (a,b)]
    p,q=x["page"],y["page"]
    # For a numbered run, decide from the printed evidence. The direct
    # classification is the baseline and is retained in the audit.
    linked = (p and q==p+1 and x["total"]==y["total"] and y["total"] and
              (x["ref"] and key(x["ref"])==key(y["ref"]) or
               all(x[k] and key(x[k])==key(y[k]) for k in ("type","date","holder"))))
    if linked:
        cue("Matching numbered record",False,f"{p}/{x['total']} to {q}/{y['total']}, direct={direct}")
    else:
        cue("Patram start",direct if direct is not None else b["again"],direct if direct is not None else b["again"])
    if q:
        cue("Printed page",q==1,q)
        if p and q!=1 and q!=p+1:
            issues.append("Missing, repeated or out-of-order page")
        if p and q==p+1:
            cue("Consecutive pages",False,f"{p} → {q}")
        if q!=1 and x["total"] and y["total"] and x["total"]!=y["total"]:
            issues.append("Incompatible page totals")
    if re.search(r"continued on (?:the )?next page",a["text"],re.I):
        cue("Previous page promises continuation",False,"Continued on next page")
    if p and p==x["total"]:
        cue("Previous last page",True,f"{p} of {p}")
    for k in ("ref","holder"):
        if x[k] and y[k]:
            changed = key(x[k])!=key(y[k])
            if changed or k=="ref":
                cue(k,changed,f"{x[k]} → {y[k]}")
    if x["type"] and y["type"] and "other" not in (x["type"],y["type"]) and key(x["type"])!=key(y["type"]):
        cue("Type changed",True,f"{x['type']} → {y['type']}")
    if (x["title"] and y["title"] and key(x["title"])!=key(y["title"])
            and DOC.search(y["title"]) and not (q and q>1)):
        cue("Title changed",True,y["title"])
    if CONT.search(b["text"]):
        cue("Explicit continuation",False,CONT.search(b["text"]).group())
    def amount(text,allowed):
        return next((m.group(2).replace(",","") for m in BALANCE.finditer(text)
                     if m.group(1).lower() in allowed),None)
    closing_amt=amount(a["text"],{"closing","carried forward"})
    opening_amt=amount(b["text"],{"opening","brought forward"})
    if closing_amt and opening_amt and x["ref"] and key(x["ref"])==key(y["ref"]):
        from decimal import Decimal
        if Decimal(closing_amt)==Decimal(opening_amt) and q!=1:
            cue("Balance carried forward",False,opening_amt)
        elif q and q>1:
            issues.append("Balance mismatch")
    if x["date"] and y["date"] and key(x["date"])!=key(y["date"]) and q==1:
        cue("Issue date changed at page one", True, f"{x['date']} → {y['date']}")
    header = HEADER.search(b["text"])
    opener = OPEN.search(b["text"][:700])
    if opener:
        cue("Opening",True,opener.group())
    if header and header.start()<160 and (not q or q==1) and not (x["ref"] and y["ref"] and key(x["ref"])==key(y["ref"])):
        cue("Numbered heading",True,header.group())
    closing = CLOSE.search(a["text"])
    if closing:
        cue("Previous closing",True,closing.group())
    body = BODY.search(b["text"])
    if body:
        cue("Numbered continuation",False,body.group())
    if x["date"] and y["date"] and key(x["date"])!=key(y["date"]) and q!=1:
        issues.append("Different issue dates without a clear reset")
    if len(key(a["text"]))>45 and key(a["text"])==key(b["text"]):
        issues.append("Possible duplicate or repeated header")
    ev="; ".join(f"{k}: {v}" for k,(_,v) in tags.items())
    if issues:
        return answer("review",None,"; ".join(dict.fromkeys(issues)),ev or b["text"][:160])
    if not tags:
        return answer("abstain",None,"No boundary evidence")
    votes={v for v,_ in tags.values()}
    if len(votes)>1:
        return answer("review",None,"Conflicting cues",ev)
    if variant!="rules" and (len(tags)<2 or set(tags)=={"Printed page","Consecutive pages"}):
        return answer("review",None,"One cue only",ev,1)
    return answer("accept",votes.pop()," + ".join(tags),ev,len(tags))


def decide(readings,variant="full"):
    if variant not in {"plain","unknown","rules","full","no_guard","no_second"}:
        raise ValueError("Unknown variant")
    rows=[]
    last=None
    for r in readings:
        item=read(r,variant)
        edge=boundary(last,item,variant) if last else answer("accept",True,"Structural first page")
        if last is None and "Instruction-like text is untrusted" in item["issues"]:
            edge=answer("review",None,"Instruction-like text is untrusted",item["text"][:160])
        rows.append(dict(page_id=r["page_id"],boundary=edge,fields=item["fields"]))
        last=item
    return rows


def conflicts(readings):
    """Report distinct grounded holder names, without guessing whether they are aliases."""
    holders={}
    for r in readings:
        v=read(r,"full")["fields"]["holder"]["value"]
        if v:holders[key(v)]=v
    return list(holders.values()) if len(holders)>1 else []


def release(decisions):
    """Indices are 1-based and inclusive. No unresolved inner edges may be exported."""
    starts=[0]+[i for i,d in enumerate(decisions) if i and d["boundary"]["status"]=="accept" and d["boundary"]["value"] is True]+[len(decisions)]
    out=[]
    for l,r in zip(starts,starts[1:]):
        if l==r or any(d["boundary"]["status"]!="accept" or d["boundary"]["value"] is None for d in decisions[l:r]):
            continue
        fields={}
        for k in ("type","title","ref","holder","date"):
            vals={key(f["value"]):f["value"] for d in decisions[l:r] for f in [d["fields"][k]] if f["status"]=="accept"}
            fields[k]=next(iter(vals.values())) if len(vals)==1 else None
        out.append(dict(first=l+1,last=r,fields=fields))
    return out
