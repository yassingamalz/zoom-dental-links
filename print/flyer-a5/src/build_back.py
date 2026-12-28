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
HDR = os.environ.get('HDR', 'frames')              # header layout: 'frames' (v19+), 'honey' (v5-v18), or older 'shift'/'left'/'center'
HEAD_LEFT = {'left': 37.0, 'center': 141.7, 'band': 0.0, 'band2': 0.0, 'shift': 147.0, 'honey': 0.0, 'frames': 0.0}[HDR]  # headline ink left edge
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
_photos = {(0, 0): 'hx_entrance', (-1, -1): 'hx_reception', (0, -1): 'hx_treatment_tv_v35',
           (-1, 0): 'hx_office_tv_v35', (1, 0): 'hx_waiting_tv_v34', (-1, 1): 'hx_waiting', (0, 1): 'hx_sterilisation',
           (1, 1): 'hx_reception'}
_side = {(-2, -1): 'tint', (-2, 0): 'tint', (2, 0): 'teal', (-2, 1): 'teal-logo',
         (-3, -1): 'tint', (-3, 1): 'tint', (2, 1): 'tint', (2, -1): 'tint', (1, -1): 'tint'}
# v31 (doctors, 6 Dec 2026): four new photos in the cells marked green on their screenshot -- the two
# empty top corners, the teal logo cell and the second reception cell -- and the right-hand teal cell
# (marked red) becomes light tint like its mirror on the left (marked black).
HC_V31 = os.environ.get('HC_V31', '1') == '1'
if HC_V31:
    _side[(-2, -1)] = 'hx_treatment_green_dec6'
    _side[(1, -1)] = 'hx_lobby_dec6'
    _side[(-2, 1)] = 'hx_treatment_yellow_dec6'
    _side[(2, 0)] = 'tint'
    _photos[(1, 1)] = 'hx_office_dec6'
    _photos[(0, 1)] = 'hx_equipment_tv_v35'   # v32: sterilisation moved to the care section, so this hex gets غرفة العلاج
if HC_STYLE == 'C':
    _side[(-2, -1)] = 'hx_lounge'
    _side[(-2, 1)] = 'hx_office'
# (x, y, radius, kind) — kind is a photo asset name, 'tint', 'teal' or 'teal-logo'; drawn in order
HC_CELLS = [(*_cell(c, r), HC_R, k) for (c, r), k in _side.items()] + \
           [(*_cell(c, r), HC_R, k) for (c, r), k in _photos.items() if (c, r) != (0, 0)] + \
           [(*_cell(0, 0), HC_R * (1 if HC_STYLE == 'B' else HC_FEATURE), 'hx_entrance_v33')]   # v33: photo lowered so the whole sign shows

# ---- Google Maps QR (v14): the clinic's listing, same Place ID as the Google review stand
# (Zoom Dental Clinic (maadi), CID 0x33a9815ed67c250e; review link
#  https://search.google.com/local/writereview?placeid=ChIJGwqoLuI5WBQRDiV81l6BqTM).
# This one opens the place on Maps (directions button), not the review form.
QR_MAPS = 'https://www.google.com/maps/place/?q=place_id:ChIJGwqoLuI5WBQRDiV81l6BqTM'
QR_SIZE = 140.0          # ref px = 19.7 mm; ECC M, version 5, 37 modules -> 0.53 mm per module
QR_WINDOW = (826, 1134, 986, 1292)   # the white panel, for the decode check (v32: moved right by QX = 220)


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
        P.append(honeycomb(OX, OY, PW, PH))
    elif HDR == 'frames':
        P.append(frames(OX, OY, PW, PH))      # no corner wedge in the honeycomb layout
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
    if HDR in ('honey', 'frames'):
        photos, pills = [], []
    else:
        photos = None
    photos = photos if photos is not None else [('ph_large', 37, G, 476, 609 - G), ('ph_tmid', 527, G, 246, TOP_H),
              ('ph_tright', 787, G, 230, TOP_H), ('ph_bwide', 527, G + TOP_H + 14, 490, 609 - G - TOP_H - 14)]
    for n, x, y, w, h in photos:
        P.append(f"<div style='{box(x, y, w, h)}border-radius:22px;overflow:hidden;"
                 f"background:url({png(n + '.png')}) center/cover no-repeat'></div>")
        P.append(tag(x + 14, y + 12))
    pills = pills if HDR in ('honey', 'frames') else [('pl', 139, 566, 242, 42, 'منطقة الاستقبال', FS['pl']),
             ('pm', 533, GRID_TOP + TOP_H - 34, 178, 34, 'غرفة العلاج', FS['psm']),
             ('pr', 795, GRID_TOP + TOP_H - 34, 190, 34, 'أحدث الأجهزة', FS['psm']),
             ('pb', 541, 572, 186, 37, 'تعقيم الأدوات', FS['psm'])]
    for id_, x, y, w, h, t, s in pills:
        P.append(f"<div style='{box(x, y, w, h)}background:{TEAL};border-radius:{h/2:.1f}px'></div>")
        P.append(text(id_, x + w / 2, y + h / 2 - s * 0.66, t, 'Cairo', 700, s, WHITE, 'c'))

    # --- divider with centre notch
    dv = (f"M {X(39):.2f} {Y(632):.2f} L {X(505):.2f} {Y(632):.2f} L {X(521.5):.2f} {Y(646):.2f}"
          f" L {X(538):.2f} {Y(632):.2f} L {X(1014):.2f} {Y(632):.2f}")
    if HDR not in ('honey', 'frames'):
        P.append(f"<svg style='position:absolute;left:0;top:0' width='{PW:.2f}' height='{PH:.2f}'>"
                 f"<path d='{dv}' fill='none' stroke='{TEAL}' stroke-width='3.2' stroke-linejoin='round' "
                 f"stroke-linecap='round'/></svg>")

    # --- care section
    P.append(f"<img src='{png('sparkles.png')}' style='{box(45, 660, 50, 41)}'>")
    P.append(text('title', 689, 0, ('رعاية دقيقة بالتقنيات الحديثة' if HDR in ('honey', 'frames') else 'رعاية دقيقة وتقنيات حديثة'), 'Cairo', 900, FS['title'] * (0.905 if HDR in ('honey', 'frames') else 1), TEAL, 'r'))
    P.append(text('para1', 374, 0, 'نحرص على راحتك واهتمامك، ونستخدم التقنيات المناسبة',
                  'Cairo', 500, FS['para'], TEAL, 'c'))
    P.append(text('para2', 382.5, 0, 'لتشخيص دقيق وخطة علاج تناسب احتياجاتك.',
                  'Cairo', 500, FS['para'], TEAL, 'c'))
    # v32: columns evenly spaced; both label lines centred on the icon, same baseline in all four
    # (the per-label OFF offsets from the old comp pushed them up to 5.5 px sideways and 2 px up/down)
    _pitch = (594.5 - 94) / 3
    cols = [(94 + k * _pitch, b, l1, l2) for k, (b, l1, l2) in enumerate(
        [(ICON_SHIELD, 'تعقيم', 'وأمان'), (ICON_TOOTH, 'خطة علاج', 'مناسبة ليك'),
         (ICON_SEARCH, 'تشخيص دقيق', 'ومبكر'), (ICON_PERSON, 'راحة واهتمام', 'بكل تفصيلة')])]
    for k in range(4):
        OFF[f'lab{k}a'] = (0.0, 926.0); OFF[f'lab{k}b'] = (0.0, 955.8)
    D = 103.0
    for i, (cx, body, l1, l2) in enumerate(cols):
        P.append(f"<div style='{box(cx - D/2, 822, D, D)}border:2.6px solid {TEAL};border-radius:50%;"
                 f"box-sizing:border-box'></div>")
        P.append(f"<div style='{box(cx - 34, 873.5 - 34, 68, 68)}'>{ico(body, 68, sw=3.3)}</div>")
        P.append(text(f'lab{i}a', cx, 0, l1, 'Cairo', 800, FS['lab'], TEAL, 'c'))
        P.append(text(f'lab{i}b', cx, 0, l2, 'Cairo', 800, FS['lab'], TEAL, 'c'))
    for x in [(cols[k][0] + cols[k + 1][0]) / 2 for k in range(3)]:
        P.append(f"<div style='{box(x - 1, 843, 2, 140)}background:{TEAL};opacity:.45'></div>")
    if HDR in ('frames', 'honey'):   # v20 frames, v32 honeycomb: sterilisation photo in place of the scanner, same frame style as the gallery
        P.append(f"<div style='{box(709, 663, 308, 324)}box-sizing:border-box;border:2.6px solid {TEAL};"
                 f"border-radius:10px 40px 10px 40px;background:#fff;padding:{FR_RING - 2.6:.2f}px;"
                 f"'><div style='width:100%;height:100%;"
                 f"border-radius:4px 34px 4px 34px;overflow:hidden;background:url({b64(A / 'hx_sterilisation.jpg', 'image/jpeg')}) "
                 f"45% 60%/cover no-repeat'></div></div>")
        ph = FR_CAP_FS * 1.75
        P.append(f"<div id='capster' style='{box(709 + 154, 663 + 324 - FR_RING - 12 - ph)}transform:translateX(-50%);"
                 f"height:{ph:.2f}px;padding:0 {FR_CAP_FS * 0.95:.2f}px;display:flex;align-items:center;background:{TEAL};"
                 f"border-radius:{ph:.2f}px;white-space:nowrap;direction:rtl;font-family:Cairo;"
                 f"font-weight:700;font-size:{FR_CAP_FS}px;line-height:1;color:#fff'>"
                 f"<span style='position:relative;top:{FR_CAP_FS * 0.06:.2f}px'>غرفة التعقيم</span></div>")
    else:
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
    P.append(f"<div style='{box(51, 1095, MAP_W, 216)}background:#fff;border-radius:18px;overflow:hidden'>"
             f"{map_svg()}</div>")

    QX = 220.0   # v32: QR card moved to the right edge (the مستنيين زيارتك block is dropped to make room for the map)
    P.append(f"<div style='{box(51 + MAP_W + 22, 1067, 2, 243)}background:#fff;opacity:.55'></div>")

    # QR card
    P.append(f"<div style='{box(576 + QX, 1060, 221, 251)}border:2.4px dashed rgba(255,255,255,.85);"
             f"border-radius:20px;box-sizing:border-box'></div>")
    P.append(text('qr1', 686 + QX, 0, 'امسح الكود للوصول إلينا', 'Cairo', 600, FS['qr'], WHITE, 'c'))
    P.append(text('qr2', 686 + QX, 0, 'على Google Maps', 'Cairo', 600, FS['qr'], WHITE, 'c'))
    P.append(f"<div style='{box(606 + QX, 1134, 160, 158)}background:#fff;border-radius:9px'></div>")
    P.append(f"<div style='{box(686 + QX - QR_SIZE / 2, 1213 - QR_SIZE / 2, QR_SIZE, QR_SIZE)}'>{qr_svg(QR_MAPS, QR_SIZE)}</div>")

    # (v32: right column — pins, مستنيين زيارتك, swoosh — removed to widen the map)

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


# ---- framed gallery (v19, doctors' note Dec 2026): no headline; the whole top is photos in curved
# frames on a teal wave, each with a short caption pill naming the room. Reference px.
# (asset, x, y, w, h, caption, object-position)
FR_TOP, FR_BOT, FR_GAP, FR_L, FR_R = 34.0, 628.0, 14.0, 37.0, 1017.0
# v20: entrance on the left at full height (the whole photo top to bottom, sides trimmed); the
# sterilisation photo moved down in place of the scanner, so the right block is 2 over 3.
FR_ENT_W = 420.0
# v23: back to the v21 layout (entrance frame left at full height, landscape photos on the right,
# GAL=A 5 photos / GAL=B 4 photos). The entrance photo is now shown whole: fitted to the frame width,
# ratio kept, nothing cropped; the space above and below is a blurred, darkened copy of the same photo.
GAL = os.environ.get('GAL', 'A')
FR_ENT_W = 420.0
_h = FR_BOT - FR_TOP
_rx = FR_L + FR_ENT_W + FR_GAP
_rw = FR_R - _rx
_w2 = (_rw - FR_GAP) / 2
_rh = (_h - 2 * FR_GAP) / 3
_ry = [FR_TOP + k * (_rh + FR_GAP) for k in range(3)]
_P = {'kashf': ('hx_treatment', 'غرفة الكشف', '50% 62%'), 'ilaj': ('hx_equipment', 'غرفة العلاج', '0% 58%'),
      'recep': ('hx_reception', 'الاستقبال', '50% 50%'), 'wait': ('hx_waiting', 'صالة الانتظار', '50% 68%'),
      'office': ('hx_office', 'مكتب الاستقبال', '50% 62%')}
_LAY = {'A': [('kashf', 0, 0, 1), ('ilaj', 0, 1, 1), ('recep', 1, 0, 1), ('wait', 1, 1, 1), ('office', 2, 0, 2)],
        'B': [('kashf', 0, 0, 1), ('ilaj', 0, 1, 1), ('recep', 1, 0, 2), ('wait', 2, 0, 2)]}.get(GAL, [])
ENT_POS = os.environ.get('ENT_POS', '30% 50%')     # v22: entrance slid right inside its frame -> ZOOM + door
FRAMES = [('hx_entrance', FR_L, FR_TOP, FR_ENT_W, _h, 'مدخل العيادة', ENT_POS)] + [
    (_P[k][0], _rx + c * (_w2 + FR_GAP), _ry[r], _w2 if span == 1 else _rw, _rh, _P[k][1], _P[k][2])
    for k, r, c, span in _LAY]
if GAL == 'S':
    # v22S: the whole entrance photo, uncropped: a square frame over rows 1-2 (inner box square, so the
    # square photo fits edge to edge, no padding, no blur). Right of it 2 x 2; row 3 = office under the
    # entrance and the TV corner of the reception area across the right.
    _P['tv'] = ('hx_waiting_tv', 'ركن الاستراحة', '50% 36%')
    _P['wait'] = ('hx_waiting', 'صالة الانتظار', '50% 68%')
    _S = 2 * _rh + FR_GAP
    _rx2 = FR_L + _S + FR_GAP
    _w2b = (FR_R - _rx2 - FR_GAP) / 2
    _y3 = FR_TOP + _S + FR_GAP
    FRAMES = [('hx_entrance', FR_L, FR_TOP, _S, _S, 'مدخل العيادة', '50% 50%'),
              (*_P['kashf'][:1], _rx2, FR_TOP, _w2b, _rh, *_P['kashf'][1:]),
              (*_P['ilaj'][:1], _rx2 + _w2b + FR_GAP, FR_TOP, _w2b, _rh, *_P['ilaj'][1:]),
              (*_P['recep'][:1], _rx2, _ry[1], _w2b, _rh, *_P['recep'][1:]),
              (*_P['wait'][:1], _rx2 + _w2b + FR_GAP, _ry[1], _w2b, _rh, *_P['wait'][1:]),
              (*_P['office'][:1], FR_L, _y3, _S, FR_BOT - _y3, *_P['office'][1:]),
              (*_P['tv'][:1], _rx2, _y3, FR_R - _rx2, FR_BOT - _y3, *_P['tv'][1:])]
FR_RAD = (40.0, 10.0)            # leaf corners: big radius top-right / bottom-left, small on the others
FR_RING = 6.0                    # white frame inside the teal line
FR_CAP_FS = 19.0                 # caption pill text (Cairo 700) = 2.7 mm
FR_CAP_FS_NARROW = 17.0          # captions on the three narrow bottom frames
WAVE_Y = 250.0                   # teal wave behind the top row ends around here


def frames(OX, OY, PW, PH):
    """Teal wave across the top (full bleed), then each photo in a leaf-cornered frame: teal line,
    white ring, photo cover-cropped; caption pill at the bottom of the photo."""
    W = PW
    wave = (f"M 0 0 L {W:.2f} 0 L {W:.2f} {OY + WAVE_Y - 70:.2f} "
            f"C {W * 0.72:.2f} {OY + WAVE_Y + 60:.2f} {W * 0.35:.2f} {OY + WAVE_Y - 120:.2f} 0 {OY + WAVE_Y + 10:.2f} Z")
    out = [f"<svg style='position:absolute;left:0;top:0' width='{PW:.2f}' height='{PH:.2f}'>"
           f"<path d='{wave}' fill='{TEAL}'/></svg>"]
    a, b = FR_RAD
    for i, (n, x, y, w, h, cap, pos) in enumerate(FRAMES):
        rad = f"{b}px {a}px {b}px {a}px"
        rin = f"{max(b - FR_RING, 2)}px {a - FR_RING}px {max(b - FR_RING, 2)}px {a - FR_RING}px"
        out.append(f"<div style='position:absolute;left:{x + OX:.2f}px;top:{y + OY:.2f}px;width:{w:.2f}px;height:{h:.2f}px;"
                   f"box-sizing:border-box;border:2.6px solid {TEAL};border-radius:{rad};background:#fff;"
                   f"padding:{FR_RING - 2.6:.2f}px;box-shadow:0 6px 14px rgba(1,82,90,.22)'>"
                   f"<div style='width:100%;height:100%;border-radius:{rin};overflow:hidden;"
                   f"background:url({b64(A / (n + '.jpg'), 'image/jpeg')}) " + ((f"center/contain no-repeat, url({b64(A / (n + '_blur.jpg'), 'image/jpeg')}) center/cover" if pos == 'fit' else f"{pos}/cover")) + " no-repeat'></div></div>")
        fs = FR_CAP_FS if w > 220 else FR_CAP_FS_NARROW
        ph = fs * 1.75
        out.append(f"<div id='cap{i}' style='position:absolute;left:{x + OX + w / 2:.2f}px;top:{y + OY + h - FR_RING - 12 - ph:.2f}px;"
                   f"transform:translateX(-50%);height:{ph:.2f}px;padding:0 {fs * 0.95:.2f}px;"
                   f"display:flex;align-items:center;background:{TEAL};border:2px solid #fff;border-radius:{ph:.2f}px;"
                   f"white-space:nowrap;direction:rtl;font-family:Cairo;font-weight:700;font-size:{fs}px;"
                   f"line-height:1;color:#fff'><span style='position:relative;top:{fs * 0.06:.2f}px'>{cap}</span></div>")
    return ''.join(out)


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
        centre = kind.startswith('hx_entrance')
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


MAP_W = 700.0            # v32: map card widened (476 -> 700) for print-legible labels at A5
MAP_SX = MAP_W / 476     # geometry is still authored on the 476-wide grid and stretched sideways
MAP_FK = 1.32            # every label x1.32 (11.5 px -> 15.2 px = 6 pt); labels/arrows/pin are never stretched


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
    XL, XR = 86, 456                    # ش الزهراء (west road) and the east road, centre lines
    YS, HW = 135, 16                    # main street centre line and half width
    XC = 244                            # v39 (doctor, 25 Dec 2026): the clinic faces ماركت الفتح
    XI = 387                            # ش الإسراء meets the street (sketch x 1010); restored in v29

    SX, FK = MAP_SX, MAP_FK

    def un(x, y, rot=0.0, k=1.0):
        """Undo the sideways stretch around (x, y) so labels, arrows and the pin keep their shape."""
        rr = f' rotate({rot:.1f})' if rot else ''
        kk = f' scale({k:.3f})' if k != 1 else ''
        return f" transform='translate({x:.2f} {y:.2f}) scale({1/SX:.5f} 1){kk}{rr} translate({-x:.2f} {-y:.2f})'"

    def t(x, y, s, fs=12.5, w=700, col=None, rot=0.0, halo=True):
        fs = fs * FK
        r = un(x, y, rot)
        h = f" stroke='{BG}' stroke-width='3.2' stroke-linejoin='round' paint-order='stroke'" if halo else ''
        return (f"<text class='lb' x='{x:.1f}' y='{y:.1f}' font-family='Cairo' font-weight='{w}' font-size='{fs}' "
                f"fill='{col or T}' text-anchor='middle'{h}{r}>{s}</text>")

    def box(x, y, w, s, fs=12):
        w, hh = w * FK, 20 * FK
        return (f"<g class='lb'><rect{un(x, y)} x='{x - w/2:.2f}' y='{y - hh/2:.2f}' width='{w:.2f}' height='{hh:.2f}' rx='4' "
                f"fill='#fff' stroke='{T}' stroke-width='1.4'/>" + t(x, y + 4.3 * FK, s, fs, halo=False) + "</g>")

    def pill(x, y, w, s, fs=12):
        w, hh = w * FK, 19 * FK
        return (f"<g class='lb'><rect{un(x, y)} x='{x - w/2:.2f}' y='{y - hh/2:.2f}' width='{w:.2f}' height='{hh:.2f}' "
                f"rx='{hh/2:.2f}' fill='#fff' stroke='{T}' stroke-width='1.4'/>" + t(x, y + 4.3 * FK, s, fs, halo=False) + "</g>")

    grid = ''.join(f"<path d='{d}'/>" for d in [
        'M 207 24 L 207 119', 'M 263 -4 L 263 62', 'M 173 151 L 173 220'])
    # pin: stands on the south side, tip on the clinic's door (south kerb zone)
    ty, R = 186, 22                     # v25: tip raised so the name fits under it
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
        body = (f"M {x0:.1f} {y0:.1f} Q {cx} {cy} {x1:.1f} {y1:.1f}" if cx is not None else f"M {x0:.1f} {y0:.1f} L {x1:.1f} {y1:.1f}")
        hx = (f"M {x1 - ux*h - uy*h*0.85:.1f} {y1 - uy*h + ux*h*0.85:.1f} L {x1} {y1} "
              f"L {x1 - ux*h + uy*h*0.85:.1f} {y1 - uy*h - ux*h*0.85:.1f}")
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        return (f"<path{un(mx, my)} d='{body} {hx}' fill='none' stroke='{col}' stroke-width='{w}' "
                f"stroke-linecap='round' stroke-linejoin='round'/>")

    def chain(pts, step=21, seg=11):
        """White route arrows along a polyline, every `step` px, each pointing along the route."""
        import math
        out, carry = [], step * 0.5
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
            d = carry
            while d + seg <= L:
                out.append(arr(x0 + ux*d, y0 + uy*d, x0 + ux*(d + seg), y0 + uy*(d + seg), '#fff', w=2.1, h=3.4))
                d += step
            carry = d - L
        return ''.join(out)

    def arrows():
        """How to reach the clinic: from the Autostrad down ش الزهراء then east along ش عبد الرسول;
        from كارفور الدائري down the east road, from مول 50 up the east road,
        then west along ش عبد الرسول. All arrows point towards the clinic, white on the teal roads."""
        yn = YS - 10.5                              # north half of ش عبد الرسول (names sit on the south half)
        return (chain([(XL - 5.4, 22), (XL - 5.4, 214)])
                # v40 (user, 25 Dec 2026): the arrows go on to the end; below the junction the road is two-way
                + ''.join(arr(XL + 5.4, y + 11, XL + 5.4, y, '#fff', w=2.1, h=3.4) for y in (158.5, 179.5, 200.5)) + chain([(XL + 27, yn), (XC - 22, yn)])
                + chain([(XR, 26), (XR, YS - 18)]) + chain([(XR, 192), (XR, YS + 18)], step=19)
                + chain([(XR - 16, yn), (XC + 26, yn)]) + arr(XI, 97, XI, 110, '#fff', w=2.1, h=3.4))

    return (f"<svg viewBox='0 0 {MAP_W:.2f} 216' width='{MAP_W:.2f}' height='216' style='display:block'>"
            f"<rect width='{MAP_W:.2f}' height='216' fill='{BG}'/><g transform='scale({SX:.5f} 1)'>"
            f"<g stroke='#fff' stroke-width='7' stroke-linecap='round' fill='none'>{grid}</g>"
            # Autostrad (teal, top left) and the main street
            f"<rect x='-4' y='0' width='236' height='20' fill='{T}'/>"
            + t(162, 15, 'الأوتوستراد', 14, 800, '#fff', halo=False)
            # v24: the sketch marks the Autostrad two-way (double arrow at each end)
            + arr(111, 10, 123, 10, '#fff', w=1.8, h=3.0) + arr(123, 10, 111, 10, '#fff', w=1.8, h=3.0)
            + arr(201, 10, 213, 10, '#fff', w=1.8, h=3.0) + arr(213, 10, 201, 10, '#fff', w=1.8, h=3.0) +
            # every road in the same teal, all joined: ش الزهراء (down from the Autostrad, curving into
            # the street), the east road (كارفور الدائري - مول 50) and ش الإسراء and ش عبد الرسول (v29: ش الإسراء restored, as in the sketch)
            # v37: roads drawn unstretched; every T-junction gets rounded corners
            # v39 (doctor): the west road is one long straight road; ش عبد الرسول is a branch of it
            f"<g transform='scale({1/SX:.5f} 1)' fill='none' stroke='{T}'>"
            f"<path d='M {XL*SX:.1f} -4 V 220 M {XL*SX:.1f} {YS} H {XR*SX:.1f}' stroke-width='{2*HW}'/>"
            f"<path d='M {XR*SX:.1f} -4 V 220' stroke-width='22'/><path d='M {XI*SX:.1f} -4 V {YS}' stroke-width='22'/>"
            + ''.join(f"<path d='M {x:.1f} {y:.1f} h {9*dx} a 9 9 0 0 {1 if dx*dy < 0 else 0} {-9*dx} {9*dy} z' fill='{T}' stroke='none'/>" for x, y, dx, dy in (
                (XL*SX + HW - .3, 19.7, 1, 1), (XL*SX - HW + .3, 19.7, -1, 1), (XL*SX + HW - .3, YS - HW + .3, 1, -1), (XL*SX + HW - .3, YS + HW - .3, 1, 1), (XI*SX - 10.7, YS - HW + .3, -1, -1), (XI*SX + 10.7, YS - HW + .3, 1, -1),
                (XR*SX - 10.7, YS - HW + .3, -1, -1), (XR*SX - 10.7, YS + HW - .3, -1, 1)))
            + "</g>"
            + t(179, YS + 10, 'ش عبد الرسول', 12.5, 800, '#fff', halo=False)
            + t(374, YS + 10, 'ش عبد الرسول', 12.5, 800, '#fff', halo=False) +
            # traffic arrows, copied from the sketch (white on teal roads, teal on white roads)
            arrows() +
            # army wall, south side of the east part
            f"<path d='M 318 {YS + HW + 7} L 398 {YS + HW + 7}' stroke='#9CC4CB' stroke-width='6' stroke-linecap='round'/>"
            # west sheet
            # v38: wider west strip, one line per place with clear gaps (user, 25 Dec 2026); مسجد الصديق stays
            # beside the west road and above the junction with ش عبد الرسول (doctor)
            + t(37.5, 40, 'بنزينة', 11.5) + t(37.5, 66.5, 'التوحيد والنور', 11)
            + box(37.5, 97, 74, 'مسجد الصديق', 10.2)
            + t(XL + 6.7, 66, 'ش الزهراء الرئيسي', 9.3, 800, '#fff', rot=-90, halo=False)   # v28: name confirmed by the user (4 Dec)
            + box(150.5, 58, 80, 'مسجد الزهراء')
            + t(151, 101, 'عمارة هايبر إلكتريك', 11.2)
            + t(134, 173, 'ماركت', 11.5) + t(134, 190, 'المصطفى', 11.5)
            + t(211, 173, 'صيدلية', 11.5) + t(211, 190, 'سلام', 11.5)   # v39: under the ش of ش عبد الرسول
            # east sheet, north side
            # v24: one row in the sketch's order, each name on two lines as the doctors wrote them
            + t(244, 85, 'ماركت', 11.5) + t(244, 102, 'الفتح', 11.5)
            + t(281.5, 85, 'أسواق', 11.5) + t(281.5, 102, 'عرفة', 11.5)
            + t(318, 85, 'ماركت', 11.5) + t(318, 102, 'الربيع', 11.5)
            + t(357.5, 85, 'صيدلية', 11.5) + t(357.5, 102, 'جبر', 11.5)
            + box(339, 48, 76, 'مسجد المعراج', 11.5)
            + t(XI + 3.2, 55, 'ش الإسراء', 10, 800, '#fff', rot=-90, halo=False)
            + t(422, 60, 'عمارة', 11.5) + t(422, 78, 'كنتاكي', 11.5) + t(422, 96, 'ومؤمن', 11.5)   # v30: عمارة as in the sketch
            # east sheet, south side
            + t(358, 181, 'سور الجيش')
            + t(421, 166.5, 'النصر', 11.5) + t(421, 182, 'للملابس', 11.5)
            + pill(434, 13, 82, 'كارفور الدائري') + pill(430, 203.5, 62, 'مول 50', 12.5) +
            # clinic
            f"<g{un(XC, ty)}><path d='{pin}' fill='{T}' stroke='#fff' stroke-width='2.6' stroke-linejoin='round'/>"
            f"<image href='{MARK_W}' x='{XC - 18}' y='{py - 18}' width='36' height='36'/></g>"
            + t(XC + 32, 207, 'عيادة زووم للأسنان', 13.5, 800) +   # v25: name under the pin
            f"</g></svg>")


if __name__ == '__main__':
    for name, (b, m) in {'plain': (0.0, 0.0), 'bleed': (3.0, 0.0)}.items():
        (ROOT / f'back_{name}.html').write_text(build(b, m), encoding='utf-8')
    print('built')
