"""OpenPSS LONG. Select complete streams by size without loading text."""
from pathlib import Path
import sys,json,collections,io
import pyarrow.parquet as pq
from PIL import Image
from build import H
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
pf=pq.ParquetFile(sys.argv[1])
sizes=collections.Counter(pf.read(columns=['stream_id'])['stream_id'].to_pylist())
ids=sorted(sizes,key=lambda k:(sizes[k],k))[16:18]
rows={k:[] for k in ids}
for batch in pf.iter_batches(batch_size=64,columns=['stream_id','position','image','label']):
 for r in batch.to_pylist():
  k=r['stream_id']
  if k in rows:rows[k].append((r['position'],r['image']['bytes'],r['label']))
m=[];ys=[]
for k in ids:
 for i,(pos,raw,label) in enumerate(sorted(rows[k]),1):
  assert label in [0,1]
  buf=io.BytesIO()
  Image.open(io.BytesIO(raw)).convert('RGB').save(buf,'PNG')
  blob=buf.getvalue()
  pid=H(str((k,pos)).encode())[:20]
  (out/(pid+'.png')).write_bytes(blob)
  m.append(dict(page_id=pid,bundle_id=str(k),position=i,image=pid+'.png',sha256=H(blob)))
  ys.append(dict(page_id=pid,start=bool(label),fields={},condition='archive_scan'))
for name,items in [('manifest',m),('labels',ys)]:
 (out/(name+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in items))
print(ids,len(m))
