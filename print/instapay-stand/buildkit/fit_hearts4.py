import numpy as np, json
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize
exec(open('fit_hearts.py').read().split('# initial guess')[0])
def runs(f):
    o=[];s=None
    for i,v in enumerate(f):
        if v and s is None: s=i
        if not v and s is not None: o.append((s,i-1)); s=None
    if s is not None: o.append((s,len(f)-1))
    return o
meas={}
for k,(x0,y0,x1,y1) in WINS.items():
    t=TGT[k]; m=t>0.5
    xs=np.where(m.any(0))[0]; cx=x0+(xs[0]+xs[-1]+1)/2.0
    col=t[:,int(cx-x0)]
    r=runs(col>0.5); notch=y0+np.average(np.arange(r[0][0],r[0][1]+1),weights=col[r[0][0]:r[0][1]+1])+0.5
    tip=y0+np.average(np.arange(r[-1][0],r[-1][1]+1),weights=col[r[-1][0]:r[-1][1]+1])+0.5
    # outermost right: per row, rightmost run centre
    best=(0,0)
    for yy in range(m.shape[0]):
        rr=runs(m[yy]); 
        if rr:
            a,b=rr[-1]; c=x0+(a+b+1)/2
            if c>best[0]: best=(c,y0+yy+0.5)
    sk=skeletonize(m); ys,xs2=np.where(sk); P=np.c_[xs2+x0+0.5,ys+y0+0.5]
    # drop highlight skeleton (left lobe interior)
    keep=~((P[:,0]>cx-28)&(P[:,0]<cx-15)&(P[:,1]>321)&(P[:,1]<352)); P=P[keep]
    meas[k]=dict(cx=cx,notch=notch,tip=tip,px=best[0],py=best[1],skel=P)
    print(k,'cx',round(cx,2),'notch',round(notch,2),'tip',round(tip,2),'outer',round(best[0],2),round(best[1],2),'skel',len(P))
def curve(c,k):
    a1,b1,b2,c1,d1x,d1y,dpx,dpy=c; M=meas[k]; cx=M['cx']
    N=np.array([cx,M['notch']]); P=np.array([M['px']+dpx,M['py']+dpy]); T=np.array([cx,M['tip']])
    r1=bez(N,N+[a1,-b1],P+[0,-b2],P,120); r2=bez(P,P+[0,c1],T+[d1x,-d1y],T,120)
    right=np.vstack([r1,r2]); left=right[::-1]*[-1,1]+[2*cx,0]
    return np.vstack([right,left[1:]])
trees={k:cKDTree(meas[k]['skel']) for k in WINS}
def loss(c):
    L=0
    for k in WINS:
        C=curve(c,k); d1,_=trees[k].query(C); d2,_=cKDTree(C).query(meas[k]['skel'])
        L+=(d1**2).mean()+(d2**2).mean()
    return L
def kappa(p0,p1,p2,p3,t):
    d1=3*((1-t)**2*(p1-p0)+2*(1-t)*t*(p2-p1)+t**2*(p3-p2)); d2=6*((1-t)*(p2-2*p1+p0)+t*(p3-2*p2+p1))
    return (d1[0]*d2[1]-d1[1]*d2[0])/np.linalg.norm(d1)**3
def kpen(c):
    a1,b1,b2,c1,d1x,d1y,dpx,dpy=c; M=meas['L']; cx=M['cx']
    N=np.array([cx,M['notch']]); P=np.array([M['px']+dpx,M['py']+dpy]); T=np.array([cx,M['tip']])
    k1=kappa(N,N+[a1,-b1],P+[0,-b2],P,1.0); k2=kappa(P,P+[0,c1],T+[d1x,-d1y],T,0.0)
    return (k1-k2)**2
_loss=loss
loss=lambda c: _loss(c)+4000*kpen(c)+ (0 if min(c[2],c[3])>1 else 1e3)
c0=np.array([8,12,9,12,6,6])
best=None
for init in ([8,12,9,12,6,6,0,3],[14,16,10,14,8,8,0,5],[5,8,8,10,4,4,0,2],[18.6,20,3.7,13,36,33.7,0,0],[10,14,12,16,20,20,0,6]):
    r=minimize(loss,np.array(init,float),method='Nelder-Mead',options=dict(maxiter=8000,adaptive=True,xatol=1e-4,fatol=1e-6))
    if best is None or r.fun<best.fun: best=r
print('loss',best.fun,np.round(best.x,3),'kpen',kpen(best.x))
for k in WINS:
    C=curve(best.x,k); d1,_=trees[k].query(C); d2,_=cKDTree(C).query(meas[k]['skel'])
    print(k,'centreline deviation mean %.2f px, max %.2f px'%(np.r_[d1,d2].mean(),np.r_[d1,d2].max()))
old=json.load(open('hearts.json'))
for k in WINS: meas[k]['px']+=best.x[6]; meas[k]['py']+=best.x[7]
json.dump(dict(meas={k:{kk:float(v) for kk,v in meas[k].items() if kk!='skel'} for k in WINS},c=list(best.x[:6]),hl=old['hl'],offs=old['offs']),open('hearts2.json','w'),indent=1)
