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

# ---- one grid for every inside page -------------------------------------------------
# text block 117 mm wide: 19 mm from the outer edge (rail), 12 mm from the spine
# title at y 11, gold rule at y 27.5, content from y 34 to y 194
CW, Y0 = 117, 34
TL = '#B5D3D8'
def page(i, ar):
    """i = page number inside its language, 1 = cover. The rail stands on the outer edge."""
    p = P(ar); p.i = i; p.left = ar == bool(i % 2); p.m = 12 if i % 2 else 19
    return p
def rail(p, plain=False):
    """the flyer's corner sweep running down into a narrow band, with the clinic's name; plain = band only, on album pages"""
    f = (lambda d: d) if p.left else (lambda d: W-d)
    q = lambda *a: ' '.join(f'{f(a[k]):.2f} {a[k+1]:.2f}' for k in range(0, len(a), 2))
    p.raw(f"<svg class='a' style='left:-{B}mm;top:-{B}mm;width:{W+2*B}mm;height:{H+2*B}mm' viewBox='-{B} -{B} {W+2*B} {H+2*B}'>"
          + (f"<path d='M {q(-4,-4)} L {q(9.5,-4)} L {q(9.5,H+4)} L {q(-4,H+4)} Z' fill='{T}'/><path d='M {q(11.3,-4)} L {q(11.3,H+4)}' fill='none' stroke='{G}' stroke-width='.45'/></svg>" if plain else
          f"<path d='M {q(-4,-4)} L {q(34,-4)} C {q(17,-1.5, 9.5,5, 9.5,29)} L {q(9.5,H+4)} L {q(-4,H+4)} Z' fill='{T}'/>"
          f"<path d='M {q(40,-4)} C {q(20,-.5, 11.3,6, 11.3,29)} L {q(11.3,H+4)}' fill='none' stroke='{G}' stroke-width='.45'/></svg>"))
    s = 'left' if p.left else 'right'
    p.raw(f"<img class='a' src='{MW}' style='{s}:1.4mm;top:4mm;width:9mm;height:9mm'>")
    p.raw(f"<div class='a' dir='ltr' style='{s}:0;top:60mm;width:9.5mm;height:90mm;display:flex;align-items:center;justify-content:center'>"
          f"<span style='writing-mode:vertical-rl;{'transform:rotate(180deg);' if p.left else ''}font-family:Quest;font-size:8.5pt;letter-spacing:.9mm;color:#fff;white-space:nowrap'>ZOOM DENTAL CLINIC</span></div>")
def title(p, t):
    p.tx(p.m, 10 if p.ar else 12.2, CW, 26 if p.ar else 22, 800 if p.ar else 700, T, t, 1.3 if p.ar else 1.2, 'white-space:nowrap;')
    p.box(p.m, 27.5, 24, .8, f'background:{G}')
def sweep(p, y, a, side='below', fill='none', stroke=None, sw=0, op=1):
    """one curve across the open spread; each page shows its half"""
    o = 0 if p.left else -W
    d = f'M {o-4} {y+a} C {o+58} {y-a*1.05} {o+100} {y-a*1.0} {o+148} {y} S {o+238} {y+a*1.05} {o+300} {y-a}'
    e = H+4 if side == 'below' else -4
    if side != 'line': d += f' L {o+300} {e} L {o-4} {e} Z'
    st = f"stroke='{stroke}' stroke-width='{sw}'" if stroke else ''
    p.raw(f"<svg class='a' style='left:-{B}mm;top:-{B}mm;width:{W+2*B}mm;height:{H+2*B}mm' viewBox='-{B} -{B} {W+2*B} {H+2*B}'><path d='{d}' fill='{fill}' fill-opacity='{op}' {st}/></svg>")
def shot(p, img, st, y, w, ratio, t=None):
    """whole photo, square corners, name underneath"""
    h = w/ratio; p.pic(img, st, y, w, h)
    if t: p.tx(st, y+h+1.3, w, 11.5 if p.ar else 10, 700 if p.ar else 600, D, t, 1.35, 'white-space:nowrap;')
def hexa(p, cx, cy, r, inner, w, fill='#fff', stroke=T, sw=.5):
    """the flyer's hexagon; cx from the reading-start edge, inner = markup w mm wide"""
    x = W-cx if p.ar else cx
    p.raw(f"<svg class='a' style='left:{x-r}mm;top:{cy-r-1}mm;width:{2*r}mm;height:{2*r+2}mm' viewBox='{-r} {-r-1} {2*r} {2*r+2}'><polygon points='{FL.HEX(0,0,r)}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' stroke-linejoin='round'/></svg>")
    if inner: p.raw(f"<div class='a' style='left:{x-w/2}mm;top:{cy-w/2}mm;width:{w}mm;height:{w}mm;display:flex;align-items:center;justify-content:center'>{inner}</div>")

def cover(c, ar):
    """front and back cover are one picture: two photos meeting at the spine between the same two curves"""
    p = page(1, ar); w = W+B; y = 84
    # the other cover's photo continues past the spine, so a shifted fold never shows white
    p.raw(f"<div class='a' style='left:{W if p.left else -w}mm;top:{y}mm;width:{w}mm;height:{w*.75}mm;background:{ph('hx_lobby_tv_on' if ar else 'hx_reception_full')} 0 0/100% 100% no-repeat'></div>")
    p.raw(f"<div class='a' style='left:{-B if p.left else 0}mm;top:{y}mm;width:{w}mm;height:{w*.75}mm;background:{ph('hx_reception_full' if ar else 'hx_lobby_tv_on')} 0 0/100% 100% no-repeat'></div>")
    sweep(p, 88.5, 4.5, 'above', fill='#fff'); sweep(p, 88.5, 4.5, 'line', stroke=G, sw=.9)
    sweep(p, 190, -5, fill='#fff'); sweep(p, 191.4, -5, fill=T)
    p.raw(FL.corner(not p.left))
    p.raw(FL.lockup(W/2, 5, .86, MK, tag=ar))
    for i, t in enumerate(c['cover']):
        p.tx(8, (53.6 if ar else 51.5) + i*(12.6 if ar else 12.4), W-16, 31 if ar else 29, 900 if ar else 700, T, t, 1.2 if ar else 1.15, 'white-space:nowrap;text-align:center;')
    p.tx(8, 198.5, W-16, 14 if ar else 12, 700 if ar else 600, '#fff', c['cover_sub'], 1.3, 'text-align:center;')
    return p

def s1_photo(c, ar):
    """the entrance as wide as the page"""
    p = page(2, ar)
    p.raw(f"<div class='a' style='left:{-B}mm;top:26mm;width:{W+2*B}mm;height:{W+2*B}mm;background:{ph('hx_entrance')} 0 0/100% 100% no-repeat'></div>")
    sweep(p, 178, 5, fill=TL); sweep(p, 181, 5, fill=T)
    p.raw(FL.corner(not p.left))
    p.tx(20, 7 if ar else 8.6, W-40, 26 if ar else 22, 800 if ar else 700, T, c['rooms']['entrance'], 1.3, 'white-space:nowrap;text-align:center;')
    p.tx(12, 189, W-24, 13 if ar else 11, 700 if ar else 600, '#fff', '<br>'.join(c['addr']), 1.45, 'text-align:center;')
    return p

def s1_letter(c, ar):
    p = page(3, ar)
    title(p, c['hello'])
    body = ''.join(f"<p style='margin:0 0 3.2mm;{'font-weight:800;color:'+T if i==0 else ''}'>{t}</p>" for i, t in enumerate(c['letter']))
    body += f"<p style='margin:9mm 0 0'>{c['sign'][0]}<br><b style='color:{T};font-size:1.15em'>{c['sign'][1]}</b></p>"
    p.tx(p.m, Y0+1, CW, 14 if ar else 12.2, 500, '#24474C', body, 1.7 if ar else 1.6)
    sweep(p, 178, 5, fill=TL); sweep(p, 181, 5, fill=T)
    rail(p)
    p.tx(p.m, 186.5, CW, 12.5 if ar else 11, 800 if ar else 700, '#fff', c['docs_h'], 1.4)
    p.tx(p.m, 194.5 if ar else 194, CW, 12.5 if ar else 10, 600, '#fff', f"<span style='color:#E6C887;padding:0 1.4mm'>|</span>".join(f"<span style='white-space:nowrap'>{x}</span>" for x in c['docs']), 1.5, 'white-space:nowrap;')
    return p

SERV = [f'services-{k}-{i}' for k in 'ab' for i in range(1, 7)]      # same order as content.serv
def s2_list(c, ar):
    p = page(4, ar); rail(p); title(p, c['serv_h'])
    cw, rh, r = CW/3, 40.6, 14
    for i, t in enumerate(c['serv']):
        st, y = p.m + i%3*cw, Y0 + i//3*rh; mid = st+cw/2
        hexa(p, mid, y+r, r, '', 0, '#E4F0F2')
        w, h = art.fit(SERV[i], 20.5, 17.2 if i in (0, 1, 3, 4, 6) else 18.6)
        p.art(SERV[i], mid-w/2, y+r-h/2, w, gain=1.0 if i < 6 else 1.05)
        t = t.replace(' و ', ' و\u00a0').replace('Root canal ', 'Root canal<br>').replace('E-max', "<span style='white-space:nowrap'>E-max</span>")
        p.tx(st+.4, y+2*r+.9, cw-.8, 11.3 if ar else 9.8, 800 if ar else 600, D, t, 1.22, 'text-align:center;text-wrap:balance;')
    return p

# ---- the album: one photo as wide as the page ending in a curve, a second one with two round corners, a title and one line.
def leaf(p, img, st, y, w, ratio, t, flip=False, r=19):
    """photo with two opposite round corners and the same shape in gold behind it; name underneath"""
    h = w/ratio; x = W-st-w if p.ar else st; q = f'{r}mm 1.5mm' if not flip else f'1.5mm {r}mm'
    d = -2 if flip else 2
    p.raw(f"<div class='a' style='left:{x+d}mm;top:{y+2}mm;width:{w}mm;height:{h}mm;box-sizing:border-box;border:.6mm solid {G};border-radius:{q}'></div>"
          f"<div class='a' style='left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm;border-radius:{q};background:{ph(img)} 0 0/100% 100% no-repeat'></div>")
    if t: p.tx(st, y+h+3, w, 11.5 if p.ar else 10, 700 if p.ar else 600, D, t, 1.35, 'white-space:nowrap;')
def words(p, st, y, w, h, t):
    ar = p.ar
    p.box(st, y, 16, .9, f'background:{G}')
    p.tx(st, y+3.5, w, 12.5 if ar else 10.8, 500, '#24474C', f"<b style='display:block;font-weight:{800 if ar else 700};font-size:{21 if ar else 17}pt;line-height:1.25;color:{T};margin-bottom:2mm'>{h}</b>{t}", 1.6)
def wide(i, c, ar, big, small, key):
    """page 6: large photo on top. page 7: at the foot. The same ribbon runs through both."""
    p = page(i, ar); top = i == 6; h = (W+2*B)*.75; k = c['rooms']; tt, tx = c['album'][key]
    p.raw(f"<div class='a' style='left:{-B}mm;top:{-B if top else H+B-h}mm;width:{W+2*B}mm;height:{h}mm;background:{ph(big)} 0 0/100% 100% no-repeat'></div>")
    sweep(p, 105, 8, 'below' if top else 'above', fill='#fff')
    sweep(p, 105, 8, 'line', stroke=T, sw=3); sweep(p, 107.6 if top else 102.4, 8, 'line', stroke=G, sw=.6)
    w = 80; y = 128 if top else 14; m = 12
    if top: leaf(p, small[0], W-m-w, y, w, 4/3, k[small[1]]); words(p, m, y, W-2*m-w-7, tt, tx)
    else:   leaf(p, small[0], m, y, w, 4/3, k[small[1]], True); words(p, m+w+7, y, W-2*m-w-7, tt, tx)
    return p
def s2_photo(c, ar):
    """waiting rooms: the sofa photo runs off the outer corner of the page"""
    p = page(5, ar); s = 119; x = -B if ar else W+B-s; tt, tx = c['album']['wait']
    q = '0 0 34mm 0' if ar else '0 0 0 34mm'
    for g, col in ((3.9, G), (3.3, '#fff'), (2.6, T)):
        p.raw(f"<div class='a' style='left:{x-(0 if ar else g)}mm;top:{-B}mm;width:{s+g}mm;height:{s+g}mm;border-radius:{q.replace('34', str(34+g))};background:{col}'></div>")
    p.raw(f"<div class='a' style='left:{x}mm;top:{-B}mm;width:{s}mm;height:{s}mm;border-radius:{q};background:{ph('hx_waiting')} 0 0/100% 100% no-repeat'></div>")
    r = 7
    for j, f in enumerate((T, '#E3F0F2', '#E3F0F2')):
        hexa(p, 12+(j%2)*(r*.866+.6), 19+j*(1.5*r+1), r, f"<img src='{MW}' style='width:100%'>" if j == 0 else '', 7.5, f, f)
    leaf(p, 'hx_waiting_tv_smile_dec24_original', 12, 126, 56, 3/4, None, not ar, 17)
    words(p, 78, 134, 58, tt, tx)
    return p
def s3_a(c, ar):
    return wide(6, c, ar, 'hx_treatment_green_dec6', ('hx_treatment_yellow_dec6', 'room'), 'treat')
def s3_b(c, ar):
    return wide(7, c, ar, 'hx_treatment_wide', ('hx_office_dec6', 'office'), 'last') if ar else \
           wide(7, c, ar, 'hx_office_wide', ('hx_equipment_wide', 'room'), 'last')

def s4_care(c, ar):
    p = page(8, ar); title(p, c['ster'])
    sweep(p, 170, 7, fill=T, op=.3); sweep(p, 174, 7, fill=T)
    leaf(p, 'hx_sterilisation_clean', 18, Y0, 122, 1, None, False, 24)
    rail(p)
    for i, t in enumerate(c['care']):
        cw = CW/4; st = p.m+i*cw
        p.box(st+cw/2-5, 179.5, 10, 10, '', FL.care_icon(i, '#fff'))
        p.tx(st+.3, 191, cw-.6, 10.5 if ar else 9, 700 if ar else 600, '#fff', t, 1.2, 'text-align:center;text-wrap:balance;')
        if i: p.box(st-.1, 181, .25, 18, 'background:#fff;opacity:.4')
    return p

def pay_marks(h):
    pay = R/'assets/pay'
    visa = re.search(r'<path.*?/>', (pay/'visa.svg').read_text())[0].replace('<path', "<path fill='#1434CB'")
    return (f"<img src='{d64(pay/'instapay.png','image/png')}' style='height:{h*.62}mm;display:block'>"
            f"<svg viewBox='0 7.9 24 8.2' style='height:{h*.8}mm;display:block'>{visa}</svg>"
            f"<svg viewBox='0 0 32 20' style='height:{h*1.15}mm;display:block'><circle cx='10' cy='10' r='10' fill='#EB001B'/><circle cx='22' cy='10' r='10' fill='#F79E1B'/><path d='M16 2 a10 10 0 0 1 0 16 a10 10 0 0 1 0 -16z' fill='#FF5F00'/></svg>")

def s4_how(c, ar):
    p = page(9, ar); title(p, c['how_h'])
    dy, r = 42, 16.5
    p.box(p.m+r*.866-.25, Y0+r, .5, 2*dy, f'background:{G}')
    for i, (a, b) in enumerate(c['how']):
        cy = Y0+1+r+i*dy; n = '١٢٣'[i] if ar else str(i+1)
        p.box(p.m, cy-r-2, 2*r*.866, 2*r+4, 'background:#fff')
        hexa(p, p.m+r*.866+.3, cy, r, FL.how_icon(i), 15.5, T)
        s = p.m+36
        p.tx(s, cy-(14 if ar else 13), CW-36, 17 if ar else 14.5, 800 if ar else 700, T, f"<span style='color:{G}'>{n}</span>&ensp;{a}", 1.4, 'white-space:nowrap;')
        p.tx(s, cy-(3.4 if ar else 4), CW-36, 12.5 if ar else 10.5, 500, '#24474C', b, 1.55)
    sweep(p, 170, 7, fill=T, op=.3); sweep(p, 174, 7, fill=T)
    rail(p)
    p.box(p.m, 182, CW, 15, 'background:#fff;border-radius:7.5mm;box-sizing:border-box;padding:0 6.5mm;display:flex;align-items:center;justify-content:space-between',
          f"<b style='font-size:{13 if ar else 11}pt;font-weight:800;color:{T}'>{c['pay_h']}</b>" + pay_marks(6.6))
    return p

def qr(url):
    q = segno.make(url, error='m'); n = q.symbol_size(border=0)[0]
    return f"<svg viewBox='0 0 {n} {n}' shape-rendering='crispEdges' style='width:100%;display:block'><path d='" + ''.join(
        f'M{x} {y}h1v1h-1z' for y, r in enumerate(q.matrix) for x, v in enumerate(r) if v) + "' fill='#000'/></svg>", n
QL = 'https://zoom-dental-links.zoomdentalcliniccairo.workers.dev/?src=brochure'

def centre(c, ar):
    """Half of the centre spread. The spine is the reading END edge on both halves."""
    p = page(10, ar); sx = 0 if ar else W                    # physical x of the spine
    sweep(p, 118, 8, fill=T, op=.3); sweep(p, 122, 8, fill=T)
    # the entrance, whole, across the spine
    p.raw(f"<div class='a' style='left:{sx-52}mm;top:8mm;width:104mm;height:104mm;box-sizing:border-box;border:.9mm solid {T};border-radius:4mm;background:#fff'></div>"
          f"<div class='a' style='left:{sx-50}mm;top:10mm;width:100mm;height:100mm;border-radius:2.4mm;background:{ph('hx_entrance')} 0 0/100% 100% no-repeat'></div>")
    rail(p)
    p.tx(p.m, 10 if ar else 12.2, 76, 26 if ar else 22, 800 if ar else 700, T, c['meet_h'].replace(' ', '<br>', 1) if ar else 'Meet us at<br>the clinic', 1.3 if ar else 1.2)
    p.box(p.m, 40 if ar else 35, 24, .8, f'background:{G}')
    p.tx(p.m, 47 if ar else 43, 76, 11.8 if ar else 10, 700, D, '<br>'.join(c['addr']), 1.7, 'white-space:nowrap;')
    p.tx(p.m, 62.5 if ar else 57, 72, 11.5 if ar else 9.6, 500, '#24474C', c['near'], 1.6)
    url = QL if ar else BB.QR_MAPS
    s, n = qr(url)
    p.box(p.m, 144, 32, 32, 'background:#fff;border-radius:3mm;box-sizing:border-box;padding:3mm', s)
    p.tx(p.m-7, 177.5, 46, 10.5 if ar else 9, 700, '#fff', c['qr'] if ar else c['qrm'], 1.4, 'text-align:center;white-space:nowrap;')
    p.raw(f"<div class='a' style='left:{sx-82}mm;top:134mm;width:164mm;height:50.6mm;border-radius:3.4mm;overflow:hidden;direction:ltr;box-shadow:0 0 0 .8mm #fff'>"
          f"<div style='zoom:{164/25.4*96/BB.MAP_W}'>{MAP}</div></div>")
    # contacts in the flyer's white bar
    r = lambda ic, t: f"<span style='display:inline-flex;align-items:center;gap:1.8mm;white-space:nowrap'>{ic}<span dir='ltr'>{t}</span></span>"
    items = [r(FP.svg_whatsapp(23), '010 1943 3676'), r(FP.svg_phone(23), '010 9241 9234')] if ar else \
            [r(FP.svg_instagram(17).replace('#fff', T).replace('#FFFFFF', T), 'zoom_dental_clinic_cairo'), "<span dir='ltr'>zoomdentalcliniccairo@gmail.com</span>"]
    p.box(p.m, 190, CW, 11.5, f'background:#fff;border-radius:6mm;box-sizing:border-box;padding:0 3mm;display:flex;align-items:center;justify-content:{"space-around" if ar else "space-between"};color:{T};font-family:Mont;font-weight:700;font-size:{13 if ar else 9}pt', ''.join(items))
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
