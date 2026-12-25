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

FONT += ''.join(f"@font-face{{font-family:{n};font-weight:{w};src:url({d64(R/f'assets/fonts/{f}','font/woff2')})}}" for n, w, f in (
    ('Cairo', 300, 'cairo-arabic-300-normal.woff2'), ('Mont', 300, 'montserrat-latin-300-normal.woff2'), ('Mont', 400, 'montserrat-latin-400-normal.woff2')))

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

# ---- v6. Every opening is ONE composition, 296 x 210 mm, drawn in reading direction: s = mm from the outer edge where reading starts.
# Cream paper, light titles, one dominant photo, one tapering curve taken from the ring of the logo.
INK = '#24474C'; M = 14                                                      # text margin
class Spread:
    def __init__(s, ar, i=None):
        s.ar = ar; s.a, s.b = P(ar, C), P(ar, C); s.n = 0                   # a is read first
    def _put(s, x, w, make):
        """x = physical mm in the opening; drawn on each page it touches"""
        for p, off in ((s.a, W if s.ar else 0), (s.b, 0 if s.ar else W)):
            if x < off+W+B and x+w > off-B: p.raw(make(x-off))
    def X(s, st, w): return 2*W-st-w if s.ar else st
    def photo(s, n, st, y, w, h):
        s._put(s.X(st, w), w, lambda x: f"<div class='a' style='left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm;background:{ph('g_'+n)} 0 0/100% 100% no-repeat'></div>")
    def text(s, st, y, w, pt, wt, col, t, lh=1.5, css=''):
        s._put(s.X(st, w), w, lambda x: f"<div class='a' style='left:{x}mm;top:{y}mm;width:{w}mm;font-size:{pt}pt;font-weight:{wt};color:{col};line-height:{lh};{css}'>{t}</div>")
    def title(s, st, y, w, t): s.text(st, y, w, 31 if s.ar else 28, 400 if s.ar else 300, D, t, 1.2 if s.ar else 1.12, '' if s.ar else 'letter-spacing:-.2mm;')
    def lead(s, st, y, w, t): s.text(st, y, w, 13 if s.ar else 11, 400, INK, t, 1.65 if s.ar else 1.55)
    def cap(s, st, y, w, t, end=False): s.text(st, y, w, 11 if s.ar else 9.5, 600 if s.ar else 500, T, t, 1.3, 'white-space:nowrap;'+('text-align:end;' if end else ''))
    def line(s, st, y, w, col=G, t=.25): s._put(s.X(st, w), w, lambda x: f"<div class='a' style='left:{x}mm;top:{y}mm;width:{w}mm;height:{t}mm;background:{col}'></div>")
    def curve(s, pts, th, gold=1.6, close=None, under=C):
        """tapering band through 4 bezier points (start, 2 handles, end), th mm at its thickest; a gold hair runs beside it"""
        f = (lambda q: (2*W-q[0], q[1])) if s.ar else (lambda q: q)
        g = lambda q, dy=0: '%.2f %.2f' % (f(q)[0], f(q)[1]+dy)
        a, b, c, d = pts; k = th*4/3; s.n += 1; i = f"c{'a' if s.ar else 'e'}{s.n}{int(a[1])}"
        band = f"M {g(a)} C {g(b,-k/2)} {g(c,-k/2)} {g(d)} C {g(c,k/2)} {g(b,k/2)} {g(a)} Z"
        hair = f"M {g(a)} C {g(b,-k/2-gold)} {g(c,-k/2-gold)} {g(d)} C {g(c,-k/2-gold+.55)} {g(b,-k/2-gold+.55)} {g(a)} Z"
        fill = '' if not close else f"<path d='M {g(a)} C {g(b)} {g(c)} {g(d)} L {g((d[0], close))} L {g((a[0], close))} Z' fill='{under}'/>"
        x0, x1 = (0, 1) if not s.ar else (1, 0)
        svg_ = (f"<defs><linearGradient id='{i}' x1='{x0}' x2='{x1}'><stop offset='0' stop-color='{D}'/><stop offset='.55' stop-color='{T}'/><stop offset='1' stop-color='#2B93A3'/></linearGradient></defs>"
                f"{fill}<path d='{band}' fill='url(#{i})'/><path d='{hair}' fill='{G}'/>")
        s._put(-B, 2*W+2*B, lambda x: f"<svg class='a' style='left:{x}mm;top:-{B}mm;width:{2*W+2*B}mm;height:{H+2*B}mm' viewBox='-{B} -{B} {2*W+2*B} {H+2*B}'>{svg_}</svg>")
    def pages(s): return [s.a, s.b]

def covers():
    """both covers flat: Arabic front on the left, English front on the right. One band runs from the right page down into the left one."""
    s = Spread(False)
    s.photo('lobby', W-1.5, -B, 156, 117); s.photo('reception', -7, 97, 156, 117)
    # the fold: each photo stops on its own page
    s.a.h = [x for x in s.a.h if 'g_lobby' not in x]; s.b.h = [x for x in s.b.h if 'g_reception' not in x]
    up = "M -4 103 C 62 88, 112 96, 148 104 S 236 124, 300 106"
    def svg_(x, clip): return f"<svg class='a' style='left:{x}mm;top:-{B}mm;width:{2*W+2*B}mm;height:{H+2*B}mm' viewBox='-{B} -{B} {2*W+2*B} {H+2*B}'>{clip}</svg>"
    grad = lambda i: f"<defs><linearGradient id='{i}' x1='0' x2='1'><stop offset='0' stop-color='#2B93A3'/><stop offset='.5' stop-color='{T}'/><stop offset='1' stop-color='{D}'/></linearGradient></defs>"
    band = lambda i: grad(i)+f"<path d='M -4 101.6 C 62 85, 112 88, 148 97 S 236 121.5, 300 104.6 L 300 106.6 C 236 131, 184 122, 148 111 S 62 91, -4 103.4 Z' fill='url(#{i})'/><path d='M -4 100.4 C 62 83.2, 112 86, 148 95 S 236 119.8, 300 103.2 L 300 103.5 C 236 120.4, 184 104.8, 148 95.7 S 62 83.9, -4 100.7 Z' fill='{G}'/>"
    s.a.raw(svg_(-B, f"<path d='{up} L 300 -4 L -4 -4 Z' fill='{C}'/>"+band('ga')))
    s.b.raw(svg_(-B-W, f"<path d='{up} L 300 214 L -4 214 Z' fill='{C}'/>"+band('gb')))
    for p, c, ar, y in ((s.a, AR, True, 6.5), (s.b, EN, False, 132)):
        p.ar = ar; k = .76 if ar else .8
        p.raw(FL.lockup((W-14-15.1) if ar else 14+15.9, y, k, MK, tag=ar))
    s.a.tx(M, 47.8, W-2*M, 33, 500, D, '<br>'.join(AR['cover']), 1.22); s.a.tx(M, 79, 100, 12.5, 600, T, AR['cover_sub'], 1.3)
    s.b.tx(M, 170.5, W-2*M, 28, 400, D, '<br>'.join(EN['cover']), 1.12, 'letter-spacing:-.25mm;'); s.b.tx(M, 196, 120, 10.5, 500, T, EN['cover_sub'], 1.3)
    return s.a, s.b

def sp_entrance(c, ar):
    s = Spread(ar); e = W+B
    s.photo('entrance', -B, H+B-e, e, e)
    s.title(M, 13, 120, c['rooms']['entrance']); s.lead(M, 31 if ar else 29, 120, '<br>'.join(c['addr']))
    st = W+M+4; w = W-2*M-4
    s.title(st, 13, w, c['hello'])
    s.text(st, 38, w, 13.5 if ar else 11.3, 700 if ar else 600, T, c['letter'][0], 1.6)
    s.lead(st, 49 if ar else 48, w, ''.join(f"<p style='margin:0 0 3.4mm'>{t}</p>" for t in c['letter'][1:]))
    s.text(st, 124 if ar else 121, w, 12.5 if ar else 10.6, 400, INK, f"{c['sign'][0]}<br><b style='font-weight:{700 if ar else 600};color:{T}'>{c['sign'][1]}</b>", 1.6)
    s.curve([(st, 160), (st+38, 151), (st+78, 169), (W*2-M, 157)], 2.2, 1.1); s.text(st, 167, w, 11.5 if ar else 9.8, 700 if ar else 600, T, c['docs_h'], 1.4)
    s.text(st, 174.5, w, 13 if ar else 10.8, 400, D, '<br>'.join('&emsp;'.join(f"<span style='white-space:nowrap;display:inline-block;width:{w/2-4}mm'>{x}</span>" for x in c['docs'][k:k+2]) for k in (0, 2)), 1.75)
    return s

def sp_services(c, ar):
    s = Spread(ar); p = s.a
    s.title(M, 13, 120, c['serv_h'])
    cw, y0, rh = 62, 36, 27.2
    for i, t in enumerate(c['serv']):
        st, y = M+i%2*cw, y0+i//2*rh; t = t.replace(' و ', ' و\u00a0').replace('E-max', "<span style='white-space:nowrap'>E-max</span>")
        s.line(st, y, cw-6, '#C9DADC', .2)
        w, h = art.fit(SERV[i], 18, 19); p.ar = ar
        p.art(SERV[i], st+10-w/2, y+rh/2-h/2+.3, w)
        s.b.ar = ar
        s.text(st+22, y+1, cw-29, 12.5 if ar else 10.3, 600 if ar else 500, D, f"<div style='height:{rh-1}mm;display:flex;align-items:center'><span>{t}</span></div>", 1.3)
    k = c['album']; tt, tx = k['wait']; q = 122
    s.photo('sofa', 2*W+B-q, -B, q, q)
    lw = 60; ly = H+B-lw*4/3
    s.photo('lounge', 2*W+B-q, ly, lw, lw*4/3)
    x = 2*W+B-q+lw+7
    s.title(x, 139, 2*W-10-x, tt); s.lead(x, 169 if ar else 164, 2*W-10-x, tx)
    return s

def sp_rooms(c, ar):
    """one large photo across the fold, two half as high beside it, a fourth at the foot; the curve closes the group"""
    s = Spread(ar); g = 3; tot = 2*W+2*B
    hw = (tot-g+g*2/3)/1.5; hh = hw*.75; h2 = (hh-g)/2; w2 = h2*4/3; hb = hh-B; k = c['rooms']; tt, tx = c['album']['treat']
    big, one, two, four = ('green', 'yellow', 'exam', 'office1') if ar else ('yellow', 'green', 'clock', 'office2')
    s.photo(big, 2*W+B-hw, -B, hw, hh); s.photo(one, -B, -B, w2, h2); s.photo(two, -B, hb-h2, w2, h2)
    s.curve([(-B-1, hb+.4), (90, hb-9), (170, hb+7), (2*W+B+1, hb-3.5)], 5, 1.5, close=H+B+1)
    h4 = 53; w4 = h4*4/3; s4 = 2*W+B-w4; s.photo(four, s4, H+B-h4, w4, h4)
    s.title(M, 163, 124, tt); s.lead(M, 183 if ar else 179, 118, tx)
    s.cap(s4-5-56, H-14.5, 56, k['office'], True)
    return s

def sp_care(c, ar):
    s = Spread(ar); e = 138; y0 = H+B-e
    s.title(M, 13, 120, c['ster'])
    s.text(M, 32 if ar else 29.5, 128, 12 if ar else 9.2, 500, T, f"&ensp;<span style='color:{G}'>|</span>&ensp;".join(f"<span style='white-space:nowrap'>{t}</span>" for t in c['care']), 1.6, 'white-space:nowrap;')
    s.photo('steril', W-e, y0, e, e)
    st = W+M+4; w = W-2*M-4
    s.title(st, 13, w, c['how_h'])
    for i, (a, b) in enumerate(c['how']):
        y = 41+i*39; n = '١٢٣'[i] if ar else str(i+1)
        s.line(st, y, w, '#C9DADC', .2)
        s.text(st, y+(1 if ar else 4), 20, 42 if ar else 38, 300, G, n, 1.2)
        s.text(st+22, y+6, w-22, 15.5 if ar else 13, 700 if ar else 600, T, a, 1.35); s.lead(st+22, y+(14.5 if ar else 13.4), w-22, b)
    s.curve([(st, 162), (st+38, 153), (st+78, 171), (W*2-M, 159)], 2.2, 1.1)
    s.text(st, 170, w, 11.5 if ar else 9.8, 700 if ar else 600, T, c['pay_h'], 1.4)
    s.text(st, 179, w, 10, 400, D, f"<div dir='ltr' style='display:flex;gap:9mm;align-items:center;justify-content:{'flex-end' if ar else 'flex-start'}'>{pay_marks(7.4)}</div>")
    return s

SERV = [f'services-{k}-{i}' for k in 'ab' for i in range(1, 7)]      # same order as content.serv

def pay_marks(h):
    pay = R/'assets/pay'
    visa = re.search(r'<path.*?/>', (pay/'visa.svg').read_text())[0].replace('<path', "<path fill='#1434CB'")
    return (f"<img src='{d64(pay/'instapay.png','image/png')}' style='height:{h*.62}mm;display:block'>"
            f"<svg viewBox='0 7.9 24 8.2' style='height:{h*.8}mm;display:block'>{visa}</svg>"
            f"<svg viewBox='0 0 32 20' style='height:{h*1.15}mm;display:block'><circle cx='10' cy='10' r='10' fill='#EB001B'/><circle cx='22' cy='10' r='10' fill='#F79E1B'/><path d='M16 2 a10 10 0 0 1 0 16 a10 10 0 0 1 0 -16z' fill='#FF5F00'/></svg>")

def qr(url):
    q = segno.make(url, error='m'); n = q.symbol_size(border=0)[0]
    return f"<svg viewBox='0 0 {n} {n}' shape-rendering='crispEdges' style='width:100%;display:block'><path d='" + ''.join(
        f'M{x} {y}h1v1h-1z' for y, r in enumerate(q.matrix) for x, v in enumerate(r) if v) + "' fill='#000'/></svg>", n
QL = 'https://zoom-dental-links.zoomdentalcliniccairo.workers.dev/?src=brochure'

def centre(c, ar):
    """Half of the centre opening. The spine is the reading END edge on both halves."""
    p = P(ar, C); sx = 0 if ar else W                        # physical x of the spine
    o = 0 if not ar else -W; e = 103
    p.raw(f"<div class='a' style='left:{sx-e/2}mm;top:9mm;width:{e}mm;height:{e}mm;background:{ph('g_entrance')} 0 0/100% 100% no-repeat'></div>")
    p.raw(f"<svg class='a' style='left:{o-B}mm;top:-{B}mm;width:{2*W+2*B}mm;height:{H+2*B}mm' viewBox='-{B} -{B} {2*W+2*B} {H+2*B}'>"
          f"<path d='M -4 121 C 60 107, 110 112, 148 117 S 236 129, 300 113 L 300 214 L -4 214 Z' fill='{T}'/><path d='M -4 119.6 C 60 105, 110 110, 148 115 S 236 127.4, 300 111.6 L 300 112 C 236 128.2, 186 121, 148 115.7 S 60 105.7, -4 119.9 Z' fill='{G}'/></svg>")
    w = W-e/2-M-4
    p.tx(M, 13, w, 29 if ar else 24, 400 if ar else 300, D, c['meet_h'].replace(' ', '<br>', 1) if ar else 'Meet us at<br>the clinic', 1.25 if ar else 1.12)
    p.tx(M, 47 if ar else 43, w, 12 if ar else 9.8, 600, T, '<br>'.join(c['addr2']), 1.6)
    p.tx(M, 73 if ar else 67, w, 11.5 if ar else 9.4, 400, INK, c['near'], 1.55)
    url = QL if ar else BB.QR_MAPS
    s, n = qr(url)
    p.box(M, 139, 32, 32, 'background:#fff;border-radius:1.2mm;box-sizing:border-box;padding:3mm', s)
    p.tx(M-7, 173, 46, 10.5 if ar else 9, 600, '#fff', c['qr'] if ar else c['qrm'], 1.4, 'text-align:center;white-space:nowrap;')
    p.raw(f"<div class='a' style='left:{sx-86}mm;top:132mm;width:172mm;height:53mm;border-radius:1.2mm;overflow:hidden;direction:ltr;box-shadow:0 0 0 .5mm #fff'>"
          f"<div style='zoom:{172/25.4*96/BB.MAP_W}'>{MAP}</div></div>")
    r = lambda ic, t: f"<span style='display:inline-flex;align-items:center;gap:2mm;white-space:nowrap'>{ic}<span dir='ltr'>{t}</span></span>"
    ic = lambda f, z: re.sub(r'#0A7183|#fff\b|#FFFFFF', lambda m: {'#0a7183': '#fff'}.get(m[0].lower(), T), f(z))
    items = [r(ic(FP.svg_whatsapp, 22), '010 1943 3676'), r(ic(FP.svg_phone, 22), '010 9241 9234')] if ar else \
            [r(FP.svg_instagram(17), 'zoom_dental_clinic_cairo'), "<span dir='ltr'>zoomdentalcliniccairo@gmail.com</span>"]
    p.box(M, 191, W-2*M, 9, f'display:flex;align-items:center;justify-content:{"space-between"};color:#fff;font-family:Mont;font-weight:600;font-size:{15 if ar else 9.4}pt', ''.join(items))
    return p
MAP = BB.map_svg()

def half(c, ar):
    return [p for f in (sp_entrance, sp_services, sp_rooms, sp_care) for p in f(c, ar).pages()] + [centre(c, ar)]
def build():
    ca, ce = covers()
    pages = [ca] + half(AR, True) + half(EN, False)[::-1] + [ce]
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
