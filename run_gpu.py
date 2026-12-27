import json,sys
from pathlib import Path
from itertools import chain
from sandhi import public_packets,stress_packets,fingerprint,pair,Q1,Q2,Q3
from score import signal
from verify import infer,summarize
from weights import load,benchmark,MODEL,REV
def execute(n):
    import torch
    path=benchmark();read=load()
    folder=Path('sandhi-run');folder.mkdir(exist_ok=True)
    info=dict(model=MODEL,revision=REV,format='NF4',gpu=torch.cuda.get_device_name(),public_packets=n)
    (folder/'run.json').write_text(json.dumps(info))
    results=[]
    from itertools import islice
    for key,group,pages in chain(stress_packets(path),islice(public_packets(path),n)):
        images=[im for _,im in pages];hashes=[fingerprint(im) for im in images]
        dst=folder/(key+'.json')
        if dst.exists():
            s=json.loads(dst.read_text());assert s['hashes']==hashes
        else:
            reads=[read(im,Q3) for im in images]
            rows=[]
            for j,(a,b) in enumerate(zip(images,images[1:])):
                u=read(pair(a,b,False),Q1);v=read(pair(a,b,True),Q2)
                f=signal(reads[j],reads[j+1],u,v)
                x=a.width/a.height;y=b.width/b.height
                f['aspect_change']=int(max(x/y,y/x)>1.05)
                rows.append(dict(features=f,truth=pages[j+1][0]))
            s=dict(stream=key,group=group,hashes=hashes,rows=rows)
            dst.write_text(json.dumps(s))
        results.append(s)
        (folder/'decisions.json').write_text(json.dumps(results))
        print(key,len(results),'packets complete',flush=True)
    print(json.dumps(summarize(results),indent=2))
if __name__=='__main__':
    if len(sys.argv)>1 and not sys.argv[1].isdigit():
        from verify import live_scan
        from PIL import Image
        images=[]
        for name in sys.argv[1:]:
            if name.lower().endswith('.pdf'):
                import fitz
                with fitz.open(name) as doc:
                    for page in doc:
                        pix=page.get_pixmap(matrix=fitz.Matrix(1.3,1.3),alpha=False,colorspace=fitz.csRGB)
                        images.append(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
            else:images.append(Image.open(name).convert('RGB'))
        if len(images)<2:raise ValueError('At least two pages required')
        print(json.dumps(live_scan(images,load()),indent=2))
    else:execute(int(sys.argv[1]) if len(sys.argv)>1 else 24)
