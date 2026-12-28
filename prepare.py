"""Download OpenPSS LONG and extract the original pages in dataset order."""
from pathlib import Path
import requests,sys
from read import packets
def fetch(train=False):
 name='longtrain.parquet' if train else 'long.parquet'
 url='https://huggingface.co/datasets/nutrientdocs/openpss-mirror/resolve/main/LONG/'+('train-00000-of-00002.parquet' if train else 'test-00000-of-00001.parquet')
 if train==2:
  name='longtrain2.parquet';url=url.replace('train-00000','train-00001')
 if not Path(name).exists():
  with requests.get(url,stream=True,timeout=180) as r:
   r.raise_for_status()
   with open(name+'.part','wb') as f:
    for b in r.iter_content(1048576):f.write(b)
  Path(name+'.part').replace(name)
 return name
if __name__=='__main__':
 for i,(sid,ps) in enumerate(packets(fetch(),13)):
  folder=Path('records')/str(i);folder.mkdir(exist_ok=True,parents=True)
  for j,(_,im) in enumerate(ps):im.save(folder/f'{j+1:03}.png')
 if '--train' in sys.argv:fetch(True);fetch(2)
