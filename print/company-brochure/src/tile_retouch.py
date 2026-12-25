"""Removes the decorative "Kitchen Classe" lettering from the wall tiles in the sterilisation photo. Nothing else changes."""
import cv2, numpy as np, pathlib
R = pathlib.Path(__file__).resolve().parent
i = cv2.imread(str(R.parent.parent/'flyer-a5/src/assets/hx_sterilisation.jpg'))
g = cv2.cvtColor(i, cv2.COLOR_BGR2GRAY); m = np.zeros_like(g)
for x0, x1, y0, y1 in ((50,74,467,474),(74,103,467,488),(117,147,467,471),(673,780,468,491),(954,1063,469,492)):
    r = g[y0:y1, x0:x1]; m[y0:y1, x0:x1] = (r < np.percentile(r, 85) - 14) * 255
m = cv2.dilate(m, np.ones((3,3), np.uint8))
cv2.imwrite(str(R/'assets/hx_sterilisation_clean.jpg'), cv2.inpaint(i, m, 4, cv2.INPAINT_TELEA), [cv2.IMWRITE_JPEG_QUALITY, 95])
