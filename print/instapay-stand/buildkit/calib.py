import json, numpy as np, statistics as st
from PIL import Image
from playwright.sync_api import sync_playwright
from common import fontface
from items import I
DPR=3
def probe(specs):
    """specs: list of (text,fam,w,ital,size,ls,lang). returns ink bbox (x0,y0,x1,y1) rel. to div origin, css px"""
    rows=[];y=20;pos=[]
    for (t,fam,w,it,s,ls,lang) in specs:
        d='rtl' if lang=='ar' else 'ltr'
        rows.append(f"<div style=\"position:absolute;left:60px;top:{y}px;font-family:'{fam}';font-weight:{w};font-style:{'italic' if it else 'normal'};font-size:{s}px;letter-spacing:{ls}px;direction:{d};white-space:nowrap;line-height:1\" lang='{lang}'>{t}</div>")
        pos.append((60,y,s)); y+=int(s*2.2)+20
    H=y+20
    html=f"<html><head><meta charset=utf-8><style>{fontface()} body{{margin:0;background:#fff;color:#000}}</style></head><body><div style='position:relative;width:1600px;height:{H}px'>{''.join(rows)}</div></body></html>"
    open('/tmp/_probe.html','w').write(html)
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':1600,'height':H},device_scale_factor=DPR)
        pg.goto('file:///tmp/_probe.html'); pg.wait_for_function("document.fonts.status=='loaded'"); pg.wait_for_timeout(2500)
        pg.screenshot(path='/tmp/_probe.png',full_page=True); b.close()
    a=np.asarray(Image.open('/tmp/_probe.png').convert('L')).astype(int)
    out=[]
    for (x,y,s) in pos:
        win=a[int(y*DPR):int((y+s*2.2)*DPR), :]<128
        ys=np.where(win.any(1))[0]; xs=np.where(win.any(0))[0]
        out.append(((xs[0])/DPR-x,(ys[0])/DPR+0,(xs[-1]+1)/DPR-x,(ys[-1]+1)/DPR))
    return out
items={i[0]:i for i in I}
# pass 1 at 100px
p1=probe([(i[1],i[2],i[3],i[4],100,0,i[8]) for i in I])
size={};ls={}
for i,b in zip(I,p1):
    k,_,_,_,_,(x0,y0,x1,y1),mode,_,_,_=i
    if mode=='w' or mode=='x': size[k]=100*(x1-x0)/(b[2]-b[0])
    if mode=='h': size[k]=100*(y1-y0+1)/(b[3]-b[1])
    ls[k]=0
# grouping
def setall(keys,v):
    for k in keys: size[k]=v
setall(['lb0','lb1','lb2'],st.median([size[k] for k in ['lb0','lb1','lb2']]))
import re
eh=[k for k in items if re.match(r'e\d',k)]; setall(eh,st.median([size[k] for k in eh]))
setall(['easy','with'],st.median([size['easy'],size['with']]))
print({k:round(v,2) for k,v in size.items()})
# tracking for h-mode
hk=[k for k in items if items[k][6]=='h']+['easy','with']
p2=probe([(items[k][1],items[k][2],items[k][3],items[k][4],size[k],0,items[k][8]) for k in hk])
for k,b in zip(hk,p2):
    tx0,_,tx1,_=items[k][5]; n=len(items[k][1])
    ls[k]=((tx1-tx0+1)-(b[2]-b[0]))/(n-1)
el=[k for k in hk if re.match(r'e\d',k)]; m=st.median([ls[k] for k in el])
print('ls',{k:round(ls[k],3) for k in hk})
# final pass
p3=probe([(items[k][1],items[k][2],items[k][3],items[k][4],size[k],ls[k],items[k][8]) for k in items])
res={}
for k,b in zip(items,p3):
    _,t,fam,w,it,(x0,y0,x1,y1),mode,al,lang,col=items[k]
    cy=(y0+y1+1)/2
    if al=='l': left=x0-b[0]
    elif al=='r': left=(x1+1)-b[2]
    else: left=(x0+x1+1)/2-(b[0]+b[2])/2
    top=cy-(b[1]+b[3])/2
    res[k]=dict(size=size[k],ls=ls[k],left=left,top=top,ink_w=b[2]-b[0],ink_h=b[3]-b[1],tw=x1-x0+1,th=y1-y0+1)
json.dump(res,open('params.json','w'),indent=1)
for k,v in res.items(): print(f"{k:9s} size {v['size']:6.2f} ls {v['ls']:5.2f}  w {v['ink_w']:6.1f}/{v['tw']}  h {v['ink_h']:5.1f}/{v['th']}")
