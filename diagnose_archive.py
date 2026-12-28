"""Post-score diagnostics only. Reads existing decisions, never changes them."""
import json,collections
from pathlib import Path
def diagnose():
 def rows(p):return list(map(json.loads,Path(p).read_text(encoding='utf8').splitlines()))
 r=rows('data/openpss/readings.jsonl')
 mistakes=rows('results/openpss/errors.jsonl')
 counts=collections.Counter(a['decision']['reason'] for a in mistakes if a['task']=='boundary')
 return dict(page_one=sum(a['fields']['page']==1 for a in r),pages=len(r),common_error_reasons=counts.most_common(5))
if __name__=='__main__':print(json.dumps(diagnose(),indent=2))
