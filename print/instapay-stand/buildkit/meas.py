import numpy as np, sys
from PIL import Image
a=np.asarray(Image.open('comp.png').convert('RGB')).astype(int)
bg=np.array([249,248,248])
ink=np.abs(a-bg).sum(-1)>90
white=(a.min(-1)>200)
def runs(f,off):
    o=[];s=None
    for i,v in enumerate(f):
        if v and s is None: s=i
        if not v and s is not None: o.append((off+s,off+i-1)); s=None
    if s is not None: o.append((off+s,off+len(f)-1))
    return o
def bbox(m,x0,y0,x1,y1):
    w=m[y0:y1,x0:x1]; ys=np.where(w.any(1))[0]; xs=np.where(w.any(0))[0]
    if not len(ys): return None
    return (x0+xs[0],y0+ys[0],x0+xs[-1],y0+ys[-1], xs[-1]-xs[0]+1, ys[-1]-ys[0]+1)
def rows(m,x0,y0,x1,y1): return runs(m[y0:y1,x0:x1].any(1),y0)
def cols(m,x0,y0,x1,y1): return runs(m[y0:y1,x0:x1].any(0),x0)
