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
def bleed_photo(n):
    """the photo with 3 mm (on a page-wide print) mirrored outwards at the left, right and top"""
    import io, numpy as np; from PIL import Image
    a = np.asarray(Image.open(where(n)).convert('RGB')); m = round(a.shape[1]*B/W)
    o = io.BytesIO(); Image.fromarray(np.pad(a, ((m, 0), (m, m), (0, 0)), 'reflect')).save(o, 'JPEG', quality=95, subsampling=0)
    return 'data:image/jpeg;base64,' + base64.b64encode(o.getvalue()).decode()
where = lambda n: next(q for q in (R/f'assets/{n}.jpg', F/f'assets/{n}.jpg', F.parent/f'photos-src/{n}.jpg') if q.exists())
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
    p.pic('hx_reception_full' if ar else 'hx_lobby_tv_on', -3, 92, W+6, 115.6)      # full 4:3 frame, nothing cut at the sides
    p.raw(FL.wave(98, fl, 'above', '#fff'))
    p.raw(FL.wave(96.2, fl, 'line', stroke=G, sw=.5))
    p.raw(FL.wave(173, fl, fill=T, op=.5)); p.raw(FL.wave(179, fl, 'below', T, '#fff', 1.6))
    p.raw(FL.corner(fl))
    p.raw(FL.lockup(W/2, 9.5 if ar else 12, .92, MK, tag=ar))
    for i, t in enumerate(c['cover']):
        p.tx(8, (65.5 if ar else 62.5) + i*(15 if ar else 14), W-16, 36 if ar else 33, 900 if ar else 700, T, t, 1.2 if ar else 1.15, 'white-space:nowrap;text-align:center;')
    p.tx(8, 196 if ar else 196.6, W-16, 13.5 if ar else 11.5, 700 if ar else 600, '#fff', c['cover_sub'], 1.4, 'text-align:center;')
    return p

def comb(p, x, y, cells, **k):
    """honeycomb decoration, mirrored with the page; x = from the reading-start edge"""
    m = -1 if p.ar else 1
    p.raw(FL.comb([(W-x if p.ar else x, y)] + [(m*a - (1 if p.ar and b % 2 else 0), b) for a, b in cells], **k))

def whole(p, img, y=-3, ratio=4/3):
    """a photo as wide as the trimmed page, whole; the 3 mm bleed is its own edge mirrored. Returns its lower edge."""
    h = W/ratio - y; p.pic(img+'__bleed', -3, y, W+6, h); p.box(-3, y+h, W+6, .9, f'background:{G}')
    return y+h+.9

def shot(p, img, st, y, w, t, ratio=4/3):
    """a whole photo with its room name underneath, nothing on top of it"""
    h = w/ratio; p.pic(img, st, y, w, h, css='border-radius:2mm;')
    name(p, st, y+h+1.6, w, t)
def name(p, st, y, w, t, col=T):
    p.tx(st, y, w, 12 if p.ar else 10.5, 800 if p.ar else 700, col, f"<span style='display:inline-block;width:5mm;height:.7mm;background:{G};vertical-align:middle;margin-inline-end:2mm'></span>{t}", 1.4, 'white-space:nowrap;')

def s1_photo(c, ar):
    """the entrance, whole"""
    p = P(ar, T); fl = not ar
    y = whole(p, 'hx_entrance', ratio=1)
    p.raw(FL.wave(178, fl, fill=D, op=.55))
    comb(p, 128, 166, [(0,0),(1,0),(0,1),(-1,1),(0,2),(1,2)], gold=(3,))
    p.tx(13, 160, 110, 25 if ar else 21, 800 if ar else 700, '#fff', c['rooms']['entrance'], 1.3)
    p.box(13, 175.5 if ar else 173, 18, .7, f'background:{G}')
    p.tx(13, 179 if ar else 177, 110, 14 if ar else 12, 600, '#E2F0F2', c['tag'], 1.4)
    return p

def s1_letter(c, ar):
    p = P(ar); fl = not ar
    p.raw(FL.corner(fl, .8))
    head(p, 13, 14, c['hello'], T, 28 if ar else 24)
    body = ''.join(f"<p style='margin:0 0 {3 if ar else 2.8}mm;{'font-weight:800;color:'+T if i==0 else ''}'>{t}</p>" for i, t in enumerate(c['letter']))
    p.tx(13, 33 if ar else 32, 122, 12.8 if ar else 11.8, 500, '#24474C', body, 1.65 if ar else 1.55)
    # signature: the clinic and its dentists on one line, well away from the illustrated group
    p.tx(13, 98.5, 122, 12 if ar else 10.5, 500, '#24474C', f"{c['sign'][0]}<br><b style='color:{T};font-size:1.12em'>{c['sign'][1]}</b>", 1.55)
    p.box(13, 117, 122, .35, f'background:{T};opacity:.45')
    p.tx(13, 119, 122, 11.5 if ar else 10, 600, D, f"<b style='color:{T};font-weight:800'>{c['docs_h']}</b><br>" + f"<span style='color:{G};padding:0 1.3mm'>•</span>".join(f"<span style='white-space:nowrap'>{x}</span>" for x in c['docs']), 1.6)
    p.raw(FL.wave(142, fl, fill=T, op=.3)); p.raw(FL.wave(147, fl, fill=T))
    comb(p, W/2, 181, [(a, b) for b in (-1, 1) for a in (-4,-3,-2,1,2,3)] + [(a, 0) for a in (-3,-2,2,3)], gold=(1, 10))
    m = 38; p.box((W-m)/2, 162, m, m, '', f"<img src='{MW}' style='width:100%;height:100%;display:block'>")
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
    """whole treatment room, then the three steps on one line"""
    p = P(ar, T); fl = not ar
    y = whole(p, 'hx_treatment_green_dec6' if ar else 'hx_treatment_yellow_dec6')
    p.raw(FL.wave(182, fl, fill=D, op=.55))
    comb(p, 4, 196, [(0,0),(1,0),(5,0),(6,0)], op=.16)
    p.tx(13, 119.5 if ar else 121, 122, 25 if ar else 20, 800 if ar else 700, '#fff', c['path_h'], 1.3, 'text-align:center;white-space:nowrap;')
    cw, d, yi = 122/3, 23, 141
    p.box(13+cw/2, yi+d/2-.25, 122-cw, .5, f'background:{G}')
    for i, (a, b) in enumerate(c['path']):
        st = 13+i*cw
        p.box(st+(cw-d)/2, yi, d, d, f'background:{T};border:.5mm solid #fff;border-radius:50%;box-sizing:border-box;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2.4mm {T}',
              f"<img src='{FL.step_icon(i)}' style='max-width:13.5mm;max-height:13.5mm'>")
        p.tx(st, yi+d+2.5, cw, 15.5 if ar else 13, 800 if ar else 700, '#fff', a, 1.4, 'text-align:center;')
        p.tx(st+1.5, yi+d+(10.5 if ar else 10), cw-3, 11.5 if ar else 10, 500, '#E2F0F2', b, 1.45, 'text-align:center;text-wrap:balance;')
    return p

def s3_a(c, ar):
    """the tour: every photo whole, the room names underneath"""
    p = P(ar); fl = not ar; k = c['rooms']
    p.raw(FL.corner(fl, .8))
    head(p, 13, 9.5 if ar else 11, c['tour_h'], T, 28 if ar else 25)
    shot(p, 'hx_reception_full' if ar else 'hx_lobby_tv_on', 13, 29, 122, k['reception' if ar else 'lobby'])
    shot(p, 'hx_waiting', 13, 132, 59, k['sofa'], 1)
    shot(p, 'hx_waiting_tv_v34', 76, 132, 59, k['lounge'], 1)
    return p

def s3_b(c, ar):
    p = P(ar); k = c['rooms']
    y = whole(p, 'hx_treatment_yellow_dec6' if ar else 'hx_office_dec6')
    name(p, 13, y+3.5, 122, k['room' if ar else 'office'])
    shot(p, 'hx_treatment_tv_v35', 13, 132, 59, k['exam'], 1)
    shot(p, 'hx_office_tv_v35' if ar else 'hx_equipment_tv_v35', 76, 132, 59, k['office' if ar else 'room'], 1)
    return p

def s4_care(c, ar):
    """the sterilisation room, whole"""
    p = P(ar)
    y = whole(p, 'hx_sterilisation_clean', ratio=1)
    p.tx(13, 155 if ar else 156, 122, 23 if ar else 20, 800 if ar else 700, T, c['ster'], 1.3)
    for i, t in enumerate(c['care']):
        cw = 122/4; st = 13+i*cw
        p.box(st+cw/2-7.5, 171, 15, 15, f'border:.45mm solid {T};border-radius:50%;box-sizing:border-box;display:flex;align-items:center;justify-content:center;background:#fff', f"<div style='width:8.6mm'>{FL.care_icon(i)}</div>")
        p.tx(st+.5, 187.5, cw-1, 11 if ar else 9.5, 800 if ar else 600, D, t, 1.25, 'text-align:center;text-wrap:balance;')
        if i: p.box(st-.1, 173, .25, 22, f'background:{T};opacity:.4')
    return p

def pay_marks(h):
    pay = R/'assets/pay'
    visa = re.search(r'<path.*?/>', (pay/'visa.svg').read_text())[0].replace('<path', "<path fill='#1434CB'")
    return (f"<img src='{d64(pay/'instapay.png','image/png')}' style='height:{h*.62}mm;display:block'>"
            f"<svg viewBox='0 7.9 24 8.2' style='height:{h*.8}mm;display:block'>{visa}</svg>"
            f"<svg viewBox='0 0 32 20' style='height:{h*1.15}mm;display:block'><circle cx='10' cy='10' r='10' fill='#EB001B'/><circle cx='22' cy='10' r='10' fill='#F79E1B'/><path d='M16 2 a10 10 0 0 1 0 16 a10 10 0 0 1 0 -16z' fill='#FF5F00'/></svg>")

def s4_how(c, ar):
    """three white cards, each with its object standing out of the top edge"""
    p = P(ar, T); fl = not ar
    p.raw(FL.wave(24, fl, fill=D)); p.raw(FL.wave(22.2, fl, 'line', stroke=G, sw=.5))
    p.tx(13, 8, 122, 27 if ar else 24, 800 if ar else 700, '#fff', c['how_h'], 1.3, 'text-align:center;')
    y0, ch, dy = 48, 37, 45
    for i, (a, b) in enumerate(c['how']):
        y = y0+i*dy; n = '١٢٣'[i] if ar else str(i+1)
        p.box(13, y, 122, ch, 'background:#fff;border-radius:6mm')
        w, h = art.fit(f'steps-{i+1}', 34, 40); mid = 34
        fw = round(w*1.02, 2); p.img(art.floor(fw, 4.6, .6), p.x(mid-fw/2, fw), y+ch-4.9, fw, 4.6)
        p.art(f'steps-{i+1}', mid-w/2, y+ch-2.6-h, w)
        p.box(56.5, y+5, 10, 10, f"background:{G};border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:{16 if ar else 14}pt;font-weight:800;color:#fff;line-height:1", f'<span>{n}</span>')
        p.tx(69.5, y+(4.6 if ar else 5.6), 62, 16.5 if ar else 14, 800 if ar else 700, T, a, 1.4)
        p.tx(56.5, y+(17 if ar else 17.4), 74, 11.5 if ar else 10, 500, '#24474C', b, 1.55 if ar else 1.5)
    p.box(13, 185, 122, 14, 'background:#fff;border-radius:7mm;box-sizing:border-box;padding:0 7mm;display:flex;align-items:center;justify-content:space-between',
          f"<b style='font-size:{13 if ar else 11}pt;font-weight:800;color:{T}'>{c['pay_h']}</b>" + pay_marks(6.6))
    return p

def qr(url):
    q = segno.make(url, error='m'); n = q.symbol_size(border=0)[0]
    return f"<svg viewBox='0 0 {n} {n}' shape-rendering='crispEdges' style='width:100%;display:block'><path d='" + ''.join(
        f'M{x} {y}h1v1h-1z' for y, r in enumerate(q.matrix) for x, v in enumerate(r) if v) + "' fill='#000'/></svg>", n
QL = 'https://zoom-dental-links.zoomdentalcliniccairo.workers.dev/?src=brochure'

def centre(c, ar):
    """Half of the centre spread. The spine is the reading END edge on both halves."""
    p = P(ar); fl = not ar; sx = 0 if ar else W                    # physical x of the spine
    p.raw(FL.wave(113, ar, fill=T, op=.3)); p.raw(FL.wave(118, ar, fill=T))
    # the entrance, whole, across the spine
    p.raw(f"<div class='a' style='left:{sx-52}mm;top:8mm;width:104mm;height:104mm;box-sizing:border-box;border:.9mm solid {T};border-radius:4mm;background:#fff'></div>"
          f"<div class='a' style='left:{sx-50}mm;top:10mm;width:100mm;height:100mm;border-radius:2.4mm;background:{ph('hx_entrance')} 0 0/100% 100% no-repeat'></div>")
    head(p, 13, 22, c['meet_h'].replace(' ', '<br>', 1) if ar else 'Meet us at<br>the clinic', T, 27 if ar else 22, 74)
    p.box(13, 50 if ar else 46, 18, .7, f'background:{G}')
    p.tx(13, 54 if ar else 50, 82, 12.2 if ar else 10.4, 700, D, '<br>'.join(c['addr']), 1.65, 'white-space:nowrap;')
    p.tx(13, 69.5 if ar else 63.5, 82, 11.5 if ar else 9.6, 500, '#24474C', c['near'], 1.6, 'white-space:nowrap;' if ar else '')
    url = QL if ar else BB.QR_MAPS
    s, n = qr(url)
    p.box(13, 143, 32, 32, 'background:#fff;border-radius:3mm;box-sizing:border-box;padding:3mm', s)
    p.tx(5, 177, 48, 10.5 if ar else 9, 700, '#fff', c['qr'] if ar else c['qrm'], 1.4, 'text-align:center;white-space:nowrap;')
    p.raw(f"<div class='a' style='left:{sx-86}mm;top:133mm;width:172mm;height:53.07mm;border-radius:3.4mm;overflow:hidden;direction:ltr;box-shadow:0 0 0 .8mm #fff'>"
          f"<div style='zoom:{172/25.4*96/BB.MAP_W}'>{MAP}</div></div>")
    # contacts in the flyer's white bar
    r = lambda ic, t: f"<span style='display:inline-flex;align-items:center;gap:1.8mm;white-space:nowrap'>{ic}<span dir='ltr'>{t}</span></span>"
    items = [r(FP.svg_whatsapp(23), '010 1943 3676'), r(FP.svg_phone(23), '010 9241 9234')] if ar else \
            [r(FP.svg_instagram(17).replace('#fff', T).replace('#FFFFFF', T), 'zoom_dental_clinic_cairo'), "<span dir='ltr'>zoomdentalcliniccairo@gmail.com</span>"]
    p.box(13, 190, 122, 11.5, f'background:#fff;border-radius:6mm;box-sizing:border-box;padding:0 4mm;display:flex;align-items:center;justify-content:{"space-around" if ar else "space-between"};color:{T};font-family:Mont;font-weight:700;font-size:{13 if ar else 9}pt', ''.join(items))
    return p
MAP = BB.map_svg()

def half(c, ar):
    return [f(c, ar) for f in (cover, s1_photo, s1_letter, s2_list, s2_photo, s3_a, s3_b, s4_care, s4_how, centre)]
def build():
    pages = half(AR, True) + half(EN, False)[::-1]
    body = ''.join(p.html() for p in pages)
    var = ''.join(f"--{n}:url({bleed_photo(n[:-7]) if n.endswith('__bleed') else d64(where(n),'image/jpeg')});" for n in used)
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
