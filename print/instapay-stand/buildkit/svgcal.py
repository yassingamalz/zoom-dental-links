import json, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from common import fontface
from items import I
items={i[0]:i for i in I}
P=json.load(open('params.json'))
DPR=3
def probe(k,size):
    _,t,fam,w,it,box,mode,al,lang,col=items[k]
    d='rtl' if lang=='ar' else 'ltr'
    html=f"""<html><head><meta charset=utf-8><style>{fontface()} body{{margin:0;background:#fff}}</style></head><body>
<svg width="1400" height="400" xmlns="http://www.w3.org/2000/svg"><text x="700" y="250" direction="{d}" font-family="{fam}" font-weight="{w}" font-style="{'italic' if it else 'normal'}" font-size="{size}" fill="#000">{t}</text></svg></body></html>"""
    open('/tmp/_sp.html','w').write(html)
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':1400,'height':400},device_scale_factor=DPR)
        pg.goto('file:///tmp/_sp.html'); pg.wait_for_function("document.fonts.status=='loaded'"); pg.wait_for_timeout(1500)
        pg.screenshot(path='/tmp/_sp.png'); b.close()
    a=np.asarray(Image.open('/tmp/_sp.png').convert('L'))<128
    ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]
    return xs[0]/DPR-700,ys[0]/DPR-250,(xs[-1]+1)/DPR-700,(ys[-1]+1)/DPR-250
out={}
for k in ('instapay','ar2'):
    _,t,fam,w,it,(x0,y0,x1,y1),mode,al,lang,col=items[k]
    b=probe(k,100); s=100*(x1-x0+1)/(b[2]-b[0]); b=probe(k,s)
    X=(x0-b[0]) if al=='l' else (x1+1-b[2]); Y=(y0+y1+1)/2-(b[1]+b[3])/2
    out[k]=dict(size=s,x=X,y=Y,ink=[X+b[0],Y+b[1],X+b[2],Y+b[3]])
    print(k,out[k])
json.dump(out,open('svgtext.json','w'))
