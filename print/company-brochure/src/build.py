#!/usr/bin/env python3
"""Zoom Dental company brochure. A5, 20 pages, saddle stitched, bound on the RIGHT.
Pages 1-9 Arabic (right to left), 10-11 shared centre spread, 12-20 English
(page 20 is the English cover; read from there left to right).
Coordinates are trim mm; `s` = distance from the reading-start edge of the page."""
import sys, base64, pathlib, re, segno
R = pathlib.Path(__file__).resolve().parent
F = R.parent.parent / 'flyer-a5' / 'src'
sys.path[:0] = [str(R), str(F)]
import build_back as BB, footer_parts as FP
from content import AR, EN
from tools import browser
import art, flyer as FL
W, H, B = 148, 210, 3
T, D, G, C, L = '#0A7183', '#01525A', '#C89E4B', '#F8F6F4', '#DFECEE'
def d64(p, m): return f'data:{m};base64,' + base64.b64encode(pathlib.Path(p).read_bytes()).decode()
def svg(p):
    x = re.sub(r'<metadata>.*?</metadata>', '', pathlib.Path(p).read_text(encoding='utf-8'), flags=re.S)
    return 'data:image/svg+xml;base64,' + base64.b64encode(x.encode()).decode()
MW, MK = svg(F/'assets/zoom-logo-mark-white.svg'), svg(F/'assets/zoom-logo-mark.svg')
used = {}
def ph(n):
    used[n] = 1
    return f'var(--{n})'
FONT = ''.join(f"@font-face{{font-family:Cairo;font-weight:{w};src:url({d64(F/f'fonts/Cairo-{w}.woff2','font/woff2')})}}" for w in (400,500,600,700,800,900)) + \
       ''.join(f"@font-face{{font-family:Mont;font-weight:{w};src:url({d64(F/f'fonts/Mont-{w}.woff2','font/woff2')})}}" for w in (500,600,700)) + \
       f"@font-face{{font-family:Quest;src:url({d64(F/'fonts/Questrial-400.woff2','font/woff2')})}}"

class P:
    """One page. ar=True -> reading start is the right edge."""
    def __init__(s, ar, bg='#fff'): s.ar, s.bg, s.h = ar, bg, []
    def x(s, st, w): return W - st - w if s.ar else st           # logical start -> physical left
    def raw(s, h): s.h.append(h)
    def box(s, st, y, w, h, css='', inner='', cls=''):
        hh = f'height:{h}mm;' if h is not None else ''
        s.raw(f"<div class='a {cls}' style='left:{s.x(st,w)}mm;top:{y}mm;width:{w}mm;{hh}{css}'>{inner}</div>")
    def tx(s, st, y, w, pt, wt, col, t, lh=1.5, css=''):
        s.box(st, y, w, None, f'font-size:{pt}pt;font-weight:{wt};color:{col};line-height:{lh};{css}', t)
    def _c(s, cst, cy, r, attrs):
        # page-sized SVG: a CSS circle taller than the page gets broken by print pagination
        cx = W - cst if s.ar else cst
        s.raw(f"<svg class='a' style='left:-{B}mm;top:-{B}mm;width:{W+2*B}mm;height:{H+2*B}mm' viewBox='-{B} -{B} {W+2*B} {H+2*B}'><circle cx='{cx}' cy='{cy}' r='{r}' {attrs}/></svg>")
    def disc(s, cst, cy, r, col): s._c(cst, cy, r, f"fill='{col}'")
    def ring(s, cst, cy, r, w, col, op=1): s._c(cst, cy, r - w/2, f"fill='none' stroke='{col}' stroke-width='{w}' stroke-opacity='{op}'")
    def lens(s, img, st, y, w, h, cst, cy, r, pos='50% 50%'):
        """photo in the box (st,y,w,h), cut by the circle (cst,cy,r)"""
        cx = W - cst if s.ar else cst
        lx = s.x(st, w)
        s.box(st, y, w, h, f"background:{ph(img)} {pos}/cover no-repeat;clip-path:circle({r}mm at {cx-lx}mm {cy-y}mm)")
    def pic(s, img, st, y, w, h, pos='50% 50%', css=''):
        s.box(st, y, w, h, f"background:{ph(img)} {pos}/cover no-repeat;{css}")
    def pill(s, st, y, t, end=False):
        side = ('left' if s.ar else 'right') if end else ('right' if s.ar else 'left')
        s.raw(f"<div class='a pill' style='{side}:{st}mm;top:{y}mm'>{t}</div>")
    def art(s, n, st, y, w, flip=False, gain=1.0, shadow=None):
        """cut-out artwork; st = reading-start side. shadow = (dx, dy, blur, opacity) in mm, light from the upper left"""
        w, h = art.size(n, w=w); lx = s.x(st, w)
        if shadow:
            dx, dy, bl, op = shadow; u, pad = art.cast(n, w, bl, op, flip=flip)
            s.img(u, lx-pad+dx, y-pad+dy, w+2*pad, h+2*pad)
        s.img(art.sprite(n, w, flip, gain), lx, y, w, h)
    def img(s, u, lx, y, w, h): s.raw(f"<img class='a' src='{u}' style='left:{lx:.3f}mm;top:{y:.3f}mm;width:{w:.3f}mm;height:{h:.3f}mm'>")
    def html(s):
        fam = 'ar' if s.ar else 'en'
        return f"<section class='{fam}' dir='{'rtl' if s.ar else 'ltr'}' style='background:{s.bg}'><div class='t'>{''.join(s.h)}</div></section>"

def head(p, st, y, t, col=T, pt=None, w=124):
    p.tx(st, y, w, pt or (25 if p.ar else 21), 800 if p.ar else 700, col, t, 1.3 if p.ar else 1.15)

def logo(p, st, y, k, col='#fff', mark=MW):
    m = 19*k
    p.box(st, y, m, m, '', f"<img src='{mark}' style='width:100%;height:100%;display:block'>")
    side = 'left' if not p.ar else 'right'
    p.raw(f"<div class='a' dir='ltr' style='{side}:{st+m+3.4*k}mm;top:{y+2.3*k}mm;color:{col};font-family:Quest;text-align:center;white-space:nowrap'>"
          f"<div style='font-size:{26*k}pt;line-height:{9.2*k}mm;letter-spacing:{.4*k}mm;margin-right:-{.4*k}mm;-webkit-text-stroke:{.32*k}mm {col}'>ZOOM</div>"
          f"<div style='font-size:{9.6*k}pt;line-height:{4.6*k}mm;-webkit-text-stroke:{.12*k}mm {col}'>DENTAL CLINIC</div></div>")

def cover(c, ar):
    """Flyer look: white paper, corner sweep, stacked logo, one whole photo between two parallel waves.
    The English cover mirrors the Arabic one, so the waves meet at the spine."""
    p = P(ar); fl = not ar
    p.pic('hx_reception_full' if ar else 'hx_lobby_dec6', -3, 92, W+6, 115.6)      # full 4:3 frame, nothing cut at the sides
    p.raw(FL.wave(98, fl, 'above', '#fff'))
    p.raw(FL.wave(96.2, fl, 'line', stroke=G, sw=.5))
    p.raw(FL.wave(179, fl, 'below', T, '#fff', 1.6))
    p.raw(FL.corner(fl))
    p.raw(FL.lockup(W/2, 9.5 if ar else 12, .92, MK, tag=ar))
    for i, t in enumerate(c['cover']):
        p.tx(8, (65.5 if ar else 62.5) + i*(15 if ar else 14), W-16, 36 if ar else 33, 900 if ar else 700, T, t, 1.2 if ar else 1.15, 'white-space:nowrap;text-align:center;')
    p.tx(8, 196 if ar else 196.6, W-16, 13.5 if ar else 11.5, 700 if ar else 600, '#fff', c['cover_sub'], 1.4, 'text-align:center;')
    return p

def s1_photo(c, ar):
    p = P(ar)
    if ar: p.pic('hx_doctor_original', -3, -3, W+6, H+6, '20% 50%')
    else:  p.pic('hx_waiting_tv_smile_dec24_original', -3, -3, W+6, H+6)
    return p

def s1_letter(c, ar):
    p = P(ar, C)
    p.ring(W+6, 214, 62, .35, G, .8); p.disc(W+6, 214, 56, L)
    head(p, 15, 22, c['hello'])
    body = ''.join(f"<p style='margin:0 0 3.6mm;{'font-weight:700;color:'+D if i==0 else ''}'>{t}</p>" for i, t in enumerate(c['letter']))
    p.tx(15, 42, 116, 12.5 if ar else 11, 500, '#24474C', body, 1.75 if ar else 1.6)
    p.tx(15, 122 if ar else 120, 110, 12 if ar else 10.5, 500, '#24474C', f"{c['sign'][0]}<br><b style='color:{T}'>{c['sign'][1]}</b>", 1.7)
    p.box(15, 149, 26, .6, f'background:{G}')
    p.tx(15, 152.5, 100, 13 if ar else 11.5, 800 if ar else 700, T, c['docs_h'])
    p.tx(15, 161.5, 100, 12 if ar else 10.5, 600, D, '<br>'.join(c['docs']), 1.65)
    return p

SERV = [f'services-{k}-{i}' for k in 'ab' for i in range(1, 7)]      # same order as content.serv
def s2_list(c, ar):
    p = P(ar)
    # heading between two rules, as on the flyer
    p.tx(13, 12, W-26, 27 if ar else 23, 800 if ar else 700, T, c['serv_h'], 1.3, 'text-align:center;')
    for st in (13, W-13-30): p.box(st, 20.3 if ar else 18.6, 30, .5, f'background:{T};border-radius:1mm')
    cw, y0, rh, r = (W-26)/3, 33.5, 43, 13.5
    for i, t in enumerate(c['serv']):
        st, y = 13 + i%3*cw, y0 + i//3*rh
        mid = st+cw/2
        p.disc(mid, y+r, r, '#E4F0F2'); p.ring(mid, y+r, r, .4, T)
        # same optical size everywhere: single teeth by height, rows of teeth by width
        w, h = art.fit(SERV[i], 23.2, 17.8 if i in (0, 1, 3, 4, 6) else 19.4)
        fw = round(w*.9, 2); p.img(art.floor(fw, 3, .5), p.x(mid-fw/2, fw), y+r+h/2-1.6, fw, 3)
        p.art(SERV[i], mid-w/2, y+r-h/2, w, gain=1.0 if i < 6 else 1.05)
        t = t.replace(' و ', ' و\u00a0').replace('Root canal ', 'Root canal<br>').replace('E-max', "<span style='white-space:nowrap'>E-max</span>")
        p.tx(st+.6, y+2*r+1.5, cw-1.2, 11.5 if ar else 10, 800 if ar else 600, D, t, 1.25, 'text-align:center;text-wrap:balance;')
    return p

def s2_photo(c, ar):
    p = P(ar, T); fl = not ar
    p.pic('hx_treatment_green_dec6' if ar else 'hx_treatment_yellow_dec6', -3, -3, W+6, 115.6)     # whole photo
    p.raw(FL.wave(97, fl, 'below', T, '#fff', 1.6))
    head(p, 13, 113 if ar else 114, c['path_h'].replace('الكشف ', 'الكشف<br>').replace('check-up ', 'check-up<br>'), '#fff', 23 if ar else 19, 70)
    y0, dy, d = 140, 20.5, 14
    for i, (a, b) in enumerate(c['path']):
        y = y0 + i*dy
        p.box(13, y, d, d, 'border:.45mm solid #fff;border-radius:50%;box-sizing:border-box;display:flex;align-items:center;justify-content:center',
              f"<img src='{FL.step_icon(i)}' style='max-width:8.6mm;max-height:8.6mm'>")
        p.tx(30.5, y-1.2 if ar else y-.6, 48, 14 if ar else 12.5, 800 if ar else 700, '#fff', a, 1.4)
        p.tx(30.5, y+(5.6 if ar else 5.4), 45 if ar else 43, 11.5 if ar else 10, 500, '#E2F0F2', b, 1.4)
    dw = 67; dh = art.size('dentist', w=dw)[1]
    p.art('dentist', W-dw-4.5, H+B-dh+7, dw, flip=not ar, shadow=(2, 2, 3.5, .35))
    return p

def s3_a(c, ar):
    p = P(ar, C); k = c['caps']
    p.pic('hx_lobby_dec6' if ar else 'hx_reception_full', -3, -3, W+6, 115.5)
    p.pill(8, 103, k['lobby'])
    p.pic('hx_waiting' if ar else 'hx_office_dec6', 66, 114.5, W+3-66, 98.5, '35% 60%' if ar else '52% 60%')
    p.pill(8, 199, k['sofa'], end=True)
    head(p, 13, 124, c['tour_h'].replace(' ', '<br>', 1) if ar else 'Inside<br>the clinic', T, 20 if ar else 17, 50)
    p.box(13, 145, 16, .6, f'background:{G}')
    p.tx(13, 149, 46, 11.5 if ar else 10, 500, '#24474C', c['tour_p'], 1.65)
    return p

def s3_b(c, ar):
    p = P(ar, '#fff'); k = c['caps']
    p.pic('hx_office_tv_v35' if ar else 'hx_equipment_tv_v35', -3, -3, W+6, 107, '50% 40%')
    p.pic('hx_treatment_tv_v35', -3, 106, W+6, 107, '50% 62%')
    p.pill(8, 92, k['office'], end=True); p.pill(8, 199, k['treat'], end=True)
    return p

def s4_care(c, ar):
    p = P(ar)
    head(p, 15, 18, c['care_h'], T, 20 if ar else 17.5)
    p.tx(15, 31, 118, 12 if ar else 10, 500, '#24474C', c['care_p'], 1.65)
    icons = [BB.ICON_PERSON, BB.ICON_SEARCH, BB.ICON_TOOTH, BB.ICON_SHIELD]
    for i, t in enumerate(c['care']):
        st = 15 + i*30
        p.box(st+4.5, 52, 19, 19, f'border:.45mm solid {T};border-radius:50%;box-sizing:border-box;display:flex;align-items:center;justify-content:center', BB.ico(icons[i], 40))
        p.tx(st-.5, 73, 29, 10.8 if ar else 9.2, 700, D, t, 1.35, 'text-align:center;')
    cst = W-108 if ar else 108          # arc peaks over the room sign, on the same physical side in both languages
    p.lens('hx_sterilisation_clean', -3, 84, W+6, 129, cst, 268, 180, '50% 0%')
    p.ring(cst, 268, 183.5, .6, G)
    p.pill(13, 197, c['ster'])
    return p

def s4_how(c, ar):
    p = P(ar, D)
    for rr, o in ((36,.35),(45,.25),(54,.15)): p.ring(W+4, -4, rr, .3, '#8FC3CB', o)
    head(p, 15, 22, c['how_h'], '#fff')
    ys = (47, 84, 121)
    p.box(22.3, 55, .4, 78, f'background:{G};opacity:.7')
    for i, (a, b) in enumerate(c['how']):
        n = '١٢٣'[i] if ar else str(i+1)
        p.box(15, ys[i], 15, 15, f"background:{D};border:.6mm solid {G};border-radius:50%;box-sizing:border-box;display:flex;align-items:center;justify-content:center;font-size:19pt;font-weight:700;color:#E3C486;line-height:1", f'<span>{n}</span>')
        p.tx(36, ys[i]+(.8 if ar else 1.6), 98, 16 if ar else 14, 800 if ar else 700, '#fff', a, 1.4)
        p.tx(36, ys[i]+(10.2 if ar else 9.4), 96, 12 if ar else 10.5, 500, '#D6E8EA', b, 1.65)
    p.box(15, 167, 118, 22, f'background:{T};border-radius:3mm')
    p.tx(21, 169.6 if ar else 170.6, 106, 11.5 if ar else 10, 600, '#E3C486', c['pay_h'], 1.5)
    p.tx(21, 176.6 if ar else 177, 106, 13 if ar else 11.5, 700, '#fff', c['pay'], 1.5)
    return p

def qr(url):
    q = segno.make(url, error='m'); n = q.symbol_size(border=0)[0]
    return f"<svg viewBox='0 0 {n} {n}' shape-rendering='crispEdges' style='width:100%;display:block'><path d='" + ''.join(
        f'M{x} {y}h1v1h-1z' for y, r in enumerate(q.matrix) for x, v in enumerate(r) if v) + "' fill='#000'/></svg>", n
QL = 'https://zoom-dental-links.zoomdentalcliniccairo.workers.dev/?src=brochure'

def centre(c, ar):
    """Half of the centre spread. The spine is the reading END edge on both halves."""
    p = P(ar)
    # teal ground, one arc over both pages, centred on the spine
    p.disc(W, 118+520, 520, T)
    p.ring(W, 118+520-3, 520, .5, G)
    p.ring(W, 66, 63, .3, T, .3); p.ring(W, 66, 69, .3, T, .18)
    p.lens('hx_entrance_v33', W-54, 12, 108, 108, W, 66, 54)
    p.ring(W, 66, 54.2, 1.4, '#fff'); p.ring(W, 66, 57.5, .7, G)
    head(p, 13, 24, c['meet_h'].replace(' ', '<br>', 1) if ar else 'Meet us at<br>the clinic', T, 23 if ar else 19, 74)
    p.box(13, 49 if ar else 45, 16, .6, f'background:{G}')
    p.tx(13, 53 if ar else 49, 76, 12 if ar else 10.4, 700, D, '<br>'.join(c['addr']), 1.65, 'white-space:nowrap;')
    p.tx(13, 67.5 if ar else 62, 72, 11 if ar else 9.4, 500, '#24474C', c['near'], 1.6)
    # contacts + QR on the teal, map across the spine
    url = QL if ar else BB.QR_MAPS
    s, n = qr(url)
    p.box(13, 146, 29, 29, 'background:#fff;border-radius:2.2mm;box-sizing:border-box;padding:2.8mm', s)
    p.tx(8, 177, 39, 9.4 if ar else 7.8, 700, '#fff', c['qr'] if ar else c['qrm'], 1.4, 'text-align:center;white-space:nowrap;')
    p.raw(f"<div class='a' style='left:{(0 if ar else W)-86}mm;top:134mm;width:172mm;height:53.07mm;border-radius:3mm;overflow:hidden;direction:ltr;box-shadow:0 0 0 .7mm #fff'>"
          f"<div style='zoom:{172/25.4*96/BB.MAP_W}'>{MAP}</div></div>")
    side = 'right' if ar else 'left'
    r = lambda ic, t: f"<span style='display:inline-flex;align-items:center;gap:1.8mm;white-space:nowrap'>{ic}<span dir='ltr'>{t}</span></span>"
    items = [r(FP.svg_whatsapp(19).replace(f"fill='{T}'", "fill='#fff'",1).replace("fill='#fff' d=", f"fill='{T}' d="), '010 1943 3676'),
             r(FP.svg_phone(19).replace(f"fill='{T}'", "fill='#fff'",1).replace("fill='#fff' transform", f"fill='{T}' transform"), '010 9241 9234')] if ar else \
            [r(FP.svg_instagram(19), 'zoom_dental_clinic_cairo'), "<span dir='ltr'>zoomdentalcliniccairo@gmail.com</span>"]
    p.raw(f"<div class='a' dir='{'rtl' if ar else 'ltr'}' style='{side}:13mm;top:194mm;display:flex;gap:7mm;align-items:center;color:#fff;font-family:Mont;font-weight:700;font-size:{12 if ar else 8.8}pt'>{''.join(items)}</div>")
    return p
MAP = BB.map_svg()

def half(c, ar):
    return [f(c, ar) for f in (cover, s1_photo, s1_letter, s2_list, s2_photo, s3_a, s3_b, s4_care, s4_how, centre)]
def build():
    pages = half(AR, True) + half(EN, False)[::-1]
    body = ''.join(p.html() for p in pages)
    where = lambda n: next(q for q in (R/f'assets/{n}.jpg', F/f'assets/{n}.jpg', F.parent/f'photos-src/{n}.jpg') if q.exists())
    var = ''.join(f"--{n}:url({d64(where(n),'image/jpeg')});" for n in used)
    css = f"""{FONT}:root{{{var}}}@page{{size:{W+2*B}mm {H+2*B}mm;margin:0}}*{{-webkit-print-color-adjust:exact}}body{{margin:0}}
section{{position:relative;width:{W+2*B}mm;height:{H+2*B}mm;overflow:hidden;break-after:page}}section:last-child{{break-after:auto}}
p,.a{{text-wrap:pretty}}.t{{position:absolute;left:{B}mm;top:{B}mm;width:{W}mm;height:{H}mm}}.a{{position:absolute}}
.ar{{font-family:Cairo}}.en{{font-family:Mont}}
.pill{{background:{T};color:#fff;border-radius:5mm;padding:0 4mm;line-height:7mm;font-weight:700;font-size:10.5pt;white-space:nowrap}}.en .pill{{font-size:9pt;font-weight:600}}"""
    return f"<!DOCTYPE html><html lang='ar'><head><meta charset='utf-8'><title>Zoom Dental Clinic</title><style>{css}</style></head><body>{body}</body></html>"
if __name__ == '__main__':
    out = R.parent/'out'; out.mkdir(exist_ok=True)
    (out/'brochure.html').write_text(build(), encoding='utf-8')
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = browser(pw); g = b.new_page()
        g.goto((out/'brochure.html').as_uri()); g.evaluate('document.fonts.ready')
        g.pdf(path=str(out/'bleed_rgb.pdf'), prefer_css_page_size=True, print_background=True); b.close()
