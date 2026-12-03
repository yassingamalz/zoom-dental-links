import numpy as np, cv2, json
from PIL import Image
from scipy.optimize import minimize
A=np.asarray(Image.open('comp.png').convert('RGB')).astype(float); L=A.mean(-1)/249.0
H,W=L.shape
def ell_mask(cx,cy,rx,ry,ss=2):
    yy,xx=np.mgrid[0:H*ss,0:W*ss]/ss
    return (((xx-cx)/rx)**2+((yy-cy)/ry)**2<=1).astype(np.float32)
def rr_mask(x0,y0,x1,y1,r):
    m=np.zeros((H,W),np.float32)
    cv2.rectangle(m,(int(x0+r),int(y0)),(int(x1-r),int(y1)),1,-1); cv2.rectangle(m,(int(x0),int(y0+r)),(int(x1),int(y1-r)),1,-1)
    for cx,cy in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)): cv2.circle(m,(int(cx),int(cy)),int(r),1,-1)
    return m
def fit(shape,region,win,p0):
    x0,y0,x1,y1=win; g=40; sub=lambda a:a[y0:y1,x0:x1]
    tgt=sub(L); reg=sub(region); S=shape[y0-g:y1+g,x0-g:x1+g].copy()
    def model(p):
        dx,dy,sig,o=p
        T=np.float32([[1,0,dx],[0,1,dy]]); M=cv2.warpAffine(S,T,(S.shape[1],S.shape[0]))
        b=cv2.GaussianBlur(M,(0,0),max(0.5,sig))[g:-g,g:-g]
        return 1-o*b
    f=lambda p: (((model(p)-tgt)*reg)**2).sum()
    best=None
    for dy in (2,4,6,8):
        r=minimize(f,[0,dy,p0[2],p0[3]],method='Nelder-Mead',options=dict(maxiter=600,xatol=0.05,fatol=1e-6))
        if best is None or r.fun<best.fun: best=r
    return best.x, best.fun
out={}
# phone disc
e=dict(cx=522.3,cy=430.3,rx=80.1,ry=86.5)
M=cv2.resize(ell_mask(**e),(W,H),interpolation=cv2.INTER_AREA)
yy,xx=np.mgrid[0:H,0:W]; rn=np.sqrt(((xx-e['cx'])/e['rx'])**2+((yy-e['cy'])/e['ry'])**2)
reg=((rn>1.03)&(rn<1.35)).astype(float)
reg[340:410,585:640]=0     # burst marks
p,_=fit(M,reg,(400,320,650,550),[0,6.4,7.8,0.32]); out['phone']=dict(ellipse=e,dx=p[0],dy=p[1],sigma=p[2],opacity=p[3]); print('phone',np.round(p,2))
# QR panel
M=rr_mask(331,578,716,974,47)
reg=np.zeros((H,W)); reg[560:995,312:736]=1; reg[578:975,331:717]=0
p,_=fit(M,reg,(300,550,750,1000),[0,4,7,0.12]); out['qr']=dict(dx=p[0],dy=p[1],sigma=p[2],opacity=p[3]); print('qr',np.round(p,2))
# wallet disc: only the part over white paper (above the band)
C=json.load(open('curves.json'))['C']
e2=dict(cx=526.2,cy=1215.0,rx=80.2,ry=81.3)
M=cv2.resize(ell_mask(**e2),(W,H),interpolation=cv2.INTER_AREA)
rn=np.sqrt(((xx-e2['cx'])/e2['rx'])**2+((yy-e2['cy'])/e2['ry'])**2)
band=yy>=np.polyval(C,xx)-3
reg=((rn>1.03)&(rn<1.35)&~band).astype(float); reg[1135:1190,410:470]=0
p,_=fit(M,reg,(420,1110,640,1260),[0,4,7,0.15]); out['wallet']=dict(ellipse=e2,dx=p[0],dy=p[1],sigma=p[2],opacity=p[3]); print('wallet',np.round(p,2))
json.dump(out,open('shadows.json','w'),indent=1)
