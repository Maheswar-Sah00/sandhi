from pathlib import Path
import requests,fitz,hashlib,json,concurrent.futures as cf,sys
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from build import H
root='https://gstcouncil.gov.in'
def listing(i):
 b=BeautifulSoup(requests.get(root+'/cgst-circulars?page='+str(i),timeout=25).content,'html.parser')
 return [(urljoin(root,a['href']),a.find_parent('tr').select('td')[1].get_text(strip=True)) for a in b.select('table a[href$=".pdf"]') if 'corr' not in a['href'].lower()]
def download(item):
 u,ref=item
 try:
  r=requests.get(u,timeout=30)
  if r.content.startswith(b'%PDF'):return u,ref,r.content
 except requests.RequestException:pass
if __name__=='__main__':
 out=Path(sys.argv[1]);out.mkdir(exist_ok=False,parents=True)
 with cf.ThreadPoolExecutor(4) as pool:
  docs=[r for r in pool.map(download,[q for i in ([3,4,5] if len(sys.argv)>2 else [1,2]) for q in listing(i)]) if r]
 m=[];ls=[];sources=[]
 seen=set()
 if len(sys.argv)>2:
  seen={json.loads(x)['sha256'] for x in Path(sys.argv[2]).read_text().splitlines()}
 unique={H(d[2]):d for d in docs if H(d[2]) not in seen}
 for i,(url,ref,blob) in enumerate(list(unique.values())[:24]):
  d=fitz.open(stream=blob,filetype='pdf')
  if i%3==0:bid=H(('gst'+str(i)).encode())[:16];pos=0
  sources.append(dict(url=url,ref=ref,sha256=H(blob),pages=len(d)))
  for j,page in enumerate(d):
   pos+=1;data=page.get_pixmap(dpi=150,alpha=False).tobytes('png')
   pid=H(data+str((i,j)).encode())[:20];(out/(pid+'.png')).write_bytes(data)
   m.append(dict(page_id=pid,bundle_id=bid,position=pos,image=pid+'.png',sha256=H(data)))
   ls.append(dict(page_id=pid,condition='published_circular',start=j==0,fields=dict(type='circular',ref=ref) if j==0 else {}))
 for name,rows in [('manifest',m),('labels',ls),('sources',sources)]:
  (out/(name+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in rows))
 print(len(docs),len(m))
