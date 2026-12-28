"""Read images with Patram only. Parsing never accesses labels or external OCR."""
import hashlib
import json
import re

from .prompts import PROMPT, SECOND_PROMPT

MODEL = "bharatgenai/Patram1.5-7B"
REV = "02bef1fe7f87ee19288aacca852a7314567e3d96"
FIELDS = ("type", "title", "holder", "ref", "date", "page", "total")
MAX_TOKENS = 224


def digest(content):
    if isinstance(content, str):
        content = content.encode("utf-8")
    return hashlib.sha256(content).hexdigest()


def clean(v):
    if not isinstance(v, str):
        return None
    v = v.strip()
    if v.casefold() in {"", "n/a", "none", "null", "unknown", "unclear", "not visible", "not present", "missing", "not applicable"}:
        return None
    return v


def parse(raw):
    """Normalize only explicit values. Malformed responses yield no usable fields."""
    s = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", raw.strip(), flags=re.I)
    try:
        obj = json.loads(s)
    except ValueError:
        obj = None
    valid = isinstance(obj, dict)
    if not valid:
        obj = {}
    values = obj.get("fields") if isinstance(obj.get("fields"), dict) else obj
    fields = {k: clean(values.get(k)) for k in FIELDS}
    if fields["type"]:
        fields["type"] = fields["type"].casefold()
    if fields["type"] not in {"salary slip", "bank statement", "rent agreement", "gst invoice", "utility bill", "employment letter", "application form", "circular", "notification", "instruction", "order", "other"}:
        fields["type"] = None
    for k in ("page", "total"):
        x = str(values.get(k)).strip()
        fields[k] = int(x) if re.fullmatch(r"[1-9][0-9]{0,5}", x) else None
    v = obj.get("start")
    start = {"true": True, "false": False}.get(str(v).strip().lower())
    return dict(text=clean(obj.get("text")) or "", start=start, fields=fields, parse_ok=valid)


def doubtful(result):
    f = result["fields"]
    return (result["start"] is None or (result["start"] and not (f["title"] and f["ref"]))
            or (not result["start"] and not f["page"])
            or (result.get("confidence") is not None and result["confidence"] < 0.85))
