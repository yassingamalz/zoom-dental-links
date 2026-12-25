"""One light for the whole album: neutral-warm white balance, same brightness, calm saturation, and the blue ceiling strips turned
to the warm white already seen in the approved flyer. Only light and colour change, never the room. Output: src/assets/g_*.jpg"""
import cv2, numpy as np, pathlib
R = pathlib.Path(__file__).resolve().parent; F = R.parent.parent/'flyer-a5'
SRC = [R/'assets', F/'src/assets', F/'photos-src']
def find(n):
    for d in SRC:
        for e in ('.jpg', '.png'):
            if (d/(n+e)).exists(): return d/(n+e)
    raise SystemExit('missing '+n)
#            name: (source, target warmth b*, target mean L, saturation)
P = {'reception': ('hx_reception_full', 9, 66, .95), 'lobby': ('hx_lobby_tv_on', 9, 72, .95), 'green': ('hx_treatment_green_dec6', 7, 74, .92),
     'yellow': ('hx_treatment_yellow_dec6', 7, 74, .92), 'exam': ('hx_treatment_wide', 8, 70, .95), 'clock': ('hx_equipment_wide', 8, 70, .95),
     'office1': ('hx_office_dec6', 7, 73, .92), 'office2': ('hx_office_wide', 9, 70, .95), 'sofa': ('hx_waiting', 13, 62, .92),
     'lounge': ('hx_waiting_tv_smile_dec24_original', 14, 54, .92), 'steril': ('hx_sterilisation_clean', 8, 71, .95), 'entrance': ('hx_entrance', None, None, 1)}
def grade(im, b, L, sat):
    f = im.astype(np.float32)/255
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); h, s, v = cv2.split(hsv)
    m = np.clip((h-205)/18, 0, 1)*np.clip((285-h)/18, 0, 1)                       # blue-violet light
    strong = m*np.clip((s-.10)/.25, 0, 1); hh = np.zeros_like(h)
    H, W = h.shape; yy = np.mgrid[0:H, 0:W][0]/H
    strong *= np.clip((.42-yy)/.12, 0, 1)*np.clip((s-.2)/.2, 0, 1) + .75*np.clip(1-(s-.2)/.2, 0, 1)   # strips only near the ceiling, spill everywhere
    strong = cv2.GaussianBlur(np.clip(strong, 0, 1), (0, 0), 1.2)[..., None]
    lum = v**.75 if True else v
    warm = np.dstack([lum*.80, lum*.93, lum*1.0])                                    # BGR warm white with the strip's own shading
    core = np.clip((s-.45)/.3, 0, 1)[..., None]
    spill = np.dstack([v*.93, v*.965, v*.985]); f = f*(1-strong) + (warm*core + spill*(1-core))*strong
    lab = cv2.cvtColor(np.clip(f, 0, 1), cv2.COLOR_BGR2LAB)
    if b is None: return (np.clip(f, 0, 1)*255).astype(np.uint8)
    l, A, Bc = cv2.split(lab); chroma = np.hypot(A, Bc)
    w = ((l > 45) & (chroma < 32)).astype(np.float32); w /= w.sum()                   # walls, floor, ceiling
    A += (1.5-(A*w).sum())*.85; Bc += (b-(Bc*w).sum())*.85
    c = np.clip((26-np.hypot(A, Bc))/10, 0, 1)*(l > 35)                               # lilac cast on white walls
    Bc += np.maximum(3-Bc, 0)*.8*c; A -= np.maximum(A-1.5, 0)*.7*c*(Bc < 8)
    A *= sat; Bc *= sat
    g = np.log(np.clip(L/100, .1, .95))/np.log(np.clip(l.mean()/100, .1, .95)); g = 1+(g-1)*.7
    x = (l/100)**g; x = x + .10*(x-.5)*x*(1-x)*4                                       # brightness, then a light S-curve
    x = np.where(x > .9, .9+(x-.9)*.8, x)                                             # keep whites printable
    return (np.clip(cv2.cvtColor(np.dstack([np.clip(x, 0, 1)*100, A, Bc]).astype(np.float32), cv2.COLOR_LAB2BGR), 0, 1)*255).astype(np.uint8)
def crisp(im, k=1.2):
    """enlarged for page-wide printing, edges only slightly firmer"""
    im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4)
    return cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 1.2), -.45, 0)
if __name__ == '__main__':
    for k, (n, *a) in P.items():
        cv2.imwrite(str(R/f'assets/g_{k}.jpg'), crisp(grade(cv2.imread(str(find(n))), *a) if a[0] else cv2.imread(str(find(n)))), [cv2.IMWRITE_JPEG_QUALITY, 93])
