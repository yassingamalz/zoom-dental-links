"""v35: switch on the three dark TVs (photo montage). Pictures come from the clinic's own TV-on photos:
lounge smile -> office; yellow-chair-room smile -> blue-chair room and clock room (same TV)."""
import cv2, numpy as np, pathlib
A = pathlib.Path(__file__).resolve().parent / 'assets'
W, H = 1280, 720
R = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
rd = lambda n: cv2.imread(str(A / n))


def lift(img, q):
    return cv2.warpPerspective(img, cv2.getPerspectiveTransform(np.float32(q), R), (W, H), flags=cv2.INTER_CUBIC)


def yellow_quad(img):
    x0, y0, x1, y1 = 558, 218, 722, 345
    m = (img[y0:y1, x0:x1].max(2) > 95).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
    c = lab[(y1 - y0) // 2, (x1 - x0) // 2]
    pts = cv2.convexHull(np.argwhere(lab == c)[:, ::-1].astype(np.int32)).reshape(-1, 2)
    s, d = pts.sum(1), pts[:, 0] - pts[:, 1]
    q = [pts[s.argmin()], pts[d.argmax()], pts[s.argmax()], pts[d.argmin()]]
    return [(int(p[0]) + x0, int(p[1]) + y0) for p in q]


def put(name, out, pic, q, plant=False, gain=.95):
    b = rd(name); h, w = b.shape[:2]; k = 4
    M = cv2.getPerspectiveTransform(R, np.float32(q) * k)
    big = cv2.warpPerspective(pic, M, (w * k, h * k), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros((h * k, w * k), np.uint8); cv2.fillConvexPoly(m, (np.float32(q) * k).round().astype(np.int32), 255, cv2.LINE_AA)
    scr = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) * gain
    a = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    if plant:                                   # keep the palm leaves in front of the screen
        f = b.astype(np.float32); g = np.clip((f[..., 1] - 26) / 26, 0, 1) * (f[..., 1] > f[..., 0] + 5)
        g[:283] = 0; g[:, :712] = 0
        a *= 1 - g
    a = a[..., None]
    cv2.imwrite(str(A / out), (b * (1 - a) + scr * a).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])


lounge = lift(rd('hx_waiting_tv_v34.jpg'), [(407.5, 184.5), (659.5, 163.8), (660.8, 322.8), (414, 327)])
y = rd('hx_treatment_yellow_dec6.jpg'); yq = yellow_quad(y); print('yellow screen', yq)
smile = lift(y, yq)
put('hx_office.jpg', 'hx_office_tv_v35.jpg', lounge, [(635.4, 217.9), (804, 228.6), (794, 330.3), (629.3, 321.8)], plant=True)
put('hx_treatment.jpg', 'hx_treatment_tv_v35.jpg', smile, [(565.3, 338), (667.6, 334.3), (668, 408), (565.8, 408.4)])
put('hx_equipment.jpg', 'hx_equipment_tv_v35.jpg', smile, [(24.9, 373.6), (209.6, 378.6), (206.5, 493.2), (22.8, 487)])
