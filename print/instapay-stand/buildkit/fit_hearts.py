import numpy as np, cv2, json
from PIL import Image
from scipy.optimize import minimize
A=np.asarray(Image.open('comp.png').convert('RGB')).astype(float)
PUR=np.array([0x5E,0x36,0x7C],float); BG=np.array([249,248,248],float)
def alpha(win):
    x0,y0,x1,y1=win; p=A[y0:y1,x0:x1]
    t=((p-BG)@(PUR-BG))/((PUR-BG)@(PUR-BG))         # projection onto bg->purple
    return np.clip(t,0,1)
WINS={'L':(85,305,170,385),'R':(852,305,937,385)}
TGT={k:alpha(w) for k,w in WINS.items()}
SS=8
def bez(p0,p1,p2,p3,n=60):
    t=np.linspace(0,1,n)[:,None]
    return (1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t**2*p2+t**3*p3
def heart_pts(q,cx,cy):
    yn,yt,hw,yp,a1,b1,b2,c1,d1x,d1y=q
    N=np.array([cx,cy+yn]); P=np.array([cx+hw,cy+yp]); T=np.array([cx,cy+yt])
    r1=bez(N,N+[a1,-b1],P+[0,-b2],P); r2=bez(P,P+[0,c1],T+[d1x,-d1y],T)
    right=np.vstack([r1,r2]); left=right[::-1]*[-1,1]+[2*cx,0]
    return np.vstack([right,left[1:]])
def render(pts,win,sw,closed=True):
    x0,y0,x1,y1=win; W,H=(x1-x0)*SS,(y1-y0)*SS
    img=np.zeros((H,W),np.uint8)
    P=((pts-[x0,y0])*SS).round().astype(np.int32)
    cv2.polylines(img,[P],closed,255,thickness=max(1,int(round(sw*SS))),lineType=cv2.LINE_AA)
    return cv2.resize(img.astype(np.float32)/255,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
# initial guess (heart centre-ish = midpoint of bbox top)
x0g={'L':126.5,'R':894.0}
def unpack(v):
    q=v[:10]; sw=v[10]; offs={'L':(v[11],v[12]),'R':(v[13],v[14])}; return q,sw,offs
v0=np.array([14,58,29,18,8,8,9,14,6,6, 3.4, 126.5,318, 894,318])
# highlight mask: exclude highlight region from heart fit (left lobe interior)
def hl_mask(k):
    m=np.ones_like(TGT[k]); x0,y0,_,_=WINS[k]; cx=x0g[k]
    xs=np.arange(m.shape[1])+x0; ys=np.arange(m.shape[0])+y0
    X,Y=np.meshgrid(xs,ys); m[(X>cx-27)&(X<cx-16)&(Y>322)&(Y<350)]=0; return m
MK={k:hl_mask(k) for k in WINS}
def loss(v):
    q,sw,offs=unpack(v); L=0
    for k,w in WINS.items():
        r=render(heart_pts(q,*offs[k]),w,sw); L+=(np.abs(r-TGT[k])*MK[k]).sum()
    return L
best=minimize(loss,v0,method='Nelder-Mead',options=dict(maxiter=6000,xatol=1e-3,fatol=1e-3,adaptive=True))
best=minimize(loss,best.x,method='Powell',options=dict(maxiter=20000))
q,sw,offs=unpack(best.x); print('loss',best.fun,'sw',sw,offs,np.round(q,2))
# highlight: cubic from H0 to H1 with one shared control offset, relative to heart centre
def hl_pts(h,cx,cy):
    x0,y0,x1,y1,kx=h; p0=np.array([cx+x0,cy+y0]); p3=np.array([cx+x1,cy+y1]); m=(p0+p3)/2+[kx,0]
    return bez(p0,m,m,p3,40)
def loss_h(h):
    L=0
    for k,w in WINS.items():
        r=render(hl_pts(h[:5],*offs[k]),w,h[5],closed=False)
        heart=render(heart_pts(q,*offs[k]),w,sw)
        L+=np.abs(np.maximum(r,heart)-TGT[k]).sum()
    return L
h0=np.array([-23,10,-22,24,-1.5,3.2])
bh=minimize(loss_h,h0,method='Nelder-Mead',options=dict(maxiter=4000,adaptive=True))
print('hl',bh.fun,np.round(bh.x,2))
json.dump(dict(q=list(q),sw=sw,offs={k:list(v) for k,v in offs.items()},hl=list(bh.x)),open('hearts.json','w'))
# report IoU per heart
for k,w in WINS.items():
    r=np.maximum(render(heart_pts(q,*offs[k]),w,sw),render(hl_pts(bh.x[:5],*offs[k]),w,bh.x[5],False))
    a=TGT[k]>0.5; b=r>0.5; print(k,'IoU',round((a&b).sum()/(a|b).sum(),3))
