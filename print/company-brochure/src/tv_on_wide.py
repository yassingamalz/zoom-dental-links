"""The flyer uses square crops of three rooms. Here the TV is switched on in the full 4:3 photos, so nothing is cut.
Office and clock room: the flyer's finished TV area is put back at its place in the wide photo (same pixels, shifted).
Blue-chair room: same picture, placed on the screen of the wide photo. Photo montage: the doctors have to approve it."""
import cv2, numpy as np, pathlib
R = pathlib.Path(__file__).resolve().parent
P = R.parent.parent/'flyer-a5'; A = P/'src/assets'; O = P/'photos-src'
rd = lambda p: cv2.imread(str(p))
def save(n, im): cv2.imwrite(str(R/f'assets/{n}.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 96])
for n, dx, (x0, y0, x1, y1) in (('office', 80, (622, 208, 812, 340)), ('equipment', 362, (14, 364, 220, 504))):
    w = rd(O/f'hx_{n}_original.jpg').astype(np.float32); t = rd(A/f'hx_{n}_tv_v35.jpg').astype(np.float32)
    m = np.zeros(t.shape[:2], np.float32); m[y0:y1, x0:x1] = 1; m = cv2.GaussianBlur(m, (0, 0), 2)[..., None]
    s = w[:, dx:dx+t.shape[1]]; w[:, dx:dx+t.shape[1]] = s*(1-m) + t*m
    save(f'hx_{n}_wide', w.clip(0, 255).astype(np.uint8))
w = rd(O/'hx_treatment_original.jpg'); t = rd(A/'hx_treatment_tv_v35.jpg')
q = np.float32([(565.3, 338), (667.6, 334.3), (668, 408), (565.8, 408.4)])           # screen in the square photo
k = 1.131; big = q*k + np.float32([189.3, 0]); h, W = w.shape[:2]
M = cv2.getPerspectiveTransform(q, big)
scr = cv2.warpPerspective(t, M, (W, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
a = np.zeros((h*4, W*4), np.uint8); cv2.fillConvexPoly(a, (big*4).round().astype(np.int32), 255, cv2.LINE_AA)
a = cv2.resize(a, (W, h), interpolation=cv2.INTER_AREA)[..., None]/255
save('hx_treatment_wide', (w*(1-a) + scr*a).clip(0, 255).astype(np.uint8))
