"""v11: doctor's notes of Dec 2026 (voice 5 + photo WA0025). Overrides on top of v10. 1 pt = 2.5125 comp px."""
import v10
PT = 2.5125
UP = 22.0            # QR, IPA box, wallet, cards, band and footer move up so the frame has clearance
DISC_DY = 12.0        # phone disc moves down for the bigger wordmark
TEAL, BLK = '#0A7183', '#1A1A1A'
# drawn separately in extra_text()
SKIP = {'zoom', 'dental', 'lb0', 'lb1', 'lb2', 'lb3', 'rb0', 'rb1', 'rb2'}
for k in ('ipa_ref', 'powered'):
    v10.DY[k] = v10.DY.get(k, 0) - UP
for i in '0123':
    v10.TEXT[f'f{i}a'] = v10.TEXT[f'f{i}b'] = (1.17, 800, None)
    v10.TEXT[f'e{i}a'] = v10.TEXT[f'e{i}b'] = (1.32, 700, None)
    v10.DY[f'f{i}a'] = -UP - 1; v10.DY[f'f{i}b'] = -UP + 1
    v10.DY[f'e{i}a'] = -UP + 4; v10.DY[f'e{i}b'] = -UP + 8
# frame, same mm as the review flyer: outer edge 2.46 mm from trim, 1.98 mm thick, outer radius 4.92 mm
FR = dict(inset=2.46, sw=1.98, r=4.92)
EN = [('Scan the QR', BLK), ('code or click', BLK), ('the link to', BLK), ('send money', BLK), ('easily &amp;', TEAL), ('securely', TEAL)]
AR = [('امسح الكود', BLK), ('أو اضغط على', BLK), ('الرابط لإرسال', BLK), ('المال بسهولة', TEAL), ('وأمان', TEAL)]
EN_PT, AR_PT = 13.8, 13.1

def frame_svg(W, H, KX, KY, bx, by, curve_pts):
    def rr(ins, r):
        x, y, rx, ry = ins / KX, ins / KY, r / KX, r / KY
        X, Y = W - x, H - y
        return (f'M{x+rx:.2f},{y:.2f}H{X-rx:.2f}A{rx:.2f},{ry:.2f} 0 0 1 {X:.2f},{y+ry:.2f}V{Y-ry:.2f}A{rx:.2f},{ry:.2f} 0 0 1 {X-rx:.2f},{Y:.2f}'
                f'H{x+rx:.2f}A{rx:.2f},{ry:.2f} 0 0 1 {x:.2f},{Y-ry:.2f}V{y+ry:.2f}A{rx:.2f},{ry:.2f} 0 0 1 {x+rx:.2f},{y:.2f}Z')
    i, s, r = FR['inset'], FR['sw'], FR['r']
    bxx, byy = bx + 40, by + 40
    big = f'M{-bxx},{-byy}H{W+bxx}V{H+byy}H{-bxx}Z'
    return (f'<path d="{big}{rr(i + .4, r - .4)}" fill="#FFFFFF" fill-rule="evenodd"/>'
            f'<path d="{rr(i, r)}{rr(i + s, r - s)}" fill="{TEAL}" fill-rule="evenodd"/>'
            f'<defs><clipPath id="bandc"><polygon points="{curve_pts}"/></clipPath></defs>'
            f'<path d="{rr(i + s + .1, r - s - .1)}" fill="none" stroke="#3E8F9D" stroke-width="1.2" clip-path="url(#bandc)"/>')

def dashes_svg():
    y, h = 317.7, 4.5
    return (f'<rect x="{527-158.5:.1f}" y="{y}" width="20.5" height="{h}" fill="{TEAL}"/>'
            f'<rect x="{527+158.5-20.5:.1f}" y="{y}" width="20.5" height="{h}" fill="{TEAL}"/>')

def extra_text():
    o = []
    def t(k, s, x, y, tx, fam, w, sz, ls, col, lang='en', stroke=0):
        st = f'-webkit-text-stroke:{stroke}px {col};paint-order:stroke fill;' if stroke else ''
        o.append(f'<div class="t" data-k="{k}" lang="{lang}" style="left:{x}px;top:{y}px;transform:translateX({tx});font-family:\'{fam}\';'
                 f'font-weight:{w};font-size:{sz:.2f}px;letter-spacing:{ls}px;direction:{"rtl" if lang=="ar" else "ltr"};color:{col};{st}">{s}</div>')
    t('zoom', 'ZOOM', 529.8, ZY, '-50%', 'Questrial', 400, ZS, -0.6, TEAL, stroke=3.12)
    t('dental', 'DENTAL CLINIC', 527.5, DYY, '-50%', 'Questrial', 400, DS, DLS, TEAL, stroke=2.24)
    for i, (s, c) in enumerate(EN):
        t(f'lb{i}', s, 88, 600 + 47 * i, '0', 'Manrope', 700, EN_PT * PT, -0.4, c)
    for i, (s, c) in enumerate(AR):
        t(f'rb{i}', s, 935, 604 + 54 * i, '-100%', 'Cairo', 800 if c == TEAL else 700, AR_PT * PT, 0, c, 'ar')
    return '\n'.join(o)
ZS, ZY = 114.57, 200.5
DS, DYY, DLS = 34.67, 305.5, 0.5
