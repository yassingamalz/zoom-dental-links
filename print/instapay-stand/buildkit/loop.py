"""Closed-loop text correction: measure each line in the EXPORTED plain PDF raster
against the comp and correct size / tracking / position."""
import json, subprocess, sys, numpy as np
from PIL import Image
from items import I
sys.path.insert(0,'/root/.claude/skills/synced/8ada44bf-4956-4524-b1b1-7231a0b961c4_b155cc3d-5da6-49a9-9d96-9556703f66bd/zoom-design/scripts')
from export_print import render_pdfs
import importlib.util
spec=importlib.util.spec_from_file_location('fin','finish.py')
def export_plain():
    subprocess.run(['python3','build.py'],check=True,capture_output=True)
    render_pdfs({'plain':'stand_plain.html'},(148,210),3,5,'out')
    # same box normalisation as finish.py
    import pikepdf
    MM=72/25.4; pdf=pikepdf.open('out/_plain.pdf',allow_overwriting_input=True); pg=pdf.pages[0]
    top=float(pg.MediaBox[3]); Hh=210*MM; dy=Hh-top
    pg.contents_add(pdf.make_stream(b'q 1 0 0 1 0 %.4f cm'%dy),prepend=True); pg.contents_add(pdf.make_stream(b'Q'))
    pg.MediaBox=[0,0,148*MM,Hh]; pdf.save('out/_loop.pdf')
    subprocess.run(['pdftoppm','-png','-scale-to-x','1054','-scale-to-y','1492','-singlefile','out/_loop.pdf','v2_ref'],check=True)
A=np.asarray(Image.open('comp.png').convert('RGB')).astype(int)
def mask(a,white,bgc):
    return (a.min(-1)>170) if white else (np.abs(a-np.array(bgc)).sum(-1)>90)&(a.min(-1)<235)
def bb(a,w,white,bgc):
    x0,y0,x1,y1=w; m=mask(a[y0:y1,x0:x1],white,bgc); ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    return np.array([x0+xs[0],y0+ys[0],x0+xs[-1]+1,y0+ys[-1]+1],float)
items={i[0]:i for i in I}
for it_n in range(int(sys.argv[1]) if len(sys.argv)>1 else 2):
    export_plain()
    B=np.asarray(Image.open('v2_ref.png').convert('RGB')).astype(int)
    P=json.load(open('params.json')); S=json.load(open('svgtext.json'))
    worst=0
    for k,it in items.items():
        if k=='ipa_ref': continue
        _,t,fam,w,ital,(x0,y0,x1,y1),mode,al,lang,col=it
        white=col=='#FFFFFF'; win=(x0-6,y0-5,x1+7,y1+6)
        a=bb(A,win,white,[249,248,248]); b=bb(B,win,white,[255,255,255])
        wa,wb=a[2]-a[0],b[2]-b[0]
        p=S[k] if k in S else P[k]
        n=len(t)
        if k in S:
            p['size']*=wa/wb
        elif mode=='h' or k in ('easy','with'):
            p['ls']+=(wa-wb)/(n-1)*0.9
        else:
            p['size']*=1+(wa/wb-1)*0.9
        # position (re-centred next round after size change)
        dx={'l':a[0]-b[0],'r':a[2]-b[2],'c':(a[0]+a[2]-b[0]-b[2])/2}[al]
        dy=(a[1]+a[3]-b[1]-b[3])/2
        if k in S: p['x']+=dx; p['y']+=dy
        else: p['left']+=dx; p['top']+=dy
        worst=max(worst,abs(wa-wb),abs(dx),abs(dy))
    json.dump(P,open('params.json','w'),indent=1); json.dump(S,open('svgtext.json','w'),indent=1)
    print('round',it_n,'worst residual before correction',round(worst,2))
