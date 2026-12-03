import numpy as np, json
from PIL import Image
from items import I
def load(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(int); return a
A=load('comp.png'); B=load('r1054.png')
def ink(a,box,white):
    x0,y0,x1,y1=box
    w=a[y0:y1,x0:x1]
    m=(w.min(-1)>170) if white else (np.abs(w-np.array([249,248,248])).sum(-1)>90)&(w.min(-1)<235)
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    if not len(xs): return None
    return (x0+xs[0],y0+ys[0],x0+xs[-1],y0+ys[-1])
rows=[]
for it in I:
    k=it[0]; x0,y0,x1,y1=it[5]; white=it[9]=='#FFFFFF'
    win=(x0-6,y0-5,x1+7,y1+6)
    if k=='ipa_ref': continue
    a=ink(A,win,white); b=ink(B,win,white)
    if a and b:
        d=[b[i]-a[i] for i in range(4)]
        print(f"{k:9s} comp {a}  build {b}  d {d}  maxabs {max(map(abs,d))}")
