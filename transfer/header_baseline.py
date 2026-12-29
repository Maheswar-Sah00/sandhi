"""Exploratory GST header control. Uses no Patram inference."""
from pathlib import Path
import sys
from PIL import Image
import numpy as np
from .fit import inputs,target
from reader import digest

def headers(base,name):
    d=Path("data",name)
    m,idx=inputs(d)
    images=[]
    for j in idx:
        f=base/name/m[j]["image"]
        if digest(f.read_bytes())!=m[j]["sha256"]:raise ValueError("Wrong page")
        with Image.open(f) as im:
            images.append(np.array(im.convert("L").resize((24,32)),dtype=float)[:8].ravel())
    return np.stack(images),d,m,idx

if __name__=="__main__":
    base=Path(sys.argv[1])
    x,*train=headers(base,"official-dev")
    z,*test=headers(base,"gst")
    distances=((z[:,None]-x[None])**2).sum(axis=2)
    p=target(*train)[distances.argmin(axis=1)]
    y=target(*test)
    print(int((p==y).sum()),len(y))
