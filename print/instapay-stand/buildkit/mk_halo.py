import numpy as np, cv2, json, sys
from PIL import Image
from trace import mask_to_path
LX,LY=float(sys.argv[1]),float(sys.argv[2]); MARGIN=4.2
a=np.asarray(Image.open('assets/ipn_mark.png').convert('RGB')).astype(int)
mask=cv2.morphologyEx(((255-a.min(-1))>40).astype('uint8'),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
S=82/284.0; SS=8; pad=10
mb=cv2.resize(mask*255,(int(round(82*SS)),int(round(139*S*SS))),interpolation=cv2.INTER_AREA)
W=mb.shape[1]+2*pad*SS; H=mb.shape[0]+2*pad*SS
cv=np.zeros((H,W),np.uint8); cv[pad*SS:pad*SS+mb.shape[0],pad*SS:pad*SS+mb.shape[1]]=mb
r=int(round(MARGIN*SS)); halo=cv2.dilate((cv>127).astype('uint8'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
ff=halo.copy(); m2=np.zeros((H+2,W+2),np.uint8); cv2.floodFill(ff,m2,(0,0),1); halo[ff==0]=1
small=cv2.resize(halo.astype(np.float32),(W//SS,H//SS),interpolation=cv2.INTER_AREA)
json.dump(dict(d=mask_to_path(small>0.5,LX-pad,LY-pad,scale=8,blur=0.6),margin=MARGIN,LX=LX,LY=LY),open('ipn_halo.json','w')); print('halo at',LX,LY)
