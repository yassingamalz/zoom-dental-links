import numpy as np, potrace, cv2
def mask_to_path(mask, x0, y0, scale=4, blur=1.2, turd=8, alpha=1.0, thr=0.5):
    """mask: bool array (window). Returns SVG path d in reference px."""
    m=mask.astype(np.float32)
    m=np.pad(m,2)
    big=cv2.resize(m,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
    if blur: big=cv2.GaussianBlur(big,(0,0),blur*scale)
    bm=potrace.Bitmap(~(big>thr))
    pl=bm.trace(turdsize=turd*scale*scale//4, alphamax=alpha, opticurve=True, opttolerance=0.2)
    def P(p): return f"{x0-2+p.x/scale:.2f},{y0-2+p.y/scale:.2f}"
    d=[]
    for c in pl:
        d.append('M'+P(c.start_point))
        for s in c.segments:
            if s.is_corner: d.append('L'+P(s.c)+'L'+P(s.end_point))
            else: d.append('C'+P(s.c1)+' '+P(s.c2)+' '+P(s.end_point))
        d.append('Z')
    return ''.join(d)
