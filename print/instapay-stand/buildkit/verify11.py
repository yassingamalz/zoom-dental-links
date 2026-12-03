import numpy as np, json
import sys
REFIMG=sys.argv[1] if len(sys.argv)>1 else 'v2_ref.png'
from PIL import Image
A=np.asarray(Image.open('comp.png').convert('RGB')).astype(int)
B=np.asarray(Image.open(REFIMG).convert('RGB')).astype(int)
H,W,_=A.shape
def masks(a,bgc):
    R,G,Bl=a[...,0],a[...,1],a[...,2]
    return dict(
      teal=(R<60)&(G>80)&(Bl>90)&(G-R>40),
      purp=(R>60)&(R<140)&(Bl>R)&(G<90)&(Bl-G>30),
      orng=(R>200)&(G>70)&(G<170)&(Bl<90),
      white=a.min(-1)>170,
      white2=a.min(-1)>120,
      black=a.max(-1)<90,
      ink=(np.abs(a-np.array(bgc)).sum(-1)>90)&(a.min(-1)<235))
MA=masks(A,[249,248,248]); MB=masks(B,[255,255,255])
def bbox(m,w):
    x0,y0,x1,y1=w; s=m[y0:y1,x0:x1]; ys=np.where(s.any(1))[0]; xs=np.where(s.any(0))[0]
    return None if not len(xs) else (x0+xs[0],y0+ys[0],x0+xs[-1],y0+ys[-1])
EL=[
 ('Logo disc','teal',(400,40,650,212)),('ZOOM','teal',(380,210,680,272)),('DENTAL CLINIC','teal',(380,276,680,300)),
 ('Dot grid','teal',(815,70,945,130)),('Heart left','purp',(80,300,175,390)),('Heart right','purp',(845,300,940,390)),
 ('Phone icon (teal)','teal',(455,365,565,500)),('Phone ring','purp',(505,398,575,466)),('Phone check','orng',(530,418,560,446)),
 ('Phone burst orange','orng',(588,358,610,384)),('Phone burst purple','purp',(598,372,630,404)),
 ('Divider left','purp',(80,572,210,588)),('Divider right','purp',(820,558,945,572)),
 ('Arrow left dashes','purp',(150,785,262,862)),('Arrow left head','orng',(250,835,285,866)),
 ('Arrow right dashes','purp',(775,785,890,862)),('Arrow right head','orng',(752,835,790,866)),
 ('QR frame','purp',(325,575,722,980)),('QR modules','black',(365,610,695,940)),('IPN mark (orange)','orng',(470,745,600,810)),
 ('IPA box','purp',(270,985,790,1120)),('User disc','purp',(290,1000,348,1056)),('Powered by','ink',(370,1068,495,1102)),
 ('InstaPay wordmark','purp',(498,1066,680,1100)),('Wallet card','purp',(470,1145,575,1200)),('Wallet badge','orng',(550,1218,592,1258)),
 ('Wallet body','teal',(468,1186,572,1262)),('Wallet burst orange','orng',(438,1140,458,1170)),('Wallet burst purple','purp',(415,1150,448,1186)),
 ('Footer icon shield','white',(172,1270,232,1338)),('Footer icon bolt','white',(392,1270,444,1338)),
 ('Footer icon phone','white',(610,1270,668,1338)),('Footer icon hand','white',(816,1274,886,1336)),
 ('Footer divider 1','white2',(300,1275,315,1450)),('Footer divider 2','white2',(520,1285,531,1450)),('Footer divider 3','white2',(736,1275,750,1450)),
]
rows=[]
for n,k,w in EL:
    a=bbox(MA[k],w); b=bbox(MB[k],w)
    if a is None or b is None: rows.append((n,a,b,None)); continue
    d=[int(b[i]-a[i]) for i in range(4)]; rows.append((n,a,b,d))
# text from numdiff (same method)
from items import I
for it in I:
    k=it[0]
    x0,y0,x1,y1=it[5]; w=(x0-6,y0-5,x1+7,y1+6); key='white' if it[9]=='#FFFFFF' else 'ink'
    if k in ('instapay','ar2'): key='ink'
    a=bbox(MA[key],w); b=bbox(MB[key],w); d=[int(b[i]-a[i]) for i in range(4)]
    rows.append(('Text: '+(it[1] if k!='ipa_ref' else 'omaraboelyazeed250@instapay'),a,b,d))
# curves
def colrun(m,x,y0,y1,first=True):
    ys=np.where(m[y0:y1,x])[0]; return None if not len(ys) else y0+(ys[0] if first else ys[-1])
def rowrun(m,y,x0,x1,first=True):
    xs=np.where(m[y,x0:x1])[0]; return None if not len(xs) else x0+(xs[0] if first else xs[-1])
curves={}
def cmp(name,fa,fb,rng):
    dd=[]
    for t in rng:
        a=fa(t); b=fb(t)
        if a is not None and b is not None: dd.append(b-a)
    dd=np.array(dd); curves[name]=(len(dd),float(np.abs(dd).mean()),int(np.abs(dd).max()),float(dd.mean()))
MA2=dict(MA); MB2=dict(MB)
for M in (MA2,MB2):
    M['purp_c']=M['purp'].copy(); M['purp_c'][985:1120,270:790]=False
    M['teal_c']=M['teal'].copy(); M['teal_c'][60:135,815:948]=False
xs=[x for x in range(0,W) if not 420<=x<=640]
cmp('Bottom band top edge',lambda x:colrun(MA2['teal'],x,950,1300),lambda x:colrun(MB2['teal'],x,950,1300),xs)
cmp('Left purple swoosh top',lambda x:colrun(MA2['purp_c'],x,930,1250),lambda x:colrun(MB2['purp_c'],x,930,1250),range(0,330))
cmp('Left orange swoosh top',lambda x:colrun(MA2['orng'],x,960,1250),lambda x:colrun(MB2['orng'],x,960,1250),range(0,340))
cmp('Right orange swoosh top',lambda x:colrun(MA2['orng'],x,1000,1230),lambda x:colrun(MB2['orng'],x,1000,1230),range(650,W))
cmp('Top-right teal edge',lambda y:rowrun(MA2['teal_c'],y,850,W),lambda y:rowrun(MB2['teal_c'],y,850,W),range(0,145))
cmp('TR purple stripe, inner edge',lambda y:rowrun(MA2['purp'],y,930,W),lambda y:rowrun(MB2['purp'],y,930,W),range(56,182))
cmp('TR purple stripe, outer edge',lambda y:rowrun(MA2['purp'],y,930,W,False),lambda y:rowrun(MB2['purp'],y,930,W,False),range(56,175))
cmp('TR orange stripe, inner edge',lambda y:rowrun(MA2['orng'],y,980,W),lambda y:rowrun(MB2['orng'],y,980,W),range(139,247))
cmp('TR orange stripe, outer edge',lambda y:rowrun(MA2['orng'],y,980,W,False),lambda y:rowrun(MB2['orng'],y,980,W,False),range(139,215))
# tooth watermark IoU
def tint(a,bgc):
    R,G,Bl=a[...,0],a[...,1],a[...,2]; d=np.abs(a-np.array(bgc)).sum(-1)
    return (d>6)&(d<60)&(G>=R+2)&(Bl>=R+2)
ta=tint(A,[249,248,248])[50:400,0:340]; tb=tint(B,[255,255,255])[50:400,0:340]
ta[255:330,85:170]=False; tb[255:330,85:170]=False
iou=(ta&tb).sum()/(ta|tb).sum()
json.dump(dict(rows=[(n,[int(v) for v in a] if a else None,[int(v) for v in b] if b else None,d) for n,a,b,d in rows],curves=curves,tooth_iou=float(iou)),open('verify11.json','w'),indent=1)
bad=0
for n,a,b,d in rows:
    m=max(map(abs,d)) if d else None
    flag='' if (m is not None and m<=2) else '  <--'
    if flag: bad+=1
    print(f'{n:34s} {m}{flag}  d={d}')
for k,v in curves.items(): print(f'{k:34s} n={v[0]} mean {v[1]:.2f} max {v[2]} bias {v[3]:+.2f}')
print('tooth IoU', round(iou,3), ' flagged', bad)
