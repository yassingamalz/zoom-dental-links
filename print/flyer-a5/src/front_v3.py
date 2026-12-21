#!/usr/bin/env python3
"""Front v3 = front v2 with the shared social footer, plus a bleed variant built by
edge extension (the trim artwork is kept bit-for-bit; bleed strips repeat the colour
found on each trim edge)."""
import pathlib, re, sys
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from footer_parts import footer

ROOT = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(__file__).resolve().parent / 'front_base_v2.html'   # front v2, self-contained
REFW, REFH, TRIM_W, TRIM_H = 1054.0, 1492.0, 148.0, 210.0
KX, KY = TRIM_W / REFW, TRIM_H / REFH
TEAL = '#0A7183'


def box(x, y, w=None, h=None, extra=''):
    s = f"position:absolute;left:{x:.2f}px;top:{y:.2f}px;"
    if w is not None: s += f"width:{w:.2f}px;"
    if h is not None: s += f"height:{h:.2f}px;"
    return s + extra


def plain_html():
    s = SRC.read_text(encoding='utf-8')
    i = s.find("left:36.00px;top:1329.00px")
    st = s.rfind("<div", 0, i)
    j = s.find("ق٧٢٠٥", i)
    e = s.find("</div>", j) + len("</div>")
    assert st > 0 and e > st
    s = s[:st] + '\n'.join(footer(box)) + s[e:]
    return readability(heavier_wordmark(s))


# Front v7 (doctors' notes, Dec 2026): ZOOM bolder, DENTAL CLINIC darker and bolder.
# Questrial has one weight, so the extra weight is an outline stroke in the text's own colour
# (vector, same letterforms, same size and position; grows each stem by the stroke width).
# Front v8 (Dec 2026): ZOOM larger (86.76 -> 100 px, tracking tightened so the lockup stays narrow),
# ZOOM / DENTAL CLINIC / tagline bolder, lower lockup moved down to make room.
ZOOM_FS = 100.0                   # ref px (v7: 86.76)
ZOOM_LS = 3.5                     # ref px tracking (v7: 9.84)
ZOOM_TOP = 222.5                  # div top; puts the ink top ~12 px under the logo mark
ZOOM_DX = 2.8                     # horizontal nudge so ZOOM's ink centre sits on DENTAL CLINIC's
ZOOM_STROKE = 3.6                 # ref px (v7: 2.6)
DENTAL_STROKE = 2.0               # ref px on 36.76 px DENTAL CLINIC (v7: 1.1)
DENTAL_COL = '#01525A'            # brand deep teal (was #0A7183)
LOCK_DY = 7.0                     # DENTAL CLINIC, rule and tagline move down this much
TAG_BOLD = 15                     # tagline art: square dilation kernel in source px (2964 px wide art)


def heavier_wordmark(s):
    z = ("<div style='position:absolute;left:660.00px;top:228.00px;width:345.00px;text-align:center;"
         "font-family:Questrial;font-size:86.76px;line-height:86.76px;color:#0A7183;letter-spacing:9.84px;"
         "white-space:nowrap'><span id='zoom'>")
    d = ("<div style='position:absolute;left:660.00px;top:308.00px;width:345.00px;text-align:center;"
         "font-family:Questrial;font-size:36.76px;line-height:36.76px;color:#0A7183;letter-spacing:1.21px;"
         "white-space:nowrap'><span id='dental'>")
    rule = "left:695.00px;top:354.00px;width:272.00px;height:3.50px"
    assert s.count(z) == 1 and s.count(d) == 1 and s.count(rule) == 1
    s = s.replace(z, f"<div style='position:absolute;left:{660 + ZOOM_DX:.2f}px;top:{ZOOM_TOP:.2f}px;width:345.00px;"
                     f"text-align:center;font-family:Questrial;font-size:{ZOOM_FS}px;line-height:{ZOOM_FS}px;"
                     f"color:#0A7183;letter-spacing:{ZOOM_LS}px;text-indent:{ZOOM_LS}px;white-space:nowrap;"
                     f"-webkit-text-stroke:{ZOOM_STROKE}px #0A7183;paint-order:stroke fill'><span id='zoom'>")
    s = s.replace(d, d.replace("top:308.00px", f"top:{308 + LOCK_DY:.2f}px").replace(
        "color:#0A7183", f"color:{DENTAL_COL}").replace(
        "white-space:nowrap'", f"white-space:nowrap;-webkit-text-stroke:{DENTAL_STROKE}px {DENTAL_COL};paint-order:stroke fill'"))
    s = s.replace(rule, rule.replace("top:354.00px", f"top:{354 + LOCK_DY:.2f}px"))
    return bolder_tagline(s)


def bolder_tagline(s):
    """The tagline is placed art (geometric Kufi, not a live font): thicken it with a square dilation of
    the alpha (keeps the square terminals), pad so nothing clips, recolour to exact TEAL."""
    import base64, io, cv2
    key = "style='position:absolute;left:696.00px;top:364.00px;width:270.00px;height:43.55px;'"
    i = s.index(key); st = s.rfind("<img src='data:image/png;base64,", 0, i)
    b64 = s[st + len("<img src='data:image/png;base64,"):s.index("'", st + 40)]
    im = np.array(Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGBA'))
    p = TAG_BOLD
    a = np.pad(im[..., 3], p)
    a = cv2.dilate(a, np.ones((TAG_BOLD, TAG_BOLD), np.uint8))
    out = np.zeros(a.shape + (4,), np.uint8); out[..., :3] = (10, 113, 131); out[..., 3] = a
    buf = io.BytesIO(); Image.fromarray(out).save(buf, 'PNG')
    k = 270.0 / im.shape[1]
    new = (f"<img id='tagimg' src='data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}' "
           f"style='position:absolute;left:{696 - p * k:.2f}px;top:{364 + LOCK_DY - p * k:.2f}px;"
           f"width:{270 + 2 * p * k:.2f}px;height:{43.55 + 2 * p * k:.2f}px;'>")
    return s[:st] + new + s[i + len(key) + 1:]


# Front v8: small text heavier, centre column follows the wider services column.
SMALL_W = {"sd": 700, "qr": 700, "care": 700, "foot": 600}
ADDR_STROKE = 0.6                 # ref px
QR_LABEL_FS = 19.66               # v7: 17.45, now the same size as the caption under the QR
CENTRE_DX = 26.0                  # centre column (رعاية متكاملة, family art, نحن نهتم) moves right


def readability(s):
    n = 0
    for sid in ('sd129', 'sd312', 'sd496'):
        i = s.index(f"<span id='{sid}_0'>"); st = s.rfind("<div", 0, i)
        seg = s[st:i]; assert 'font-weight:600' in seg
        s = s[:st] + seg.replace('font-weight:600', f"font-weight:{SMALL_W['sd']}") + s[i:]; n += 1
    old = "font-family:Cairo;font-weight:500;font-size:19.66px"          # امسح الكود / أو تواصل معنا
    assert s.count(old) == 1; s = s.replace(old, old.replace('500', str(SMALL_W['qr'])))
    old = "font-family:Cairo;font-weight:600;font-size:28.89px"         # نحن نهتم / بابتسامة أسرتك
    assert s.count(old) == 1; s = s.replace(old, old.replace('600', str(SMALL_W['care'])))
    # (v31: handle/address weight now set in footer_parts)
    # (v31: handle/address weight now set in footer_parts)
    # address: a heavier cut would run into the handle, so add ink with a white outline (same advances)
    old = "<span id='addr2' style='white-space:nowrap;direction:rtl'>"
    assert s.count(old) == 1
    s = s.replace(old, old.replace("direction:rtl'", f"direction:rtl;-webkit-text-stroke:{ADDR_STROKE}px #fff;paint-order:stroke fill'"))
    old = "font-family:Cairo;font-weight:700;font-size:17.45px"         # احجز موعدك الآن
    assert s.count(old) == 1; s = s.replace(old, f"font-family:Cairo;font-weight:700;font-size:{QR_LABEL_FS}px")
    for old in ("left:419.00px;top:962.00px", "left:431.00px;top:1120.00px", "left:425.00px;top:1209.00px"):
        assert s.count(old) == 1
        x = float(old.split('left:')[1].split('px')[0])
        s = s.replace(old, old.replace(f'left:{x:.2f}px', f'left:{x + CENTRE_DX:.2f}px'))
    return s


def edge_runs(png, thr=40):
    """Teal runs along each trim edge, in reference px. png must be the trim render."""
    a = np.array(Image.open(png).convert('RGB')).astype(int)
    H, W, _ = a.shape
    sx, sy = W / REFW, H / REFH
    d = np.abs(a - np.array([10, 113, 131])).sum(2) < thr

    def runs(v):
        out, s0 = [], None
        for k, f in enumerate(v):
            if f and s0 is None: s0 = k
            if not f and s0 is not None: out.append((s0, k - 1)); s0 = None
        if s0 is not None: out.append((s0, len(v) - 1))
        return out
    k0, k1 = 1, 6   # top/left: the edge row itself; right/bottom: clear of pdftoppm's ~2 px sliver
    def clamp(rr, lim):
        return [(a0, lim if b0 >= lim - 3 else b0) for a0, b0 in rr]
    return {'top':    clamp([(a0 / sx, (b0 + 1) / sx) for a0, b0 in runs(d[k0, :])], REFW),
            'bottom': clamp([(a0 / sx, (b0 + 1) / sx) for a0, b0 in runs(d[H - 1 - k1, :])], REFW),
            'left':   clamp([(a0 / sy, (b0 + 1) / sy) for a0, b0 in runs(d[:, k0])], REFH),
            'right':  clamp([(a0 / sy, (b0 + 1) / sy) for a0, b0 in runs(d[:, W - 1 - k1])], REFH)}


def bleed_html(plain, runs, bleed_mm=3.0):
    B, BY = bleed_mm / KX, bleed_mm / KY
    PW, PH = REFW + 2 * B, REFH + 2 * BY
    page_w, page_h = TRIM_W + 2 * bleed_mm, TRIM_H + 2 * bleed_mm
    css_w, css_h = page_w * 96 / 25.4, page_h * 96 / 25.4
    strips = []
    def r(x, y, w, h):
        strips.append(f"<div style='position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;"
                      f"height:{h:.2f}px;background:{TEAL}'></div>")
    O = 2.0   # strips overlap the trim by 2 ref px (0.28 mm) and sit on top, so no seam
    for a0, a1 in runs['top']:    r(B + a0, 0, a1 - a0, BY + O)
    for a0, a1 in runs['bottom']: r(B + a0, BY + REFH - O, a1 - a0, BY + O)
    for a0, a1 in runs['left']:   r(0, BY + a0, B + O, a1 - a0)
    for a0, a1 in runs['right']:  r(B + REFW - O, BY + a0, B + O, a1 - a0)
    # corners: fill when both adjoining edges are teal at that corner
    def at(edge, pos, lim): return any(x0 <= pos <= x1 for x0, x1 in runs[edge])
    if at('top', 0.5, 0) and at('left', 0.5, 0): r(0, 0, B + 1, BY + 1)
    if at('top', REFW - .5, 0) and at('right', 0.5, 0): r(B + REFW - 1, 0, B + 1, BY + 1)
    if at('bottom', 0.5, 0) and at('left', REFH - .5, 0): r(0, BY + REFH - 1, B + 1, BY + 1)
    if at('bottom', REFW - .5, 0) and at('right', REFH - .5, 0): r(B + REFW - 1, BY + REFH - 1, B + 1, BY + 1)

    head, rest = plain.split('<body>', 1)
    stage_inner = rest.split('<div id="stage">', 1)[1].rsplit('</div></div></body>', 1)[0]
    head = re.sub(r'@page\{size:[^}]*\}', f'@page{{size:{page_w}mm {page_h}mm;margin:0}}', head)
    head = re.sub(r'html,body\{width:[^;]*;height:[^;]*;', f'html,body{{width:{page_w}mm;height:{page_h}mm;', head)
    head = re.sub(r'#page\{position:relative;width:[^;]*;height:[^;]*;',
                  f'#page{{position:relative;width:{page_w}mm;height:{page_h}mm;', head)
    head = re.sub(r'#stage\{[^}]*\}',
                  f'#stage{{position:absolute;left:0;top:0;width:{PW:.2f}px;height:{PH:.2f}px;'
                  f'transform:scale({css_w/PW:.6f},{css_h/PH:.6f});transform-origin:0 0;background:#fff}}', head)
    return (head + '<body><div id="page"><div id="stage">' +
            f"<div style='position:absolute;left:{B:.2f}px;top:{BY:.2f}px;width:{REFW}px;height:{REFH}px;"
            f"overflow:hidden'>" + stage_inner + '</div>' + ''.join(strips) + '</div></div></body></html>')


if __name__ == '__main__':
    out = ROOT / 'front'
    out.mkdir(exist_ok=True)
    (out / 'front_plain.html').write_text(plain_html(), encoding='utf-8')
    print('front_plain.html written')
