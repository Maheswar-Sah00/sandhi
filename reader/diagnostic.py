from reader import *
from reader.host import api
from reader.__main__ import pages
import time,threading,getpass,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
key=getpass.getpass('Hosted credential: ')
src=Path(sys.argv[1]);dest=Path(sys.argv[2]);gate=threading.Lock();tick=[0]
def read(row):
 pid,sha,im=row
 for i in range(4):
  with gate:
   time.sleep(max(0,tick[0]-time.monotonic()));tick[0]=time.monotonic()+.85
  try:
   t=time.monotonic();raw=api(key,im,PROMPT);break
  except Exception:
   if i==3:raise
   time.sleep(5)
 return dict(page_id=pid,sha256=sha,model='patram1.5-7B',revision='hosted-unspecified',prompt_hash=digest(PROMPT),seconds=round(time.monotonic()-t,3),raw=raw,confidence=None,second=None,**parse(raw))
with ThreadPoolExecutor(5) as pool,dest.open('w',encoding='utf8') as f:
 for i,item in enumerate(pool.map(read,pages(src,int(sys.argv[3]))),1):
  f.write(json.dumps(item)+'\n');f.flush()
  print(i,item['parse_ok'],item['fields']['type'],flush=True)
