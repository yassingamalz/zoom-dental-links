"""Zoom Dental - InstaPay payment stand, A5 148x210. Built in comp reference px (1054x1492)."""
import v11, shadow
import json, base64, numpy as np, segno, sys
from common import fontface
from items import I, TEAL, PURP, ORNG, BLK, WHITE

W, H = 1054, 1492
TRIM = (148.0, 210.0)
KX, KY = TRIM[0] / W, TRIM[1] / H
QR_PAYLOAD = open('real/payload.txt').read()   # decoded from the InstaPay app QR, byte-exact
IPA_TEXT = "omaraboelyazeed250@instapay"
TINT = '#EAF1F2'          # tooth watermark (comp: 236,241,241 on 249 grey)

P = json.load(open('params.json'))
TR = json.load(open('traced.json'))
items = {i[0]: i for i in I}


def b64(p):
    return base64.b64encode(open(p, 'rb').read()).decode()


# ---------------------------------------------------------------- curve fits
class Ext:
    """Polynomial edge, valid on [lo, hi] (measured data); continued along its
    end tangent outside that range, so curves run cleanly into the bleed."""
    def __init__(self, p, lo, hi):
        self.p, self.lo, self.hi = np.asarray(p, float), float(lo), float(hi)
        self.d = np.polyder(self.p)

    def __call__(self, t):
        t = np.asarray(t, float)
        v = np.polyval(self.p, np.clip(t, self.lo, self.hi))
        v = np.where(t < self.lo, np.polyval(self.p, self.lo) + np.polyval(self.d, self.lo) * (t - self.lo), v)
        v = np.where(t > self.hi, np.polyval(self.p, self.hi) + np.polyval(self.d, self.hi) * (t - self.hi), v)
        return v


class SplExt:
    """Smoothing spline through the measured edge; end tangent outside the data."""
    def __init__(self, sp, lo, hi):
        self.sp, self.lo, self.hi = sp, float(lo), float(hi)
        self.d = sp.derivative()

    def __call__(self, t):
        t = np.asarray(t, float)
        v = self.sp(np.clip(t, self.lo, self.hi))
        v = np.where(t < self.lo, self.sp(self.lo) + self.d(self.lo) * (t - self.lo), v)
        v = np.where(t > self.hi, self.sp(self.hi) + self.d(self.hi) * (t - self.hi), v)
        return v


def fits():
    teal, purp, orng = np.load('m2.npy')
    cj = json.load(open('curves.json'))
    f = {'C': Ext(cj['C'], 0, W - 1)}
    for k in ('Lp', 'Lo', 'Ro'):
        f[k] = dict(x0=cj[k]['x0'], x1=cj[k]['x1'], top=Ext(cj[k]['top'], cj[k]['x0'], cj[k]['x1']))

    from scipy.interpolate import UnivariateSpline

    def spl(t, v, rms=0.45):
        t = np.asarray(t, float); v = np.asarray(v, float)
        o = np.argsort(t); t, v = t[o], v[o]
        sp = UnivariateSpline(t, v, k=3, s=len(t) * rms ** 2)
        return SplExt(sp, t.min(), t.max())

    C = f['C']
    for k, (mask, win, xr) in {'Lp': (purp, 110, range(0, 400)), 'Lo': (orng, 45, range(0, 400)),
                               'Ro': (orng, 40, range(600, W))}.items():
        X, Ytop = [], []
        for x in xr:
            c = int(round(float(C(x)))); col = mask[c - win:c + 3, x]; yy = np.where(col)[0]
            if len(yy): X.append(x); Ytop.append(c - win + yy[0])
        f[k] = dict(x0=min(X), x1=max(X), top=spl(X, Ytop))

    def redges(mask, yr, x0):
        Y, a, b = [], [], []
        for y in yr:
            xx = np.where(mask[y, x0:])[0]
            if len(xx):
                Y.append(y); a.append(x0 + xx[0]); b.append(x0 + xx[-1])
        return np.array(Y), np.array(a), np.array(b)
    # top-right teal edge x = T(y), rows where the edge is inside the sheet
    Y, a, _ = redges(teal, range(0, 200), 850)
    ok = a < W - 2
    f['TR'] = spl(Y[ok], a[ok])
    for k, (mask, yr, x0) in {'TRp': (purp, range(30, 220), 930),
                              'TRo': (orng, range(100, 300), 980)}.items():
        Y, a, b = redges(mask, yr, x0)
        okl, okr = a < W - 2, b < W - 2
        f[k] = dict(y0=int(Y.min()), l=spl(Y[okl], a[okl]), r=spl(Y[okr], b[okr]))
    return f


F = fits()


def pts(seq):
    return ' '.join(f'{x:.2f},{y:.2f}' for x, y in seq)


def shapes_svg(bx, by):
    x_lo, x_hi = -bx - 2, W + bx + 2
    y_lo, y_hi = -by - 2, H + by + 2
    o = []
    # tooth watermark (traced from comp)
    o.append(f'<path d="{TR["tooth"]}" fill="{TINT}"/>')
    o.append('<g transform="translate(-31,0)">')
    # top-right teal corner: x = T(y), continued into the bleed
    T = F['TR']; ys = np.arange(y_lo, 600, 0.25); tx = T(ys)
    end = int(np.argmax(tx >= x_hi))
    seq = [(min(x, x_hi), y) for x, y in zip(tx[:end + 1], ys[:end + 1])] + [(x_hi, y_lo)]
    o.append(f'<polygon points="{pts(seq)}" fill="{TEAL}"/>')
    # top-right stripes (param by y), both edges run out through the bleed edge
    for k, col in (('TRp', PURP), ('TRo', ORNG)):
        d = F[k]; ys = np.arange(d['y0'], 700, 0.25)
        lx, rx = d['l'](ys), d['r'](ys)
        el, er = int(np.argmax(lx >= x_hi)), int(np.argmax(rx >= x_hi))
        left = [(x, y) for x, y in zip(lx[:el + 1], ys[:el + 1])]
        right = [(x, y) for x, y in zip(rx[:er + 1], ys[:er + 1])][::-1]
        seq = [(min(x, x_hi), y) for x, y in left] + [(min(x, x_hi), y) for x, y in right]
        o.append(f'<polygon points="{pts(seq)}" fill="{col}"/>')
    # dot grid
    for cx in (828.5, 849, 869.5, 890.5, 911, 932.5):
        for cy in (79.5, 100, 120.5):
            o.append(f'<circle cx="{cx}" cy="{cy}" r="2.7" fill="{TEAL}"/>')
    o.append('</g>')
    # bottom stripes + band
    y_hi += 60
    o.append(f'<g transform="translate(0,{-v11.UP})">')
    C = F['C']
    for k, col in (('Lp', PURP), ('Lo', ORNG)):
        d = F[k]; xs = np.arange(x_lo, d['x1'] + 30, 0.5)
        top = d['top'](xs); c = C(xs)
        keep = top < c
        # cut at first crossing after the tip
        idx = np.where(~keep & (xs > 100))[0]
        stop = idx[0] if len(idx) else len(xs)
        xs = xs[:stop]
        seq = list(zip(xs, d['top'](xs))) + [(x, y + 3) for x, y in zip(xs[::-1], C(xs[::-1]))]
        o.append(f'<polygon points="{pts(seq)}" fill="{col}"/>')
    d = F['Ro']; xs = np.arange(x_hi, 400, -0.5)
    top = d['top'](xs); c = C(xs)
    idx = np.where((top >= c) & (xs < 900))[0]
    stop = idx[0] if len(idx) else len(xs)
    xs = xs[:stop]
    seq = list(zip(xs, d['top'](xs))) + [(x, y + 3) for x, y in zip(xs[::-1], C(xs[::-1]))]
    o.append(f'<polygon points="{pts(seq)}" fill="{ORNG}"/>')
    xs = np.arange(x_lo, x_hi + 0.5, 1.0)
    seq = list(zip(xs, C(xs))) + [(x_hi, y_hi), (x_lo, y_hi)]
    o.append(f'<polygon points="{pts(seq)}" fill="{TEAL}"/></g>')
    # hearts (traced)
    o.extend(hearts_svg())
    # logo (official brand vector, from the review stand source)
    logo = open('logo_group.svg').read()
    s = 153.5 / 3409
    logo = logo.replace('<g transform="translate(438.550,82.740) scale(0.044412)">',
                        f'<g transform="translate({527.0 - 1704.5 * s:.3f},{127.5 - 1704.5 * s:.3f}) scale({s:.6f})">')
    o.append(logo)
    # dividers
    o.append(f'<rect x="88" y="578.5" width="110" height="3" fill="{PURP}"/>')
    o.append(f'<rect x="830" y="564" width="105" height="2.6" fill="{PURP}"/>')
    AY = 93.0
    # dashed arrows: quadratic curve measured off the comp, dashes run into the head
    def qlen(p0, p1, p2, n=400):
        t = np.linspace(0, 1, n)[:, None]
        q = (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)
        return float(np.sqrt((np.diff(q, axis=0) ** 2).sum(1)).sum())
    for p0, p1, p2 in (((163, 797+AY), (185, 851+AY), (257.5, 851+AY)), ((874, 797+AY), (852, 851+AY), (777.5, 851.5+AY))):
        L = qlen(p0, p1, p2); dash = 6.5; n = round((L + 5) / (dash + 5)); gap = (L - n * dash) / (n - 1)
        o.append(f'<path d="M{p0[0]},{p0[1]} Q{p1[0]},{p1[1]} {p2[0]},{p2[1]}" fill="none" stroke="{PURP}" '
                 f'stroke-width="2.1" stroke-dasharray="{dash} {gap:.3f}" stroke-linecap="butt"/>')
    for m in (False, True):
        fx = (lambda x: 1038 - x) if m else (lambda x: x)
        head = [(256, 841), (279, 846.5), (262, 859.5), (264.5, 848.5)]
        o.append(f'<polygon points="{pts([(fx(x), y + AY) for x, y in head])}" fill="{ORNG}" '
                 f'stroke="{ORNG}" stroke-width="0.8" stroke-linejoin="round"/>')
    return '\n'.join(o)


def hearts_svg():
    """Outline hearts: one smooth cubic path. Notch, tip and widest points measured on the
    comp; curve handles fitted to the comp's centreline (mean deviation 0.5 px)."""
    h = json.load(open('hearts2.json'))
    a1, b1, b2, c1, d1x, d1y = h['c']
    sw = 2.8                               # comp ink width 2.7-2.9 px; 3.0 gave +8% ink
    f = lambda p: f'{p[0]:.2f},{p[1]:.2f}'
    o = []
    for k in ('L', 'R'):
        M = h['meas'][k]; cx = M['cx']
        N = (cx, M['notch']); P = (M['px'], M['py']); Q = (2 * cx - M['px'], M['py']); T = (cx, M['tip'])
        d = (f'M{f(N)} C{f((N[0] + a1, N[1] - b1))} {f((P[0], P[1] - b2))} {f(P)} '
             f'C{f((P[0], P[1] + c1))} {f((T[0] + d1x, T[1] - d1y))} {f(T)} '
             f'C{f((T[0] - d1x, T[1] - d1y))} {f((Q[0], Q[1] + c1))} {f(Q)} '
             f'C{f((Q[0], Q[1] - b2))} {f((N[0] - a1, N[1] - b1))} {f(N)} Z')
        o.append(f'<path d="{d}" fill="#FFFFFF" stroke="{PURP}" stroke-width="{sw}" stroke-linejoin="miter" stroke-miterlimit="4"/>')
        ox, oy = h['offs'][k]
        x0, y0, x1, y1, kx, hsw = h['hl']
        p0 = (ox + x0, oy + y0); p3 = (ox + x1, oy + y1); m = ((p0[0] + p3[0]) / 2 + kx, (p0[1] + p3[1]) / 2)
        o.append(f'<path d="M{f(p0)} C{f(m)} {f(m)} {f(p3)}" fill="none" stroke="{PURP}" '
                 f'stroke-width="{hsw / 0.92:.2f}" stroke-linecap="round"/>')
    return o


def burst_lines(which):
    """Burst marks measured off the comp (PCA per stroke: cap centres + thickness)."""
    col = {'orng': ORNG, 'purp': PURP}
    o = []
    for b in json.load(open('bursts.json'))[which]:
        (x1, y1), (x2, y2) = b['p0'], b['p1']
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col[b["col"]]}" '
                 f'stroke-width="{b["w"] + 0.8:.2f}" stroke-linecap="round"/>')
    return o


def phone_svg():
    o = []
    # speed lines
    for x0, y in ((476, 410.2), (463.5, 425), (474, 439.6)):
        o.append(f'<line x1="{x0}" y1="{y}" x2="489" y2="{y}" stroke="{TEAL}" stroke-width="3.4" stroke-linecap="round"/>')
    # phone body, measured on the comp: outline 496-558.5 x 373-493, 5 px stroke,
    # bottom bezel filled from y 475 with a small dome around the home button
    o.append(f'<rect x="498.5" y="375.5" width="57.5" height="115" rx="5.5" fill="#FFFFFF" stroke="{TEAL}" stroke-width="5"/>')
    o.append(f'<path d="M498.5,475 H556 V485 A5.5,5.5 0 0 1 550.5,490.5 H504 A5.5,5.5 0 0 1 498.5,485 Z" fill="{TEAL}"/>')
    o.append(f'<circle cx="528" cy="482.3" r="9.3" fill="{TEAL}"/>')
    o.append('<circle cx="528" cy="482" r="5.3" fill="#FFFFFF"/>')
    o.append(f'<rect x="516.7" y="375.5" width="23.6" height="7.3" rx="3" fill="#FFFFFF" stroke="{TEAL}" stroke-width="3.4"/>')
    # ring with white halo
    o.append('<circle cx="541.5" cy="432.5" r="31" fill="#FFFFFF"/>')
    o.append(f'<circle cx="541.5" cy="432.5" r="23.3" fill="#FFFFFF" stroke="{PURP}" stroke-width="6"/>')
    # three light glints on the ring, measured on the comp (angle, arc width, strength)
    import math
    for ang, wdeg, k in ((202.5, 6.0, 0.67), (156.5, 4.0, 0.36), (322.5, 3.0, 0.42)):
        t = math.radians(ang); col = '#%02X%02X%02X' % tuple(round(c * (1 - k) + 255 * k) for c in (0x5E, 0x36, 0x7C))
        x1, y1 = 541.5 + 20.4 * math.cos(t), 432.5 + 20.4 * math.sin(t)
        x2, y2 = 541.5 + 26.2 * math.cos(t), 432.5 + 26.2 * math.sin(t)
        o.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{col}" '
                 f'stroke-width="{2 * math.pi * 23.3 * wdeg / 360:.2f}"/>')
    o.append('<defs><linearGradient id="chk" x1="531" y1="0" x2="552" y2="0" gradientUnits="userSpaceOnUse">'
             '<stop offset="0" stop-color="#8A3E6E"/><stop offset="0.45" stop-color="#E9632A"/><stop offset="1" stop-color="#F5731D"/></linearGradient></defs>')
    o.append('<polyline points="531.5,432 538,438.8 551.5,425" fill="none" stroke="url(#chk)" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    # burst
    o.extend(burst_lines('phone'))
    return '\n'.join(o)


def wallet_svg():
    o = []
    o.extend(burst_lines('wallet'))
    # pocket (back panel)
    o.append('<path d="M472,1198 V1189 A6,6 0 0 1 478,1183 H559 A6,6 0 0 1 565,1189 V1198 Z" fill="#086570"/>')
    # card, tilted as the comp (-17.5 deg), top-left corner at (482.5,1175.5)
    o.append(f'<g transform="translate(482.5,1175.5) rotate(-17.5)">'
             f'<rect x="0" y="0" width="66" height="52" rx="5" fill="{PURP}"/>'
             '<rect x="4" y="10.3" width="46" height="4.6" rx="2.2" fill="#FFFFFF" opacity="0.93"/>'
             '<line x1="5" y1="20" x2="60" y2="20" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" opacity="0.88"/></g>')
    # body + light lip line
    o.append(f'<path d="M472,1197 H569.5 V1258 A8,8 0 0 1 561.5,1266 H480 A8,8 0 0 1 472,1258 Z" fill="{TEAL}"/>')
    o.append('<line x1="475" y1="1196.8" x2="566.5" y2="1196.8" stroke="#A9CBCB" stroke-width="2.2" stroke-linecap="round"/>')
    o.append('<circle cx="548.8" cy="1231.3" r="3.8" fill="#FFFFFF"/>')
    # badge
    o.append('<circle cx="571" cy="1238" r="17" fill="#FFFFFF"/>')
    o.append(f'<circle cx="571" cy="1238" r="14.6" fill="{ORNG}"/>')
    o.append('<polyline points="564.3,1238.6 569.2,1243.2 577.6,1233.3" fill="none" stroke="#FFFFFF" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"/>')
    return '\n'.join(o)


def qr_svg():
    q = segno.make(QR_PAYLOAD, error='h', micro=False)
    mat = [list(r) for r in q.matrix]
    n = len(mat)
    x0, y0, size = 373.25, 625.75, 301.0   # centred in the frame's inner area
    m = size / n
    # centre: white halo following the IPN logo outline, 4.2 px (0.6 mm) out, as the comp
    halo = json.load(open('ipn_halo.json'))['d']
    kx0 = kx1 = ky0 = ky1 = -1
    d = []
    for r in range(n):
        for c in range(n):
            if not mat[r][c]:
                continue
            X, Y = x0 + c * m, y0 + r * m
            d.append(f'M{X:.3f},{Y:.3f}h{m:.3f}v{m:.3f}h{-m:.3f}z')
    return (f'<path d="{"".join(d)}" fill="#000000" shape-rendering="crispEdges"/>'
            f'<path d="{halo}" fill="#FFFFFF"/>', n, m)


def ipa_svg():
    """v10: box enlarged (79 x 18.6 mm, was 70.1 x 16.6) so a label can be stuck over the IPA row."""
    import v10
    B = v10.IPA_BOX; x, y, w, h = B['x'], B['y'], B['w'], B['h']
    div_y = y + 80                 # IPA row 80 px tall (11.3 mm), "Powered by" row below
    cy = y + 40
    o = []
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{B["r"]}" fill="#FFFFFF" stroke="{PURP}" stroke-width="2.2"/>')
    cx = x + 46 + v10.IPA_SHIFT
    o.append(f'<circle cx="{cx}" cy="{cy}" r="23.5" fill="{PURP}"/>')
    o.append(f'<circle cx="{cx - 0.2}" cy="{cy - 6.7}" r="4.7" fill="none" stroke="#FFFFFF" stroke-width="2.6"/>')
    o.append(f'<path d="M{cx - 9.4},{cy + 13.6} V{cy + 10.6} A5.4,5.4 0 0 1 {cx - 4},{cy + 5.2} H{cx + 4} A5.4,5.4 0 0 1 {cx + 9.4},{cy + 10.6} V{cy + 13.6}" fill="none" stroke="#FFFFFF" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<rect x="{x + 22}" y="{div_y}" width="{w - 44}" height="1.6" fill="#C3B6D2"/>')
    return '\n'.join(o)


CARD_CY = 1240.0      # shared centre line of the card pill and the card text
FOOTER_DY = 14.0     # footer moved down to give the card row room (bottom text still 5 mm from trim)


def cards_svg():
    """Card payments. Left: white pill on the layout's left margin (x 88), Visa | Mastercard
    symbol + word. Right: bilingual line centred on the mirror axis, inside the right margin
    (x 935). Both share one centre line and the same height, clear of the wallet disc."""
    import re
    visa = re.search(r' d="([^"]+)"', open('assets/cards/visa_simpleicons.svg').read()).group(1)
    o = []
    ph = 56.0; px, pw = 88.0, 322.0; py = CARD_CY - ph / 2
    o.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="{ph / 2}" fill="#FFFFFF"/>')
    s = 86 / 24
    vx, vy = px + 24, CARD_CY - (8.262 + 15.758) / 2 * s
    o.append(f'<g transform="translate({vx:.2f},{vy:.2f}) scale({s:.4f})"><path d="{visa}" fill="#1434CB"/></g>')
    dx = px + 24 + 86 + 18
    o.append(f'<rect x="{dx}" y="{py + 13}" width="1.6" height="{ph - 26}" fill="#C9CED6"/>')
    r = 15.5; d = 0.618 * 2 * r
    c1 = dx + 1.6 + 18 + r; c2 = c1 + d; my = CARD_CY
    o.append(f'<defs><clipPath id="mcL"><circle cx="{c1:.2f}" cy="{my}" r="{r}"/></clipPath></defs>')
    o.append(f'<circle cx="{c1:.2f}" cy="{my}" r="{r}" fill="#EB001B"/>')
    o.append(f'<circle cx="{c2:.2f}" cy="{my}" r="{r}" fill="#F79E1B"/>')
    o.append(f'<circle cx="{c2:.2f}" cy="{my}" r="{r}" fill="#FF5F00" clip-path="url(#mcL)"/>')
    global _MC_X
    _MC_X = c2 + r + 7
    return '\n'.join(o)


_MC_X = 0


def cards_text():
    cards_svg()
    o = []
    o.append(f'<div class="t" data-k="card_mc" lang="en" style="left:{_MC_X:.2f}px;top:{CARD_CY - 9}px;'
             f"font-family:'Manrope';font-weight:800;font-size:18px;letter-spacing:-0.3px;color:#231F20;\">mastercard</div>")
    cx = 783.0          # centre of the right block: right edge of the longer line sits on the 935 margin
    o.append(f'<div class="t" data-k="card_ar" lang="ar" style="left:{cx}px;top:{CARD_CY - 28.5}px;transform:translateX(-50%);'
             f"font-family:'Cairo';font-weight:800;font-size:28.5px;color:#FFFFFF;direction:rtl;\">نقبل فيزا وماستركارد</div>")
    o.append(f'<div class="t" data-k="card_en" lang="en" style="left:{cx}px;top:{CARD_CY + 9}px;transform:translateX(-50%);'
             f"font-family:'Manrope';font-weight:800;font-size:18px;letter-spacing:0.6px;color:#FFFFFF;\">WE ACCEPT VISA &amp; MASTERCARD</div>")
    return '\n'.join(o)


def footer_heart():
    """4th footer icon: outline heart only (no hand), on request. Same heart shape as the
    two purple hearts; 52 px tall like its neighbours (55 px), 3 px line, centred on the
    THANK YOU FOR column (x 847)."""
    h = json.load(open('hearts2.json')); g = json.load(open('heart_geom.json'))
    a1, b1, b2, c1, d1x, d1y = h['c']; M = h['meas']['L']; cx = M['cx']
    SW, H_OUT, CX, TOP = 3.0, 52.0, 847.0, 1278.0
    sc = (H_OUT - SW) / g['cl_h']
    f = lambda p: f'{p[0]:.3f},{p[1]:.3f}'
    N = (cx, M['notch']); P = (M['px'], M['py']); Q = (2 * cx - M['px'], M['py']); T = (cx, M['tip'])
    d = (f'M{f(N)} C{f((N[0] + a1, N[1] - b1))} {f((P[0], P[1] - b2))} {f(P)} '
         f'C{f((P[0], P[1] + c1))} {f((T[0] + d1x, T[1] - d1y))} {f(T)} '
         f'C{f((T[0] - d1x, T[1] - d1y))} {f((Q[0], Q[1] + c1))} {f(Q)} '
         f'C{f((Q[0], Q[1] - b2))} {f((N[0] - a1, N[1] - b1))} {f(N)} Z')
    return (f'<g transform="translate({CX},{TOP + SW / 2}) scale({sc:.5f}) translate({-cx:.3f},{-g["top"]:.3f})">'
            f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="{SW / sc:.4f}" '
            f'stroke-linejoin="round" stroke-linecap="round"/></g>')


def footer_svg():
    o = []
    for k in ('i_shield', 'i_bolt', 'i_phone'):
        o.append(f'<path d="{TR[k]}" fill="#FFFFFF"/>')
    o.append(footer_heart())
    for x, y0 in ((307, 1281), (525, 1291), (743, 1281)):
        o.append(f'<rect x="{x - 0.55}" y="{y0}" width="1.1" height="{1444 - y0}" fill="#FFFFFF"/>')   # comp ink ~1.4 px
    return '\n'.join(o)


def grad_css(stops, ink_x0, ink_w, pad=14):
    # map comp gradient (relative to ink box) onto the element box
    tot = ink_w + 2 * pad
    st = ','.join(f'{c} {(pad + o * ink_w) / tot * 100:.2f}%' for o, c in stops)
    return (f'background-image:linear-gradient(90deg,{st});background-size:{tot:.2f}px 100%;'
            f'background-position:{ink_x0 - pad:.2f}px 0;background-repeat:no-repeat;'
            f'-webkit-background-clip:text;background-clip:text;color:transparent;')


def grad_text():
    S = json.load(open('svgtext.json'))
    o = []
    for k, gid in (('instapay', 'gEN'), ('ar2', 'gAR')):
        _, t, fam, w, ital, box, mode, al, lang, col = items[k]
        s = S[k]; x0, _, x1, _ = s['ink']
        st = ''.join(f'<stop offset="{off}" stop-color="{c}"/>' for off, c in col)
        o.append(f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x0:.2f}" y1="0" x2="{x1:.2f}" y2="0">{st}</linearGradient></defs>')
        o.append(f'<text x="{s["x"]:.2f}" y="{s["y"]:.2f}" direction="{"rtl" if lang == "ar" else "ltr"}" '
                 f'font-family="{fam}" font-weight="{w}" font-style="{"italic" if ital else "normal"}" '
                 f'font-size="{s["size"]:.3f}" fill="url(#{gid})">{t}</text>')
    return '\n'.join(o)


def text_divs():
    import v10
    o = []
    for k, it in items.items():
        _, t, fam, w, ital, box, mode, al, lang, col = it
        if isinstance(col, list):
            continue          # gradient lines are SVG text, see grad_text()
        if k in v11.SKIP:
            continue
        p = P[k]
        if k == 'ipa_ref':
            t, fam, w, col = IPA_TEXT, 'Manrope', 500, BLK
        f, nw, stroke = v10.TEXT.get(k, (1.0, None, None))
        w = nw or w
        size = p['size'] * f
        bl, bt, bw, bh = v10.BOX[k]
        top = p['top'] + (p['size'] - size) / 2 + v10.DY.get(k, 0) + (FOOTER_DY if k[0] in 'fe' and k[1].isdigit() else 0)
        if k in v10.CENTRE_ON_LOGO:
            al = 'c'; ax = 527.0
        elif al == 'r':
            ax = p['left'] + bw
        elif al == 'c':
            ax = p['left'] + bw / 2
        else:
            ax = p['left']
        if k == 'ipa_ref':
            ax = v10.IPA_BOX['x'] + 92 + v10.IPA_SHIFT
        if k == 'powered':
            ax = v10.IPA_BOX['x'] + 92 + v10.POWERED_SHIFT
        tx = {'l': '0', 'r': '-100%', 'c': '-50%'}[al]
        style = (f"left:{ax:.2f}px;top:{top:.2f}px;transform:translateX({tx});font-family:'{fam}';font-weight:{w};"
                 f"font-style:{'italic' if ital else 'normal'};font-size:{size:.3f}px;"
                 f"letter-spacing:{p['ls'] * f:.3f}px;direction:{'rtl' if lang == 'ar' else 'ltr'};color:{col};")
        if stroke:
            style += f'-webkit-text-stroke:{stroke}px {col};paint-order:stroke fill;'
        o.append(f'<div class="t" data-k="{k}" lang="{lang}" style="{style}">{t}</div>')
    return '\n'.join(o)


import v10 as _v10
WM = _v10.WORDMARK


def build(bleed_mm=0.0):
    bx, by = bleed_mm / KX, bleed_mm / KY
    PW, PH = W + 2 * bx, H + 2 * by
    pw_mm, ph_mm = TRIM[0] + 2 * bleed_mm, TRIM[1] + 2 * bleed_mm
    sx = pw_mm * 96 / 25.4 / PW
    sy = ph_mm * 96 / 25.4 / PH
    qr, n, m = qr_svg()
    wm = 'data:image/png;base64,' + b64('assets/instapay_wordmark.png')
    ipn = 'data:image/png;base64,' + b64('assets/ipn_mark_alpha.png')
    svg = lambda inner: (f'<svg style="position:absolute;left:0;top:0;overflow:visible" width="{W}" height="{H}" '
                         f'viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>')
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>ZoomDental_InstaPayStand_A5</title><style>
{fontface()}
@page {{ size:{pw_mm:.3f}mm {ph_mm:.3f}mm; margin:0 }}
*{{margin:0;padding:0;box-sizing:content-box}}
html,body{{width:{pw_mm:.3f}mm;height:{ph_mm:.3f}mm;background:#fff;overflow:hidden;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
#page{{position:relative;width:{pw_mm:.3f}mm;height:{ph_mm:.3f}mm;overflow:hidden;background:#fff}}
#stage{{position:absolute;left:0;top:0;width:{PW:.3f}px;height:{PH:.3f}px;transform:scale({sx:.8f},{sy:.8f});transform-origin:0 0;background:#fff}}
#art{{position:absolute;left:{bx:.3f}px;top:{by:.3f}px;width:{W}px;height:{H}px}}
img{{display:block}}
.t{{position:absolute;white-space:nowrap;line-height:1;text-rendering:geometricPrecision;font-kerning:normal}}
.disc{{position:absolute;border-radius:50%;background:#fff}}
</style></head><body><div id="page"><div id="stage"><div id="art">
{svg(shapes_svg(bx, by))}
{shadow.img(442.2,343.8+v11.DISC_DY,160.2,173,None,6.3,15.7,.31)}<div class="disc" style="left:442.2px;top:{343.8+v11.DISC_DY}px;width:160.2px;height:173px"></div>
{shadow.img(331,578-v11.UP,385,396,47,4,14,.11)}<div style="position:absolute;left:331px;top:{578-v11.UP}px;width:385px;height:396px;border-radius:47px;background:#fff"></div>
{shadow.img(446,1133.7-v11.UP,160.4,162.6,None,3.7,12.9,.38)}<div class="disc" style="left:446px;top:{1133.7-v11.UP}px;width:160.4px;height:162.6px"></div>
{svg(f'<g transform="translate(0,{v11.DISC_DY})">' + phone_svg() + '</g>' + v11.dashes_svg() + f'<g transform="translate(0,{-v11.UP})">' + wallet_svg() + f'<g transform="translate(0,{FOOTER_DY})">' + footer_svg() + '</g>' + ipa_svg() + cards_svg() +
     f'<path d="M378.5,584.5H703.5A40,40 0 0 1 709.5,590.5" fill="none"/>' +
     f'<rect x="343.5" y="590.5" width="360.5" height="371.5" rx="34.5" fill="#FFFFFF" stroke="{PURP}" stroke-width="11"/>' + qr + '</g>')}
<img src="{ipn}" style="position:absolute;left:482.75px;top:{756.18-v11.UP}px;width:82px;height:{82 * 139 / 284:.2f}px">
<img src="{wm}" style="position:absolute;left:{WM[0]:.2f}px;top:{WM[1] - v11.UP - WM[2] * 88 / 719 / 2:.2f}px;width:{WM[2]:.2f}px;height:{WM[2] * 88 / 719:.2f}px">
{text_divs()}
{v11.extra_text()}
<div style="position:absolute;left:0;top:{-v11.UP}px">{cards_text()}</div>
{svg(grad_text())}
{svg(v11.frame_svg(W, H, KX, KY, bx, by, pts([(x, float(F['C'](x)) - v11.UP) for x in range(-5, W + 6, 5)] + [(W + 5, H + 5), (-5, H + 5)])))}
</div></div></div></body></html>"""
    return html, (n, m)


if __name__ == '__main__':
    for name, bl in (('plain', 0.0), ('bleed', 3.0)):
        h, (n, m) = build(bl)
        open(f'stand_{name}.html', 'w').write(h)
    print('QR', n, 'modules, module', round(m * KX, 3), 'mm, printed', round(301 * KX, 2), 'mm')
