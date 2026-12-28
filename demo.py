from app.build import grouped,render
from pathlib import Path
from itertools import islice
import base64,zipfile
out=Path('docs')
g=list(islice(grouped('data/dev/manifest.jsonl','data/dev/readings.jsonl'),13))
bs=[g[i] for i in [0,3,1,4,9,12]]
(out/'index.html').write_text(render(bs,'Hosted Patram · cached development run'),encoding='utf8')
with zipfile.ZipFile(out/'scans.zip','w') as z:
 for n,b in enumerate(bs,1):
  for i,r in enumerate(b['readings'],1):
   z.writestr(f'packet-{n}/page-{i:02}.png',base64.b64decode(r['image']))

