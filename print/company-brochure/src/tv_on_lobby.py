"""Switch on the TV at the left edge of the lobby photo, as tv_on.py does for the flyer's three dark TVs.
Same picture as the waiting room TV. Photo montage: the doctors have to approve it."""
import cv2, numpy as np, pathlib
R = pathlib.Path(__file__).resolve().parent
F = R.parent.parent/'flyer-a5/src/assets'
W, H, k = 1280, 720, 4
full = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
src = cv2.imread(str(F/'hx_waiting_tv_v34.jpg'))
pic = cv2.warpPerspective(src, cv2.getPerspectiveTransform(np.float32([(407.5, 184.5), (659.5, 163.8), (660.8, 322.8), (414, 327)]), full), (W, H), flags=cv2.INTER_CUBIC)
b = cv2.imread(str(F/'hx_lobby_dec6.jpg')); h, w = b.shape[:2]
q = np.float32([(-90, 100), (30.4, 224), (32.6, 380), (-90, 363)])      # the screen; most of it is outside the photo
c = 60                                                                   # only this strip is touched
big = cv2.warpPerspective(pic, cv2.getPerspectiveTransform(full, q*k), (c*k, h*k), flags=cv2.INTER_AREA)
m = np.zeros((h*k, c*k), np.uint8); cv2.fillConvexPoly(m, (q*k).round().astype(np.int32), 255, cv2.LINE_AA)
s = cv2.resize(big, (c, h), interpolation=cv2.INTER_AREA)*.95; a = cv2.resize(m, (c, h), interpolation=cv2.INTER_AREA)[..., None]/255
b[:, :c] = (b[:, :c]*(1-a) + s*a).clip(0, 255).astype(np.uint8)
cv2.imwrite(str(R/'assets/hx_lobby_tv_on.jpg'), b, [cv2.IMWRITE_JPEG_QUALITY, 96])
