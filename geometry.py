from PIL import Image
import numpy as np, json, io,sys
from pathlib import Path
def page(im):
    z=np.array(im.convert('L').resize((128,128)),float)/255
    a=np.maximum(0,1-z/max(.01,np.percentile(z,95)))
    ink=a>.18
    x,y=np.where(ink)
    stats=[im.width/im.height,a.mean(),a.std(),ink.mean(),np.abs(np.diff(a,axis=0)).mean(),np.abs(np.diff(a,axis=1)).mean()]
    for u in (x,y):
        stats.extend(np.percentile(u if len(u) else [0],[3,97])/128)
    return np.array(stats),[a.mean(0),a.mean(1),a[:24].mean(0),a[-20:].mean(0),a.reshape(16,8,16,8).mean((1,3)).flatten()]
def visual(p,q):
    x,a=p;y,b=q
    v=[*x,*y,*abs(x-y)]
    for u,w in zip(a,b):
        v.extend([abs(u-w).mean(),np.minimum(u,w).sum()/(np.maximum(u,w).sum()+1e-6),float(u@w)/(np.linalg.norm(u)*np.linalg.norm(w)+1e-6)])
    return [round(float(i),6) for i in v]

