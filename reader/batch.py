"""Resumable hosted Patram run. Never read labels or send filenames."""
from . import PROMPT,SECOND_PROMPT,digest,parse,doubtful
from .host import api
from .__main__ import pages
import time,threading,getpass,sys,json,itertools
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

def run(src,dest,key,existing=None):
 gate=threading.Lock()
 tick=[0]
 def request(im,prompt):
  for i in range(4):
   with gate:
    time.sleep(max(0,tick[0]-time.monotonic()));tick[0]=time.monotonic()+.9
   try:
    t=time.monotonic();raw=api(key,im,prompt)
    return dict(raw=raw,prompt_hash=digest(prompt),seconds=round(time.monotonic()-t,3))
   except Exception:
    if i==3:raise
    time.sleep(5*(i+1))
 def load(p):
  return {r['page_id']:r for r in map(json.loads,p.read_text().splitlines())} if p and p.exists() else {}
 cache=load(existing)
 done=load(dest)
 def read(row):
  pid,sha,im=row
  item=cache.get(pid)
  if item:
   assert item['sha256']==sha and item['prompt_hash']==digest(PROMPT)
  else:
   d=request(im,PROMPT)
   item=dict(page_id=pid,sha256=sha,model='patram1.5-7B',revision='hosted-unspecified',confidence=None,second=None,**d,**parse(d['raw']))
  if doubtful(item):
   h=round(im.height*.4)
   d=request(im.crop((0,0,im.width,h)).resize((round(im.width*1.5),round(h*1.5)),Image.Resampling.LANCZOS),SECOND_PROMPT)
   s=parse(d['raw'])
   item.update(second=s['fields'],second_start=s['start'],second_text=s['text'],second_reading=d,seconds=round(item['seconds']+d['seconds'],4))
  return item
 todo=(row for row in pages(src) if row[0] not in done)
 with ThreadPoolExecutor(5) as pool,dest.open('a',encoding='utf8') as f:
  while batch:=list(itertools.islice(todo,10)):
   for item in pool.map(read,batch):
    f.write(json.dumps(item)+'\n');f.flush()
   print(f.tell(),flush=True)
if __name__=='__main__':
 key=getpass.getpass('Hosted credential: ')
 for job in sys.argv[1:]:run(*[Path(s) for s in job.split(',')][:2],key,*[Path(s) for s in job.split(',')][2:])
