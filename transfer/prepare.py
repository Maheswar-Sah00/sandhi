"""Prepare label-free scan inputs. Source splits are never selected by label."""
import json,hashlib,io,sys,zipfile
from pathlib import Path
def sha(x):return hashlib.sha256(x).hexdigest()
def prepare(kind,folder,base):
 import pyarrow.parquet as pq,collections
 from PIL import Image
 folder.mkdir(exist_ok=False)
 groups=collections.defaultdict(list)
 paths=['longtrain2'] if kind=='fit' else ['long']
 for stem in paths:
  source=pq.ParquetFile(base/(stem+'.parquet'))
  counts=collections.Counter(source.read(columns=['stream_id'])[0].to_pylist())
  ordered=sorted(counts,key=lambda k:(counts[k],k))
  ids=ordered[:22] if kind=='fit' else ordered[:16] if kind=='holdout' else ordered[18:20]
  for b in source.iter_batches(batch_size=128,columns=['stream_id','position','image','label']):
   for r in b.to_pylist():
    if r['stream_id'] in ids:
     groups[r['stream_id']].append((r['position'],r['image']['bytes'],r['label']))
 rows=[];labels=[]
 for k in ids:
  for i,(pos,blob,y) in enumerate(sorted(groups[k]),1):
   buf=io.BytesIO();Image.open(io.BytesIO(blob)).convert('RGB').save(buf,'PNG')
   data=buf.getvalue();pid=sha(str((kind,k,pos)).encode())[:20]
   (folder/(pid+'.png')).write_bytes(data)
   rows.append(dict(page_id=pid,bundle_id=k,position=i,image=pid+'.png',sha256=sha(data)))
   assert y in (0,1)
   labels.append(dict(page_id=pid,start=bool(y),condition='archive',fields={}))
 for name,a in [('manifest',rows),('labels',labels)]:
  (folder/(name+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in a))
 print(kind,len(rows),flush=True)
if __name__=='__main__':
 base=Path(sys.argv[1]); dest=Path(sys.argv[2])
 for k in ('fit','unseen'):
  if not (base/k).exists():prepare(k,base/k,base)
 with zipfile.ZipFile(dest/'pages.zip','w',zipfile.ZIP_STORED) as z:
  for k in ('openpss','gst','sample','fit','official-dev','dev','bilingual-dev','unseen'):
   folder=base/k if k in ('openpss','gst','fit','official-dev','unseen') else Path('data')/k
   m=folder/'manifest.jsonl'
   z.write(m,k+'/manifest.jsonl')
   for r in map(json.loads,m.read_text().splitlines()):
    f=folder/r['image'];assert sha(f.read_bytes())==r['sha256']
    z.write(f,k+'/'+r['image'])
