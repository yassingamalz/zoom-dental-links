"""Brand elements taken from the approved A5 flyer (front v11), with its own measurements.
The flyer's reference canvas is 1054 px = 148 mm; `U` converts it to mm."""
import base64, functools, io, pathlib, re, sys
import numpy as np
from PIL import Image
F = pathlib.Path(__file__).resolve().parent.parent.parent/'flyer-a5'/'src'
sys.path.insert(0, str(F))
import front_v3 as V
U = 148/1054
W, H, B = 148, 210, 3
RAW = (F/'front_base_v2.html').read_text(encoding='utf-8')

def _uri(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
@functools.lru_cache(None)
def _tag():
    """the flyer's lettering of the Arabic tagline, already thickened as in front v8+"""
    s = V.heavier_wordmark(RAW); i = s.index("<img id='tagimg'"); t = s[i:s.index('>', i)+1]
    g = {k: float(re.search(k+r':([\d.]+)px', t)[1]) for k in ('left', 'top', 'width', 'height')}
    return re.search(r"src='([^']+)'", t)[1], g
@functools.lru_cache(None)
def step_icon(n, col=(255, 255, 255)):
    """the flyer's check-up / diagnosis / treatment icons, one flat colour"""
    im = _icons()[n]
    a = im.getchannel('A'); out = Image.new('RGBA', im.size, col+(0,)); out.putalpha(a)
    out = out.crop(a.getbbox()); out.thumbnail((400, 400), Image.LANCZOS); return _uri(out)
@functools.lru_cache(None)
def _icons():
    r = []
    for m in re.finditer(r"<img src='data:image/png;base64,([A-Za-z0-9+/=]+)' style='max-width:100%;max-height:100%'>", RAW):
        r.append(Image.open(io.BytesIO(base64.b64decode(m[1]))).convert('RGBA'))
    return r[:3]

def lockup(cx, y, k, mark, tag=True):
    """The flyer's stacked logo: disc, ZOOM, DENTAL CLINIC, rule, tagline. cx = centre, y = top, k = 1 is the flyer's size."""
    u = U*k; X = lambda px: cx + (px-832.5)*u; Y = lambda px: y + (px-54)*u
    def line(top, fs, ls, sw, col, t, dx=0):
        return (f"<div class='a' dir='ltr' style='left:{X(660+dx):.3f}mm;top:{Y(top):.3f}mm;width:{345*u:.3f}mm;text-align:center;font-family:Quest;font-size:{fs*u:.3f}mm;"
                f"line-height:{fs*u:.3f}mm;color:{col};letter-spacing:{ls*u:.3f}mm;text-indent:{ls*u:.3f}mm;white-space:nowrap;-webkit-text-stroke:{sw*u:.3f}mm {col};paint-order:stroke fill'>{t}</div>")
    h = f"<img class='a' src='{mark}' style='left:{X(748):.3f}mm;top:{Y(54):.3f}mm;width:{168*u:.3f}mm;height:{168*u:.3f}mm'>"
    h += line(V.ZOOM_TOP, V.ZOOM_FS, V.ZOOM_LS, V.ZOOM_STROKE, V.TEAL if isinstance(V.TEAL, str) else '#0A7183', 'ZOOM', V.ZOOM_DX)
    h += line(308+V.LOCK_DY, 36.76, 1.21, V.DENTAL_STROKE, V.DENTAL_COL, 'DENTAL CLINIC')
    if tag:
        src, g = _tag()
        h += f"<div class='a' style='left:{X(695):.3f}mm;top:{Y(354+V.LOCK_DY):.3f}mm;width:{272*u:.3f}mm;height:{3.5*u:.3f}mm;background:#0A7183'></div>"
        h += f"<img class='a' src='{src}' style='left:{X(g['left']):.3f}mm;top:{Y(g['top']):.3f}mm;width:{g['width']*u:.3f}mm;height:{g['height']*u:.3f}mm'>"
    return h

def corner(right, k=1.0):
    """the flyer's corner sweep; right=True mirrors it to the top right corner"""
    s = 'right' if right else 'left'
    u = 'data:image/png;base64,' + base64.b64encode((F/'assets/wedge.png').read_bytes()).decode()
    return f"<img class='a' src='{u}' style='{s}:-{B}mm;top:-{B}mm;width:{402*U*k:.3f}mm;height:{309*U*k:.3f}mm;{'transform:scaleX(-1)' if right else ''}'>"

WAVE = re.search(r"<path d='M (0\.00 914\.00 C .*?1054\.00 812\.00)", RAW)[1]
def wave(y, flip, side='below', fill='none', stroke=None, sw=0, amp=1.0, op=1):
    """The flyer's wave. y = height in mm of its high end (the right one; the left one when flipped).
    side: the part that is filled, or 'line' for the curve only."""
    n = [float(v) for v in re.findall(r'-?[\d.]+', WAVE)]; pt = [(n[i]*U, y+(n[i+1]-812)*U*amp) for i in range(0, len(n), 2)]
    pt[-2] = (pt[-2][0], pt[-1][1])                                      # level at the high end: mirrored pages join without a point
    (x0, y0), (x1, y1) = pt[0], pt[-1]
    pt0, pt9 = (-B-1, y0+(B+1)*.38*amp), (W+B+1, y1)       # carried on into the bleed
    m = (lambda p: (W-p[0], p[1])) if flip else (lambda p: p)
    f = lambda p: '%.3f %.3f' % m(p)
    d = f'M {f(pt0)} L {f(pt[0])} ' + ' '.join('C '+', '.join(f(p) for p in pt[i:i+3]) for i in range(1, len(pt), 3)) + f' L {f(pt9)}'
    e = H+B+1 if side == 'below' else -B-1
    if side != 'line': d += f' L {f((W+B+1, e))} L {f((-B-1, e))} Z'
    st = f"stroke='{stroke}' stroke-width='{sw}'" if stroke else ''
    return f"<svg class='a' style='left:-{B}mm;top:-{B}mm;width:{W+2*B}mm;height:{H+2*B}mm' viewBox='-{B} -{B} {W+2*B} {H+2*B}'><path d='{d}' fill='{fill}' fill-opacity='{op}' {st}/></svg>"

HEX = lambda cx, cy, r: ' '.join(f'{cx+r*x:.3f},{cy+r*y:.3f}' for x, y in ((0,-1),(.8660,-.5),(.8660,.5),(0,1),(-.8660,.5),(-.8660,-.5)))
def hexagon(photo_uri, cx, cy, r, size):
    """the flyer's photo cell: white gap, teal outline"""
    return (f"<svg class='a' style='left:-{B}mm;top:-{B}mm;width:{W+2*B}mm;height:{H+2*B}mm' viewBox='-{B} -{B} {W+2*B} {H+2*B}'><clipPath id='hx{int(cx)}'><polygon points='{HEX(cx,cy,r)}'/></clipPath>"
            f"<polygon points='{HEX(cx,cy,r+3.6)}' fill='#fff'/><polygon points='{HEX(cx,cy,r+1.9)}' fill='#fff' stroke='#0A7183' stroke-width='1' stroke-linejoin='round'/>"
            f"<image href='{photo_uri}' x='{cx-size/2}' y='{cy-size/2}' width='{size}' height='{size}' clip-path='url(#hx{int(cx)})'/></svg>")
def comb(cells, r=13, col='#fff', op=.22, sw=.4, gold=()):
    """decoration: outlines of the flyer's honeycomb. cells = (column, row) from the cell centred at 0,0 of `at`"""
    at, cells = cells[0], cells[1:]; dx, dy = r*1.7321, r*1.5; o = ''
    for i, (a, b) in enumerate(cells):
        x, y = at[0]+(a+(b % 2)/2)*dx, at[1]+b*dy; g = i in gold
        o += f"<polygon points='{HEX(x, y, r*.93)}' fill='none' stroke='{'#C89E4B' if g else col}' stroke-width='{sw}' stroke-opacity='{1 if g else op}' stroke-linejoin='round'/>"
    return f"<svg class='a' style='left:-{B}mm;top:-{B}mm;width:{W+2*B}mm;height:{H+2*B}mm' viewBox='-{B} -{B} {W+2*B} {H+2*B}'>{o}</svg>"
# care icons, one stroke weight, 48 px grid
def care_icon(n, col='#0A7183'):
    b = ["<path d='M24 40 C10 30.5 6 24 6 17.5 C6 11.8 10.2 8 15 8 C19 8 22.3 10.2 24 13.6 C25.7 10.2 29 8 33 8 C37.8 8 42 11.8 42 17.5 C42 24 38 30.5 24 40 Z'/><path d='M16 21.5 C18 26.5 30 26.5 32 21.5'/>",
         "<circle cx='20.5' cy='20.5' r='14'/><path d='M31 31 L42 42'/><path d='M14 21 L19 26 L27.5 16'/>",
         "<rect x='9' y='9' width='30' height='34' rx='4'/><path d='M18 9 V7.5 C18 6 19 5 20.5 5 H27.5 C29 5 30 6 30 7.5 V12.5 H18 Z'/><path d='M16 22 L18.5 24.5 L22.5 20 M27 22.5 H33 M16 33 L18.5 35.5 L22.5 31 M27 33.5 H33'/>",
         "<path d='M24 5 L39 10.5 V22 C39 32 32.5 39.5 24 43.5 C15.5 39.5 9 32 9 22 V10.5 Z'/><path d='M16.5 24 L22 29.5 L31.5 19'/>"][n]
    return f"<svg viewBox='0 0 48 48' style='width:100%;display:block' fill='none' stroke='{col}' stroke-width='2.6' stroke-linecap='round' stroke-linejoin='round'>{b}</svg>"

def how_icon(n, col='#fff'):
    """get in touch / visit / agree, same stroke as care_icon"""
    b = ["<path d='M9 8 H39 C41.2 8 43 9.8 43 12 V31 C43 33.2 41.2 35 39 35 H22 L12 43 V35 H9 C6.8 35 5 33.2 5 31 V12 C5 9.8 6.8 8 9 8 Z'/><path d='M14 18 H34 M14 25.5 H27'/>",
         "<path d='M24 44 C14 33 8.5 26 8.5 19.5 C8.5 10.9 15.4 4.5 24 4.5 C32.6 4.5 39.5 10.9 39.5 19.5 C39.5 26 34 33 24 44 Z'/><path d='M16.5 20.5 L24 14 L31.5 20.5 M18.5 19.5 V27.5 H29.5 V19.5'/>",
         "<path d='M29 5 H12 C10 5 8.5 6.5 8.5 8.5 V39.5 C8.5 41.5 10 43 12 43 H36 C38 43 39.5 41.5 39.5 39.5 V15.5 Z M29 5 V15.5 H39.5'/><path d='M16 22 H32 M16 28 H25 M17 35.5 L20.5 39 L27 32'/>"][n]
    return f"<svg viewBox='0 0 48 48' style='width:100%;display:block' fill='none' stroke='{col}' stroke-width='2.6' stroke-linecap='round' stroke-linejoin='round'>{b}</svg>"
