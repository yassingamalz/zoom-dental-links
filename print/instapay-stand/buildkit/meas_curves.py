import numpy as np, json
teal,purp,orng=np.load('m2.npy')
H,W=teal.shape
def fit(xs,ys,deg):
    p=np.polyfit(xs,ys,deg); r=np.polyval(p,xs)-ys; return p,np.abs(r).max(),np.sqrt((r**2).mean())
out={}
# C(x)
xs=[];ys=[]
for x in range(W):
    if 420<=x<=640: continue
    yy=np.where(teal[950:1300,x])[0]
    if len(yy): xs.append(x); ys.append(950+yy[0])
xs=np.array(xs);ys=np.array(ys)
for d in (2,3,4,5):
    p,mx,rms=fit(xs,ys,d); print('C deg',d,mx,rms)
out['C']=list(fit(xs,ys,4)[0])
def edges(mask,xr,win,C):
    a=[];b=[];X=[]
    for x in xr:
        c=int(round(np.polyval(C,x))); col=mask[c-win:c+3,x]; yy=np.where(col)[0]
        if len(yy): X.append(x); a.append(c-win+yy[0]); b.append(c-win+yy[-1])
    return np.array(X),np.array(a),np.array(b)
C=np.array(out['C'])
X,a,b=edges(purp,range(0,400),70,C); print('Lpurp x',X.min(),X.max()); 
for d in (3,4): print('Pt',d,fit(X,a,d)[1:])
out['Lp']=dict(x0=int(X.min()),x1=int(X.max()),top=list(fit(X,a,4)[0]),bot=list(fit(X,b,4)[0]))
X,a,b=edges(orng,range(0,400),45,C); print('Lorng x',X.min(),X.max())
for d in (3,4): print('Ot',d,fit(X,a,d)[1:])
out['Lo']=dict(x0=int(X.min()),x1=int(X.max()),top=list(fit(X,a,4)[0]),bot=list(fit(X,b,4)[0]))
X,a,b=edges(orng,range(600,W),40,C); print('Rorng x',X.min(),X.max())
for d in (3,4): print('Ort',d,fit(X,a,d)[1:])
out['Ro']=dict(x0=int(X.min()),x1=int(X.max()),top=list(fit(X,a,4)[0]),bot=list(fit(X,b,4)[0]))
# right orange near x 560-640 thin tail check
for x in range(540,640,10):
    c=int(np.polyval(C,x)); print(x,c,np.where(orng[c-15:c+3,x])[0]+c-15)
# top-right teal edge by row
Y=[];T=[]
for y in range(0,150):
    xx=np.where(teal[y,850:])[0]
    if len(xx): Y.append(y);T.append(850+xx[0])
Y=np.array(Y);T=np.array(T)
for d in (2,3,4): print('TR',d,fit(Y,T,d)[1:])
out['TR']=dict(y1=int(Y.max()),f=list(fit(Y,T,3)[0]))
def redges(mask,yr,x0):
    Y=[];a=[];b=[]
    for y in yr:
        xx=np.where(mask[y,x0:])[0]
        if len(xx): Y.append(y);a.append(x0+xx[0]);b.append(x0+xx[-1])
    return np.array(Y),np.array(a),np.array(b)
Y,a,b=redges(purp,range(30,220),930); print('TRp y',Y.min(),Y.max())
for d in (3,4): print(fit(Y,a,d)[1:],fit(Y,b,d)[1:])
out['TRp']=dict(y0=int(Y.min()),y1=int(Y.max()),l=list(fit(Y,a,4)[0]),r=list(fit(Y,b,4)[0]))
Y,a,b=redges(orng,range(100,300),980); print('TRo y',Y.min(),Y.max())
for d in (3,4): print(fit(Y,a,d)[1:],fit(Y,b,d)[1:])
out['TRo']=dict(y0=int(Y.min()),y1=int(Y.max()),l=list(fit(Y,a,4)[0]),r=list(fit(Y,b,4)[0]))
json.dump(out,open('curves.json','w'))
