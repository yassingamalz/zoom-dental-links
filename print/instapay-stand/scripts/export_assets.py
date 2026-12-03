"""Export the stand's vector assets as standalone SVG files, straight from the build data.

Run from print/instapay-stand/buildkit:
    python3 ../scripts/export_assets.py ../assets/vector

Nothing is redrawn: every path comes from the same data and functions that build.py
uses for the stand (traced.json, hearts2.json, heart_geom.json, ipn_halo.json,
logo_group.svg, real/payload.txt). Coordinates are the comp's reference grid
(1054 x 1492 px); width/height are written in mm at print size (1 px = 148/1054 mm).
"""
import base64
import os
import re
import sys

sys.path.insert(0, os.getcwd())
import build  # noqa: E402  (loads the build data from the current folder)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets_svg'
os.makedirs(OUT, exist_ok=True)
KX, KY = build.KX, build.KY
PAIR = re.compile(r'(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)')


def bbox_of(d):
    xs, ys = zip(*((float(a), float(b)) for a, b in PAIR.findall(d)))
    return min(xs), min(ys), max(xs), max(ys)


def write(name, inner, box, pad=2.0, note=''):
    x0, y0, x1, y1 = box
    x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    w, h = x1 - x0, y1 - y0
    svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
           f'<!-- {note} -->\n'
           f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{w * KX:.3f}mm" height="{h * KY:.3f}mm" viewBox="{x0:.3f} {y0:.3f} {w:.3f} {h:.3f}">\n'
           f'{inner}\n</svg>\n')
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(svg)
    print(f'{name:34s} {w * KX:6.2f} x {h * KY:6.2f} mm')


# 1. logo mark (official brand vector, native 3409 x 3409 units)
g = open('logo_group.svg').read()
inner = g[g.index('\n') + 1:g.rindex('</g>')]
with open(os.path.join(OUT, 'logo_mark.svg'), 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<!-- Zoom Dental logo mark, official brand vector '
            '(printed 21.6 mm wide on the stand) -->\n<svg xmlns="http://www.w3.org/2000/svg" '
            'width="21.56mm" height="21.56mm" viewBox="0 0 3409 3409">\n' + inner + '\n</svg>\n')
print(f'{"logo_mark.svg":34s}  21.56 x  21.56 mm')

# 2. traced decorations and icons
TR = build.TR
d = TR['tooth']
write('tooth_watermark.svg', f'<path d="{d}" fill="{build.TINT}"/>', bbox_of(d),
      note='Tooth watermark, traced from the comp, tint #EAF1F2 (runs past the left trim into the bleed)')
for k, label in (('i_shield', 'footer_icon_shield'), ('i_bolt', 'footer_icon_bolt'), ('i_phone', 'footer_icon_phone')):
    d = TR[k]
    write(f'{label}.svg', f'<path d="{d}" fill="#FFFFFF"/>', bbox_of(d),
          note=f'{label}: traced from the comp, white (printed on the teal band)')

# 3. drawn hearts (shape fitted to the comp)
hs = build.hearts_svg()
for i, side in ((0, 'left'), (2, 'right')):
    d = re.search(r'd="([^"]+)"', hs[i]).group(1)
    write(f'heart_{side}.svg', hs[i] + '\n' + hs[i + 1], bbox_of(d), pad=3,
          note=f'Purple outline heart ({side}), 2.8 px stroke, with its highlight stroke')
fh = build.footer_heart()
write('footer_icon_heart.svg', fh, (847 - 28.5, 1278.0, 847 + 28.5, 1330.0), pad=2,
      note='4th footer icon (v9): outline heart only, white, 3 px line')

# 4. QR: modules, IPN halo, IPN logo, exactly as on the stand
qr, n, m = build.qr_svg()
x0, y0, size = 523.75 - 150.5, 776.25 - 150.5, 301.0
payload = open('real/payload.txt').read()
modules = qr.split('<path d="', 2)
mod_only = '<path d="' + modules[1].split('/>', 1)[0] + '/>'
write('instapay_qr_modules.svg', mod_only, (x0, y0, x0 + size, y0 + size), pad=0,
      note=f'InstaPay QR, modules only, K100. Version 13, ECC H, {n} modules. Payload: {payload}')
ipn = 'data:image/png;base64,' + base64.b64encode(open('assets/ipn_mark_alpha.png', 'rb').read()).decode()
img = (f'<image x="482.75" y="{776.25 - 82 * 139 / 284 / 2:.3f}" width="82" height="{82 * 139 / 284:.3f}" '
       f'xlink:href="{ipn}"/>')
write('instapay_qr_as_printed.svg', qr + '\n' + img, (x0, y0, x0 + size, y0 + size), pad=0,
      note=f'InstaPay QR as printed: modules + white halo + IPN mark. Payload: {payload}')
halo = build.json.load(open('ipn_halo.json'))['d']
write('ipn_halo.svg', f'<path d="{halo}" fill="#FFFFFF"/>', bbox_of(halo), pad=1,
      note='White halo behind the IPN mark: the logo outline grown 4.2 px (0.6 mm)')
