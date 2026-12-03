#!/usr/bin/env python3
"""Zoom Dental A5 flyer — BACK side.

Coordinates are reference px on the approved comp (1054 x 1492 = 148 x 210 mm trim).
The corner wedge is the FRONT's wedge asset, flipped horizontally, so the two sides meet
through the same physical corner when the sheet is turned over side to side.
"""
import base64, json, os, pathlib
from footer_parts import footer, nudge

ROOT = pathlib.Path(__file__).resolve().parent
A, F = ROOT / 'assets', ROOT / 'fonts'
REFW, REFH = 1054.0, 1492.0
TRIM_W, TRIM_H = 148.0, 210.0
KX, KY = TRIM_W / REFW, TRIM_H / REFH
TEAL, WHITE, NAVY = '#0A7183', '#FFFFFF', '#33475A'
TAGS = os.environ.get('TAGS', '1') == '1'          # placeholder tags, proof only
HDR = os.environ.get('HDR', 'honey')               # header layout: 'honey' (v5+), or older 'shift'/'left'/'center'
HEAD_LEFT = {'left': 37.0, 'center': 141.7, 'band': 0.0, 'band2': 0.0, 'shift': 147.0, 'honey': 0.0}[HDR]  # headline ink left edge
BAND_H = 150.0                                    # teal header band height (HDR='band')
HEAD_W = 675.0                                    # headline ink width at the enlarged size
GRID_TOP = {'band': 180.0, 'band2': 180.0, 'shift': 184.0}.get(HDR, 224.0)   # photo grid top
TOP_H = 202.0 if HDR in ('left', 'center') else round((609 - GRID_TOP - 14) / 2, 1)   # top-row photo height

# ---- honeycomb gallery (v5+): a regular honeycomb of identical pointy-top cells with an even gap,
# centred on the entrance. HC_STYLE picks the variant:
#   A  centre cell enlarged HC_FEATURE x and drawn on top of the grid; sides filled with brand tints
#   B  all cells the same size; centre marked by a thicker frame; sides filled with brand tints
#   C  as A, but the two left side cells carry the lounge and office photos
# Reference px; the top row runs past the top trim.
import math
HC_STYLE = os.environ.get('HC_STYLE', 'A')
HC_R = 134.0                                     # every grid cell
HC_GAP = 10.0
HC_FEATURE = 1.28                                # centre scale in A and C
HC_CX, HC_BOTTOM = 527.0, 628.0                  # bottom row ends ~60 px above the care title
HC_D = 3 ** 0.5 * HC_R + HC_GAP                  # centre-to-centre, same row
HC_DY = HC_D * 3 ** 0.5 / 2                      # row pitch
HC_CY = HC_BOTTOM - HC_R - HC_DY
TINT, TINT2 = '#D7E9EC', '#0A7183'
# HC_FILL: 'tint' = empty side cells in light teal (v12 look); 'white' = empty side cells white with a
# thin teal outline like the photo cells. The teal cells (one with the logo) stay teal in both.
HC_FILL = os.environ.get('HC_FILL', 'tint')


def _cell(col, row):
    """Grid position: row 0 = entrance row; odd rows are offset half a cell."""
    return HC_CX + (col + (0.5 if row % 2 else 0)) * HC_D, HC_CY + row * HC_DY


# v15: the clinic's real photos (Dec 2026), square-cropped in prep so the subject sits centred and
# the ratio is never distorted (the hexagon then crops a square with 'slice'). The reception photo
# is used twice, in two cells far apart: (-1,-1) and (1,1).
_photos = {(0, 0): 'hx_entrance', (-1, -1): 'hx_reception', (0, -1): 'hx_treatment',
           (-1, 0): 'hx_office', (1, 0): 'hx_waiting_tv', (-1, 1): 'hx_waiting', (0, 1): 'hx_sterilisation',
           (1, 1): 'hx_reception'}
_side = {(-2, -1): 'tint', (-2, 0): 'tint', (2, 0): 'teal', (-2, 1): 'teal-logo',
         (-3, -1): 'tint', (-3, 1): 'tint', (2, 1): 'tint', (2, -1): 'tint', (1, -1): 'tint'}
if HC_STYLE == 'C':
    _side[(-2, -1)] = 'hx_lounge'
    _side[(-2, 1)] = 'hx_office'
# (x, y, radius, kind) — kind is a photo asset name, 'tint', 'teal' or 'teal-logo'; drawn in order
HC_CELLS = [(*_cell(c, r), HC_R, k) for (c, r), k in _side.items()] + \
           [(*_cell(c, r), HC_R, k) for (c, r), k in _photos.items() if (c, r) != (0, 0)] + \
           [(*_cell(0, 0), HC_R * (1 if HC_STYLE == 'B' else HC_FEATURE), 'hx_entrance')]

# ---- Google Maps QR (v14): the clinic's listing, same Place ID as the Google review stand
# (Zoom Dental Clinic (maadi), CID 0x33a9815ed67c250e; review link
#  https://search.google.com/local/writereview?placeid=ChIJGwqoLuI5WBQRDiV81l6BqTM).
# This one opens the place on Maps (directions button), not the review form.
QR_MAPS = 'https://www.google.com/maps/place/?q=place_id:ChIJGwqoLuI5WBQRDiV81l6BqTM'
QR_SIZE = 140.0          # ref px = 19.7 mm; ECC M, version 5, 37 modules -> 0.53 mm per module
QR_WINDOW = (606, 1134, 766, 1292)   # the white panel, for the decode check


def qr_svg(url, size, col='#000'):
    """QR as one vector path, black modules on the white panel (quiet zone = panel margin)."""
    import segno
    m = [list(r) for r in segno.make(url, error='m', micro=False).matrix]
    n = len(m); u = size / n
    d = ''.join(f'M{x * u:.3f} {y * u:.3f}h{u:.3f}v{u:.3f}h-{u:.3f}z'
                for y, row in enumerate(m) for x, v in enumerate(row) if v)
    return (f"<svg width='{size:.2f}' height='{size:.2f}' viewBox='0 0 {size:.2f} {size:.2f}' "
            f"shape-rendering='crispEdges' style='display:block'><path d='{d}' fill='{col}'/></svg>")


FS = json.load(open(ROOT / 'fs.json'))
OFF = json.load(open(ROOT / 'off.json')) if (ROOT / 'off.json').exists() else {}


def b64(p, mime):
    return f"data:{mime};base64,{base64.b64encode(pathlib.Path(p).read_bytes()).decode()}"


def png(n):
    return b64(A / n, 'image/png')


FONTS = ''.join(
    f"@font-face{{font-family:Cairo;font-weight:{w};src:url({b64(F/f'Cairo-{w}.woff2','font/woff2')}) format('woff2');}}"
    for w in (500, 600, 700, 800, 900)) + ''.join(
    f"@font-face{{font-family:Mont;font-weight:{w};src:url({b64(F/f'Mont-{w}.woff2','font/woff2')}) format('woff2');}}"
    for w in (500, 600))

MARK = b64(A / 'zoom-logo-mark.svg', 'image/svg+xml')

# front wave, shifted down 137 px to where the back's band starts
FRONT_WAVE = [(0, 914), (100, 876), (200, 859), (300, 858), (400, 870), (500, 885),
              (600, 896), (700, 893), (800, 878), (900, 850), (1000, 822), (1054, 812)]
WAVE = [(x, y + 137) for x, y in FRONT_WAVE if x <= 900] + \
       [(955, 978), (995, 958), (1018, 920), (1030, 820), (1042, 795), (1054, 782)]

ADDRESS = 'ق٧٢٠٥ المجاورة السابعة- المعراج السفلي-المعادي-القاهرة'
HANDLE = 'zoom_dental_clinic_cairo'
PHONES = ['010 9241 9234', '010 1943 3676', '011 5222 5589', '012 2447 1397']


def catmull(pts):
    p = [pts[0]] + list(pts) + [pts[-1]]
    d = f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C {c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}"
    return d


# ---------------------------------------------------------------- icons ------
def ico(body, size, stroke=TEAL, sw=3.2, fill='none'):
    return (f"<svg viewBox='0 0 48 48' width='{size}' height='{size}' fill='{fill}' "
            f"stroke='{stroke}' stroke-width='{sw}' stroke-linecap='round' "
            f"stroke-linejoin='round'>{body}</svg>")


ICON_SHIELD = ("<path d='M24 5 L39 10.5 V22 C39 32 32.5 39.5 24 43.5 C15.5 39.5 9 32 9 22 V10.5 Z'/>"
               "<path d='M16.5 24 L22 29.5 L31.5 19'/>")
ICON_TOOTH = ("<path d='M16 7 C10.5 7 7.5 11.5 7.5 16.5 C7.5 22.5 10.8 25.5 12 31.5 "
              "C13.2 37.5 14 42.5 17 42.5 C20.2 42.5 20.3 36.5 21.3 32.5 C22 29.6 22.9 28.3 24 28.3 "
              "C25.1 28.3 26 29.6 26.7 32.5 C27.7 36.5 27.8 42.5 31 42.5 C34 42.5 34.8 37.5 36 31.5 "
              "C37.2 25.5 40.5 22.5 40.5 16.5 C40.5 11.5 37.5 7 32 7 C28.8 7 27 9 24 9 "
              "C21 9 19.2 7 16 7 Z'/>")
ICON_SEARCH = "<circle cx='20.5' cy='20.5' r='12.5'/><path d='M29.6 29.6 L41 41' stroke-width='4.6'/>"
ICON_PERSON = "<circle cx='24' cy='15.5' r='8.5'/><path d='M8.5 42 C8.5 33 15.5 27 24 27 C32.5 27 39.5 33 39.5 42'/>"


def svg_whatsapp(size):
    return (f"<svg viewBox='0 0 32 32' width='{size}' height='{size}'>"
            f"<circle cx='16' cy='16' r='16' fill='{TEAL}'/>"
            f"<path fill='#fff' d='M16.02 6.6c-5.16 0-9.35 4.19-9.35 9.35 0 1.65.43 3.26 1.26 4.68L6.5 25.4l4.92-1.29a9.3 9.3 0 0 0 4.6 1.2h.01c5.16 0 9.35-4.19 9.35-9.35s-4.2-9.36-9.36-9.36zm0 17.15h-.01a7.77 7.77 0 0 1-3.96-1.08l-.28-.17-2.92.77.78-2.85-.19-.29a7.75 7.75 0 0 1-1.19-4.14c0-4.29 3.49-7.78 7.78-7.78 2.08 0 4.03.81 5.5 2.28a7.73 7.73 0 0 1 2.27 5.5c0 4.3-3.49 7.76-7.78 7.76zm4.27-5.82c-.23-.12-1.38-.68-1.6-.76-.21-.08-.37-.12-.52.12s-.6.76-.73.91c-.14.16-.27.18-.5.06a6.36 6.36 0 0 1-1.87-1.16 7.06 7.06 0 0 1-1.3-1.61c-.13-.23-.01-.36.1-.48.11-.11.24-.28.35-.42.12-.14.16-.24.24-.4.08-.16.04-.3-.02-.42-.06-.12-.52-1.27-.72-1.73-.19-.46-.38-.4-.52-.4l-.45-.01c-.15 0-.4.06-.61.3-.21.23-.8.78-.8 1.91s.82 2.22.94 2.37c.12.16 1.62 2.47 3.92 3.46.55.24.97.38 1.3.48.55.18 1.05.15 1.44.09.44-.06 1.38-.56 1.57-1.1.19-.55.19-1.01.14-1.11-.06-.1-.21-.16-.44-.28z'/></svg>")


def svg_instagram(size):
    return (f"<svg viewBox='0 0 24 24' width='{size}' height='{size}' fill='none' stroke='#fff' stroke-width='1.7'>"
            f"<rect x='2.6' y='2.6' width='18.8' height='18.8' rx='5.4'/><circle cx='12' cy='12' r='4.6'/>"
            f"<circle cx='17.4' cy='6.6' r='1.15' fill='#fff' stroke='none'/></svg>")


def svg_pin(size, col='#fff'):
    return (f"<svg viewBox='0 0 24 24' width='{size}' height='{size}'><path fill='{col}' "
            f"d='M12 2.2c-3.9 0-7.05 3.15-7.05 7.05 0 5.05 6.3 12 6.57 12.3a.64.64 0 0 0 .96 0c.27-.3 "
            f"6.57-7.25 6.57-12.3C19.05 5.35 15.9 2.2 12 2.2zm0 10.4a3.36 3.36 0 1 1 0-6.72 3.36 3.36 0 0 1 0 6.72z'/></svg>")


def build(bleed_mm=0.0, marks_mm=0.0):
    B, BY = bleed_mm / KX, bleed_mm / KY
    M, MY = marks_mm / KX, marks_mm / KY
    OX, OY = B + M, BY + MY
    PW, PH = REFW + 2 * OX, REFH + 2 * OY
    page_w = TRIM_W + 2 * bleed_mm + 2 * marks_mm
    page_h = TRIM_H + 2 * bleed_mm + 2 * marks_mm

    def X(v): return v + OX
    def Y(v): return v + OY

    def box(x, y, w=None, h=None, extra=''):
        s = f"position:absolute;left:{X(x):.2f}px;top:{Y(y):.2f}px;"
        if w is not None: s += f"width:{w:.2f}px;"
        if h is not None: s += f"height:{h:.2f}px;"
        return s + extra

    def text(id_, x, y, txt, fam, wt, size, col, align='c', rtl=True, ls=None):
        """Anchor x is the centre (c), right edge (r) or left edge (l) of the line."""
        dx, dy = OFF.get(id_, (0.0, 0.0))
        tx = {'c': '-50%', 'r': '-100%', 'l': '0'}[align]
        return (f"<div id='{id_}' style='{box(x + dx, y + dy)}transform:translateX({tx});"
                f"white-space:nowrap;font-family:{fam};font-weight:{wt};font-size:{size:.2f}px;"
                f"line-height:{size*1.25:.2f}px;color:{col};{'direction:rtl;' if rtl else ''}"
                f"{f'letter-spacing:{ls}px;' if ls else ''}'>{txt}</div>")

    def tag(x, y, label='PLACEHOLDER'):
        if not TAGS:
            return ''
        return (f"<div style='{box(x, y)}background:{NAVY};color:#fff;font-family:Mont;font-weight:600;"
                f"font-size:11px;letter-spacing:1px;padding:3px 8px;border-radius:4px;z-index:9'>{label}</div>")

    P = [f"<div style='position:absolute;inset:0;background:{WHITE}'></div>"]

    # --- corner wedge: the front's asset, mirrored, anchored to the top-right page corner
    if HDR == 'band2':
        # --- teal band, headline right-aligned to the grid, white sparkles on the left
        P.append(f"<div style='position:absolute;left:0;top:0;width:{PW:.2f}px;height:{Y(BAND_H):.2f}px;"
                 f"background:{TEAL}'></div>")
        # white sparkles at the headline's left end, front orientation
        P.append(f"<img src='{png('sparkles_white.png')}' style='{box(1017 - HEAD_W - 26 - 88, 22, 88, 72)}'>")
        P.append(text('head', 1017, 0, 'اتعرّف على عيادتنا', 'Cairo', 900, FS['head'], WHITE, 'r'))
    elif HDR == 'band':
        # --- header as a full-bleed teal band, white headline flanked by thin rules
        P.append(f"<div style='position:absolute;left:0;top:0;width:{PW:.2f}px;height:{Y(BAND_H):.2f}px;"
                 f"background:{TEAL}'></div>")
        for x in (527 - HEAD_W / 2 - 24 - 92, 527 + HEAD_W / 2 + 24):
            P.append(f"<div style='{box(x, BAND_H / 2 - 1.5, 92, 3)}background:#fff;border-radius:2px'></div>")
        P.append(text('head', 527, 0, 'اتعرّف على عيادتنا', 'Cairo', 900, FS['head'], WHITE, 'c'))
    elif HDR == 'honey':
        P.append(honeycomb(OX, OY, PW, PH))      # no corner wedge in the honeycomb layout
    else:
        P.append(f"<img src='{png('wedge.png')}' style='{box(REFW - 399, -OY - 3, 402 + OX, 309 + OY)}"
                 f"transform:scaleX(-1)'>")
        if HDR == 'shift':   # sparkles at the headline's left end, front orientation
            P.append(f"<img src='{png('sparkles.png')}' style='{box(HEAD_LEFT - 104, 22, 98, 80)}'>")
        else:
            P.append(f"<img src='{png('sparkles.png')}' style='{box(HEAD_LEFT + HEAD_W + 6, 30, 98, 80)}transform:scaleX(-1)'>")
        P.append(text('head', 689, 0, 'اتعرّف على عيادتنا', 'Cairo', 900, FS['head'], TEAL, 'r'))

    # --- photo grid (older header layouts only)
    G = GRID_TOP
    if HDR == 'honey':
        photos, pills = [], []
    else:
        photos = None
    photos = photos if photos is not None else [('ph_large', 37, G, 476, 609 - G), ('ph_tmid', 527, G, 246, TOP_H),
              ('ph_tright', 787, G, 230, TOP_H), ('ph_bwide', 527, G + TOP_H + 14, 490, 609 - G - TOP_H - 14)]
    for n, x, y, w, h in photos:
        P.append(f"<div style='{box(x, y, w, h)}border-radius:22px;overflow:hidden;"
                 f"background:url({png(n + '.png')}) center/cover no-repeat'></div>")
        P.append(tag(x + 14, y + 12))
    pills = pills if HDR == 'honey' else [('pl', 139, 566, 242, 42, 'منطقة الاستقبال', FS['pl']),
             ('pm', 533, GRID_TOP + TOP_H - 34, 178, 34, 'غرفة العلاج', FS['psm']),
             ('pr', 795, GRID_TOP + TOP_H - 34, 190, 34, 'أحدث الأجهزة', FS['psm']),
             ('pb', 541, 572, 186, 37, 'تعقيم الأدوات', FS['psm'])]
    for id_, x, y, w, h, t, s in pills:
        P.append(f"<div style='{box(x, y, w, h)}background:{TEAL};border-radius:{h/2:.1f}px'></div>")
        P.append(text(id_, x + w / 2, y + h / 2 - s * 0.66, t, 'Cairo', 700, s, WHITE, 'c'))

    # --- divider with centre notch
    dv = (f"M {X(39):.2f} {Y(632):.2f} L {X(505):.2f} {Y(632):.2f} L {X(521.5):.2f} {Y(646):.2f}"
          f" L {X(538):.2f} {Y(632):.2f} L {X(1014):.2f} {Y(632):.2f}")
    if HDR != 'honey':
        P.append(f"<svg style='position:absolute;left:0;top:0' width='{PW:.2f}' height='{PH:.2f}'>"
                 f"<path d='{dv}' fill='none' stroke='{TEAL}' stroke-width='3.2' stroke-linejoin='round' "
                 f"stroke-linecap='round'/></svg>")

    # --- care section
    P.append(f"<img src='{png('sparkles.png')}' style='{box(45, 660, 50, 41)}'>")
    P.append(text('title', 689, 0, ('رعاية دقيقة بالتقنيات الحديثة' if HDR == 'honey' else 'رعاية دقيقة وتقنيات حديثة'), 'Cairo', 900, FS['title'] * (0.905 if HDR == 'honey' else 1), TEAL, 'r'))
    P.append(text('para1', 374, 0, 'نحرص على راحتك واهتمامك، ونستخدم التقنيات المناسبة',
                  'Cairo', 500, FS['para'], TEAL, 'c'))
    P.append(text('para2', 382.5, 0, 'لتشخيص دقيق وخطة علاج تناسب احتياجاتك.',
                  'Cairo', 500, FS['para'], TEAL, 'c'))
    cols = [(94, ICON_SHIELD, 'تعقيم', 'وأمان'), (254, ICON_TOOTH, 'خطة علاج', 'مناسبة ليك'),
            (418, ICON_SEARCH, 'تشخيص دقيق', 'ومبكر'), (594.5, ICON_PERSON, 'راحة واهتمام', 'بكل تفصيلة')]
    D = 103.0
    for i, (cx, body, l1, l2) in enumerate(cols):
        P.append(f"<div style='{box(cx - D/2, 822, D, D)}border:2.6px solid {TEAL};border-radius:50%;"
                 f"box-sizing:border-box'></div>")
        P.append(f"<div style='{box(cx - 34, 873.5 - 34, 68, 68)}'>{ico(body, 68, sw=3.3)}</div>")
        P.append(text(f'lab{i}a', cx, 0, l1, 'Cairo', 800, FS['lab'], TEAL, 'c'))
        P.append(text(f'lab{i}b', cx, 0, l2, 'Cairo', 800, FS['lab'], TEAL, 'c'))
    for x in (175, 335, 508):
        P.append(f"<div style='{box(x - 1, 843, 2, 140)}background:{TEAL};opacity:.45'></div>")
    P.append(f"<div style='{box(709, 663, 308, 324)}border-radius:22px 22px 56px 22px;overflow:hidden;"
             f"background:url({png('ph_scan.png')}) center/cover no-repeat'></div>")
    # scanner photo is final (v13): no placeholder tag

    # --- location band (front wave shape), spans the full sheet incl. bleed
    wpts = [(x / REFW * PW, Y(y)) for x, y in WAVE]
    band = f"{catmull(wpts)} L {PW:.2f} {PH:.2f} L 0 {PH:.2f} Z"
    P.append(f"<svg style='position:absolute;left:0;top:0' width='{PW:.2f}' height='{PH:.2f}'>"
             f"<path d='{band}' fill='{TEAL}'/></svg>")

    bp = nudge('bpin')
    P.append(f"<div style='{box(151, 1031, 58, 58)}'><div id='bpin' style='{bp}'>{svg_pin(58)}</div></div>")
    P.append(text('band', 451, 0, 'إزاي توصلنا؟', 'Cairo', 900, FS['band'], WHITE, 'r'))

    # map card — schematic placeholder until the real location is drawn
    P.append(f"<div style='{box(51, 1095, 476, 216)}background:#fff;border-radius:18px;overflow:hidden'>"
             f"{map_svg()}</div>")

    P.append(f"<div style='{box(545, 1067, 2, 243)}background:#fff;opacity:.55'></div>")

    # QR card
    P.append(f"<div style='{box(576, 1060, 221, 251)}border:2.4px dashed rgba(255,255,255,.85);"
             f"border-radius:20px;box-sizing:border-box'></div>")
    P.append(text('qr1', 686, 0, 'امسح الكود للوصول إلينا', 'Cairo', 600, FS['qr'], WHITE, 'c'))
    P.append(text('qr2', 686, 0, 'على Google Maps', 'Cairo', 600, FS['qr'], WHITE, 'c'))
    P.append(f"<div style='{box(606, 1134, 160, 158)}background:#fff;border-radius:9px'></div>")
    P.append(f"<div style='{box(686 - QR_SIZE / 2, 1213 - QR_SIZE / 2, QR_SIZE, QR_SIZE)}'>{qr_svg(QR_MAPS, QR_SIZE)}</div>")

    # right column (draft 1 structure): small pin + dot, dashed S-route, big pin, ticks, text, swoosh
    def pin_path(cx, top, tip, R):
        cy = top + R; k = (tip - cy) / R
        return (f"M {cx:.1f} {tip:.1f} C {cx - .38*R:.1f} {cy + (k - .55)*R:.1f} {cx - R:.1f} {cy + .8*R:.1f} "
                f"{cx - R:.1f} {cy:.1f} A {R:.1f} {R:.1f} 0 0 1 {cx + R:.1f} {cy:.1f} "
                f"C {cx + R:.1f} {cy + .8*R:.1f} {cx + .38*R:.1f} {cy + (k - .55)*R:.1f} {cx:.1f} {tip:.1f} Z")
    sv = [f"<path d='{pin_path(859, 1114, 1162, 18.5)}'/>",
          "<circle cx='859' cy='1132' r='8.2'/>",
          "<circle cx='859' cy='1176' r='6' fill='#fff' stroke='none'/>",
          "<path d='M 870 1185 C 892 1192 909 1183 907 1167 C 905 1153 893 1151 896 1141 "
          "C 899 1132 912 1129 927 1130' stroke-dasharray='9 7' stroke-width='3.4'/>",
          f"<path d='{pin_path(961, 1091, 1160, 25)}'/>",
          "<circle cx='961' cy='1116' r='11'/>",
          "<path d='M 972 1183 L 970 1201 M 996 1183 L 986 1203' stroke-width='4.4'/>"]
    P.append(f"<svg style='position:absolute;left:0;top:0;overflow:visible' width='{PW:.2f}' height='{PH:.2f}'>"
             f"<g transform='translate({OX:.2f},{OY:.2f})' fill='none' stroke='#fff' stroke-width='3.6' "
             f"stroke-linecap='round' stroke-linejoin='round'>{''.join(sv)}</g></svg>")
    P.append(text('wait', 920, 0, 'مستنيين زيارتك', 'Cairo', 900, FS['wait'], WHITE, 'c'))
    P.append(f"<svg style='{box(846, 1266, 148, 26)}' viewBox='0 0 148 26'>"
             f"<path d='M 2 24 C 42 10 96 3 146 2 C 98 8 46 16 5 26 Z' fill='#fff'/></svg>")

    # --- phone pill + social row + address: shared module, identical on both sides
    P.extend(footer(box))

    body = '\n'.join(p for p in P if p)
    css_w, css_h = page_w * 96 / 25.4, page_h * 96 / 25.4
    sx, sy = css_w / PW, css_h / PH
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{FONTS}
@page{{size:{page_w}mm {page_h}mm;margin:0}}
*{{margin:0;padding:0;box-sizing:content-box}}
html,body{{width:{page_w}mm;height:{page_h}mm;background:#fff;overflow:hidden;
  -webkit-print-color-adjust:exact;print-color-adjust:exact}}
#page{{position:relative;width:{page_w}mm;height:{page_h}mm;overflow:hidden;background:#fff;
  page-break-inside:avoid;break-inside:avoid}}
#stage{{position:absolute;left:0;top:0;width:{PW:.2f}px;height:{PH:.2f}px;
  transform:scale({sx:.6f},{sy:.6f});transform-origin:0 0;background:#fff}}
img{{display:block}}
</style></head><body><div id="page"><div id="stage">{body}</div></div></body></html>"""


def hex_pts(cx, cy, r):
    import math
    return ' '.join(f"{cx + r * math.cos(math.radians(a)):.2f},{cy + r * math.sin(math.radians(a)):.2f}"
                    for a in (-90, -30, 30, 90, 150, 210))


def honeycomb(OX, OY, PW, PH):
    """Photo cells: teal outline, white ring, photo clipped to the hexagon (cover crop).
    Tint cells: flat brand colour, no photo. The entrance gets a heavier frame."""
    defs, out = [], []
    mark_w = b64(A / 'zoom-logo-mark-white.svg', 'image/svg+xml')
    for i, (cx, cy, R, kind) in enumerate(HC_CELLS):
        if kind in ('tint', 'teal', 'teal-logo'):
            if kind == 'tint' and HC_FILL == 'white':
                out.append(f"<polygon points='{hex_pts(cx, cy, R - 1.5)}' fill='#fff' stroke='{TEAL}' stroke-width='3'/>")
                continue
            fill = TINT if kind == 'tint' else TINT2
            out.append(f"<polygon points='{hex_pts(cx, cy, R)}' fill='{fill}'/>")
            if kind == 'teal-logo':
                s = R * 0.95
                out.append(f"<image href='{mark_w}' x='{cx - s/2:.2f}' y='{cy - s/2:.2f}' width='{s:.2f}' height='{s:.2f}'/>")
            continue
        centre = kind == 'hx_entrance'
        ring = 11.0 if centre else 7.0
        rin = R - ring
        defs.append(f"<clipPath id='hx{i}'><polygon points='{hex_pts(cx, cy, rin)}'/></clipPath>")
        side = 2 * rin
        out.append(f"<polygon points='{hex_pts(cx, cy, R)}' fill='#fff' stroke='{TEAL}' "
                   f"stroke-width='{5 if centre else 3}'/>"
                   f"<image href='{b64(A / (kind + '.jpg'), 'image/jpeg')}' x='{cx - side/2:.2f}' "
                   f"y='{cy - side/2:.2f}' width='{side:.2f}' height='{side:.2f}' "
                   f"preserveAspectRatio='xMidYMid slice' clip-path='url(#hx{i})'/>")
    return (f"<svg style='position:absolute;left:0;top:0;overflow:visible' width='{PW:.2f}' height='{PH:.2f}'>"
            f"<defs>{''.join(defs)}</defs><g transform='translate({OX:.2f},{OY:.2f})'>"
            f"{''.join(out)}</g></svg>")


def map_svg():
    """Route map in the original flyer style (tinted blocks, white street grid, teal roads,
    dashed routes, solid teal pin with the white mark).

    v16: drawn exactly from the doctors' new hand sketch (reference/map_hand_sketch_dec2026_*.jpg,
    two sheets joined: west sheet II, east sheet I). ش عبد الرسول is one straight street from
    ش الزهراء (west, down from the Autostrad) to the east road between كارفور الدائري and the mall.
    x positions follow the sketch: sketch street 200..1110 px -> map 44..456.
    Labels: horizontal, 11-15 px (about 4.5-6 pt), with a halo; checked by eye for overlaps.
    Schematic, not to scale.
    """
    MARK_W = b64(A / 'zoom-logo-mark-white.svg', 'image/svg+xml')
    T, BG = TEAL, '#DFECEE'
    XL, XR = 44, 456                    # ش الزهراء (west road) and the east road, centre lines
    YS, HW = 131, 13                    # main street centre line and half width
    XC = 286                            # the clinic, south side (sketch x 735)
    XI = 405                            # ش الإسراء meets the street (sketch x 1010)

    def t(x, y, s, fs=12.5, w=700, col=None, rot=0.0, halo=True):
        r = f" transform='rotate({rot:.1f} {x:.1f} {y:.1f})'" if rot else ''
        h = f" stroke='{BG}' stroke-width='3.2' stroke-linejoin='round' paint-order='stroke'" if halo else ''
        return (f"<text class='lb' x='{x:.1f}' y='{y:.1f}' font-family='Cairo' font-weight='{w}' font-size='{fs}' "
                f"fill='{col or T}' text-anchor='middle'{h}{r}>{s}</text>")

    def box(x, y, w, s, fs=12):
        return (f"<g class='lb'><rect x='{x - w/2}' y='{y - 10}' width='{w}' height='20' rx='4' fill='#fff' "
                f"stroke='{T}' stroke-width='1.4'/>" + t(x, y + 4.3, s, fs, halo=False) + "</g>")

    def pill(x, y, w, s, fs=12):
        return (f"<g class='lb'><rect x='{x - w/2}' y='{y - 9.5}' width='{w}' height='19' rx='9.5' fill='#fff' "
                f"stroke='{T}' stroke-width='1.4'/>" + t(x, y + 4.3, s, fs, halo=False) + "</g>")

    grid = ''.join(f"<path d='{d}'/>" for d in [
        'M 176 34 L 176 104', 'M 250 24 L 250 100', 'M 96 150 L 96 200', 'M 196 152 L 196 216',
        'M 70 208 L 180 208', 'M 330 196 L 380 196'])
    # pin: stands on the south side, tip on the clinic's door (south kerb zone)
    ty, R = 196, 22
    py = ty - 54
    k = (ty - py) / R
    pin = (f"M {XC} {ty} C {XC - .38*R:.1f} {py + (k - .55)*R:.1f} {XC - R} {py + .8*R:.1f} "
           f"{XC - R} {py} A {R} {R} 0 0 1 {XC + R} {py} "
           f"C {XC + R} {py + .8*R:.1f} {XC + .38*R:.1f} {py + (k - .55)*R:.1f} {XC} {ty} Z")
    dash = "fill='none' stroke-width='2.6' stroke-dasharray='8 6' stroke-linecap='round' stroke-linejoin='round'"
    yr = YS - 9.5                       # route dashes on the north half of the street

    def arr(x0, y0, x1, y1, col, cx=None, cy=None, w=1.9, h=3.6):
        """Short arrow from (x0,y0) to (x1,y1), head at the end; with (cx,cy) it is a curve."""
        import math
        tx, ty = (x1 - cx, y1 - cy) if cx is not None else (x1 - x0, y1 - y0)
        L = math.hypot(tx, ty); ux, uy = tx / L, ty / L
        body = (f"M {x0} {y0} Q {cx} {cy} {x1} {y1}" if cx is not None else f"M {x0} {y0} L {x1} {y1}")
        hx = (f"M {x1 - ux*h - uy*h*0.85:.1f} {y1 - uy*h + ux*h*0.85:.1f} L {x1} {y1} "
              f"L {x1 - ux*h + uy*h*0.85:.1f} {y1 - uy*h - ux*h*0.85:.1f}")
        return (f"<path d='{body} {hx}' fill='none' stroke='{col}' stroke-width='{w}' "
                f"stroke-linecap='round' stroke-linejoin='round'/>")

    def arrows():
        W, yn, ys = '#fff', YS - 8.5, YS + 6     # north / south half of ش عبد الرسول
        out = [
            # Autostrad, two-way, at both ends of its name
            arr(64, 10, 50, 10, W), arr(64, 10, 78, 10, W), arr(184, 10, 170, 10, W), arr(184, 10, 198, 10, W),
            # ش الزهراء, two-way: down on the west lane, up on the east lane; at the bottom one
            # arrow turns into ش عبد الرسول and one comes up out of it
            arr(39, 30, 39, 48, T), arr(49, 72, 49, 54, T), arr(39, 82, 39, 100, T),
            arr(40, 106, 56, YS - 4, T, 40, YS - 6), arr(58, YS + 9, 50, 104, T, 50, YS + 8),
            # ش عبد الرسول, west part: two-way, westbound on the north half, eastbound on the south half
            arr(118, yn, 100, yn, W), arr(178, yn, 160, yn, W), arr(240, yn, 222, yn, W),
            arr(70, ys, 88, ys, W), arr(222, ys, 240, ys, W),
            # ش عبد الرسول, east part: one-way, westbound
            arr(344, yn, 326, yn, W), arr(394, yn, 376, yn, W), arr(440, yn, 422, yn, W),
            # into the clinic: down from the street on the west side, and turning down-left on the east side
            arr(260, YS + HW + 3, 260, YS + HW + 19, T), arr(322, YS + HW + 2, 306, YS + HW + 22, T, 322, YS + HW + 16),
            # ش الإسراء: down into the street
            arr(XI, 84, XI, 106, T),
            # east road: down from كارفور الدائري and turning left into the street
            arr(451, 34, 451, 54, T), arr(451, 96, 438, 114, T, 451, 113),
            # east road: up from the mall and turning left into the street
            arr(461, 194, 461, 176, T), arr(461, 168, 448, 150, T, 461, 150),
        ]
        return ''.join(out)

    return (f"<svg viewBox='0 0 476 216' width='476' height='216' style='display:block'>"
            f"<rect width='476' height='216' fill='{BG}'/>"
            f"<g stroke='#fff' stroke-width='7' stroke-linecap='round' fill='none'>{grid}</g>"
            f"<rect x='60' y='176' width='36' height='20' rx='3' fill='#C4DDE1'/>"
            # ش الزهراء: down from the Autostrad, curving into the street; east road; ش الإسراء
            f"<path d='M {XL} 14 L {XL} {YS - 18} Q {XL} {YS} {XL + 18} {YS}' stroke='#fff' stroke-width='22' fill='none'/>"
            f"<path d='M {XR} -4 L {XR} 220' stroke='#fff' stroke-width='18'/>"
            f"<path d='M {XI} 26 L {XI} {YS - HW}' stroke='#fff' stroke-width='11'/>"
            # Autostrad (teal, top left) and the main street
            f"<rect x='-4' y='0' width='214' height='20' fill='{T}'/>"
            + t(124, 15, 'الأوتوستراد', 14, 800, '#fff', halo=False) +
            f"<rect x='{XL + 8}' y='{YS - HW}' width='{XR + 12 - XL - 8}' height='{2*HW}' fill='{T}'/>"
            + t(168, YS + 7.5, 'ش عبد الرسول', 13.5, 800, '#fff', halo=False)
            + t(378, YS + 7.5, 'ش عبد الرسول', 13.5, 800, '#fff', halo=False) +
            # traffic arrows, copied from the sketch (white on teal roads, teal on white roads)
            arrows() +
            # army wall, south side of the east part
            f"<path d='M 318 {YS + HW + 7} L 398 {YS + HW + 7}' stroke='#9CC4CB' stroke-width='6' stroke-linecap='round'/>"
            # west sheet
            + t(19, 32, 'بنزينة', 11)
            + t(19, 80, 'التوحيد والنور', 10.5, rot=-90)
            + box(19, 124, 34, 'مسجد', 11)
            + t(64, 62, 'ش الزهراء', 12, rot=-90)
            + box(128, 62, 84, 'مسجد الزهراء')
            + t(116, 106, 'عمارة هايبر إلكتريك', 11.5)
            + t(82, 164, 'ماركت المصطفى') + t(144, 188, 'صيدلية سلام')
            # east sheet, north side
            + t(266, 109, 'ماركت الفتح')
            + t(312, 86, 'أسواق عرفة')
            + t(354, 109, 'ماركت الربيع')
            + t(382, 86, 'صيدلية', 12)
            + box(340, 48, 84, 'مسجد المعراج')
            + t(392, 50, 'ش الإسراء', 11.5, rot=-90)
            + t(428, 76, 'كنتاكي', 11.5) + t(428, 90, 'ومؤمن', 11.5)
            # east sheet, south side
            + t(358, 176, 'سور الجيش')
            + t(420, 166, 'النصر', 11.5) + t(420, 180, 'للملابس', 11.5)
            + pill(426, 12, 86, 'كارفور الدائري') + pill(428, 205, 64, 'مول 50', 12.5) +
            # clinic
            f"<path d='{pin}' fill='{T}' stroke='#fff' stroke-width='2.6' stroke-linejoin='round'/>"
            f"<image href='{MARK_W}' x='{XC - 18}' y='{py - 18}' width='36' height='36'/>"
            + t(232, 190, 'عيادة زووم', 15, 800) +
            f"</svg>")


if __name__ == '__main__':
    for name, (b, m) in {'plain': (0.0, 0.0), 'bleed': (3.0, 0.0)}.items():
        (ROOT / f'back_{name}.html').write_text(build(b, m), encoding='utf-8')
    print('built')
