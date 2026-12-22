"""v12b: CSS box-shadow -> plain RGBA PNG. Chromium exports box-shadow as a luminosity soft mask,
which the iOS/macOS preview draws as a grey box. An image with alpha has no such problem."""
import cv2, numpy as np, base64
S = 4  # px per ref px
def img(x, y, w, h, r, dy, blur, a):
    pad = blur * 2 + 2; W, H = int((w + 2*pad) * S), int((h + 2*pad) * S)
    m = np.zeros((H, W), np.uint8)
    x0, y0, x1, y1 = pad*S, pad*S, (pad+w)*S, (pad+h)*S
    if r is None: cv2.ellipse(m, (int((x0+x1)/2), int((y0+y1)/2)), (int(w*S/2), int(h*S/2)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    else:
        rr = int(r*S); cv2.rectangle(m, (int(x0+rr), int(y0)), (int(x1-rr), int(y1)), 255, -1); cv2.rectangle(m, (int(x0), int(y0+rr)), (int(x1), int(y1-rr)), 255, -1)
        for cx, cy in ((x0+rr, y0+rr), (x1-rr, y0+rr), (x0+rr, y1-rr), (x1-rr, y1-rr)): cv2.circle(m, (int(cx), int(cy)), rr, 255, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), blur / 2 * S)
    rgba = np.zeros((H, W, 4), np.uint8); rgba[..., 3] = (m.astype(float) * a).astype(np.uint8)
    ok, b = cv2.imencode('.png', rgba)
    return (f'<img src="data:image/png;base64,{base64.b64encode(b).decode()}" style="position:absolute;'
            f'left:{x-pad:.2f}px;top:{y-pad+dy:.2f}px;width:{w+2*pad:.2f}px;height:{h+2*pad:.2f}px">')
