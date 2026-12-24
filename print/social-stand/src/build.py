"""Social media stand, A5: same frame, logo, fonts and band as the review stand v14. QR -> clinic links page."""
import re, base64, io, math, pathlib, segno, numpy as np
from PIL import Image
H = pathlib.Path(__file__).resolve().parent
R = next(p for p in (H / '../../review-stand', H / '../st/print/review-stand') if p.exists())
SRC = (R / 'ZoomDental_ReviewStand_A5_v14_source.html').read_text(encoding='utf-8')
URL = 'https://zoom-dental-links.zoomdentalcliniccairo.workers.dev/?src=stand'
T, D, G, K = '#0A7183', '#01525A', '#BD8634', '#101010'
icons = next(p for p in (H / 'icons', H / 'si/package/icons') if p.exists())
glyph = lambda n: re.search(r'<path d="([^"]+)"', (icons / f'{n}.svg').read_text())[1]
head = SRC[:SRC.index('<body>')]
svgs = re.findall(r'<svg style="position:absolute;left:0;top:0;overflow:visible".*?</svg>', SRC, re.S)
a, b = svgs[0], svgs[1]
base = a[:a.index('<line x1="873.2"')]                       # frame, band, logo mark, dashes, hearts, dots
assert base.count('translate(379.00,448.50)') == 1
base = re.sub(r'<mask id="arcmask".*?</mask>', '', base).replace(' mask="url(#arcmask)"', '')
base = base.replace('translate(379.00,448.50)', 'translate(470.00,447.00)')
word = b[:b.index('<path d="M269.91')] + '</svg>'            # ZOOM + DENTAL CLINIC
mark = re.search(r'<g transform="translate\(438\.550,82\.740\) scale\(0\.044412\)">(.*?</g>)\s*</g>', a, re.S)[1]
bubble = re.search(r'<img src="([^"]+)" style="position:absolute;left:78\.0px', SRC)[1]


def ic(n, cx, cy, s, col):
    return f'<g transform="translate({cx - s/2:.2f},{cy - s/2:.2f}) scale({s/24:.4f})"><path d="{glyph(n)}" fill="{col}"/></g>'


def shadow(w, h, a):                                          # image with alpha: no soft-mask shading
    y, x = np.mgrid[-1:1:1j*h, -1:1:1j*w]; r = np.sqrt(x*x + y*y)
    im = np.zeros((h, w, 4), np.uint8); im[..., :3] = (40, 60, 66); im[..., 3] = (np.clip(1 - r, 0, 1)**1.5 * a * 255)
    f = io.BytesIO(); Image.fromarray(im).save(f, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(f.getvalue()).decode()


def qr():
    q = segno.make(URL, error='q', boost_error=False); m = [list(r) for r in q.matrix]; n = len(m); S = 262; u = S / n; x0, y0 = 512 - S/2, 893.5
    c = n / 2; o = []
    for j, r in enumerate(m):
        i = 0
        while i < n:
            if r[i] and math.hypot(i + .5 - c, j + .5 - c) > n * .135:
                k = i
                while k < n and r[k] and math.hypot(k + .5 - c, j + .5 - c) > n * .135: k += 1
                o.append(f'M{x0+i*u:.3f},{y0+j*u:.3f}h{(k-i)*u:.3f}v{u:.3f}h{-(k-i)*u:.3f}z'); i = k
            else: i += 1
    print('QR version', q.version, 'modules', n, 'module mm %.2f' % (u * 140 / 1024))
    d = S * .235
    return f'<path d="{"".join(o)}" fill="#000" shape-rendering="crispEdges"/><g transform="translate({512-d/2:.2f},{y0+S/2-d/2:.2f}) scale({d/3409:.6f})">{mark}</g>'


# phone with the links page on it
def phone():
    w, h, o = 178, 306, []
    o.append(f'<rect x="7" y="7" width="{w}" height="{h}" rx="30" fill="#075764"/><rect width="{w}" height="{h}" rx="30" fill="url(#ph)"/>'
             f'<rect x="10" y="10" width="{w-20}" height="{h-20}" rx="21" fill="#fff"/><rect x="{w/2-22}" y="18" width="44" height="7" rx="3.5" fill="{T}"/>'
             f'<g transform="translate({w/2-25},36) scale({50/3409:.6f})">{mark}</g>')
    for i, n in enumerate(('instagram', 'facebook', 'tiktok', 'whatsapp')):
        y = 99 + i * 46
        o.append(f'<rect x="22" y="{y}" width="{w-44}" height="37" rx="11" fill="{"#DDECEF" if i < 3 else T}"/>{ic(n, 43, y+18.5, 21, T if i < 3 else "#fff")}'
                 f'<rect x="64" y="{y+10}" width="{(66, 54, 60, 66)[i]}" height="6" rx="3" fill="{T if i < 3 else "#fff"}"/><rect x="64" y="{y+21}" width="{(44, 58, 40, 48)[i]}" height="5" rx="2.5" fill="{"#8FBCC5"}"/>')
    return ''.join(o)


ray = lambda x1, y1, x2, y2: f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{T}" stroke-width="5" stroke-linecap="round"/>'
star = f'<defs><linearGradient id="ph" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1590A3"/><stop offset="1" stop-color="{T}"/></linearGradient></defs>'
art = [star, '<rect x="372" y="1264" width="280" height="11.5" fill="#fff"/>',   # hides the thin arc under the QR panel
       f'<rect x="511.9" y="418" width="2" height="139" fill="{T}"/><rect x="511.9" y="619" width="2" height="177" fill="{T}"/>',
       re.search(r'<path d="M512\.60,572\.68[^>]*>', a)[0],
       f'<rect x="136" y="608" width="120" height="4" rx="2" fill="{G}"/><rect x="768" y="608" width="120" height="4" rx="2" fill="{G}"/>',
       f'<rect x="340.5" y="865.5" width="343" height="399" rx="39.5" fill="#fff" stroke="{T}" stroke-width="9"/>', qr(),
       f'<rect x="363" y="1178" width="298" height="64" rx="18" fill="{T}"/><rect x="383.1" y="1192" width="18.6" height="36" rx="4" fill="none" stroke="#fff" stroke-width="2.4"/><circle cx="392.4" cy="1223" r="1.5" fill="#fff"/><rect x="521" y="1199" width="1.9" height="22.5" fill="#fff"/>',
       f'<g transform="translate(742,884) rotate(8 89 153)">{phone()}</g>', ray(951, 872, 957, 850), ray(971, 886, 988, 868), ray(980, 908, 1001, 902)]
COL = [(150+48, 'whatsapp', 'واتساب', 'WHATSAPP'), (405, 'tiktok', 'تيك توك', 'TIKTOK'), (612, 'facebook', 'فيسبوك', 'FACEBOOK'), (822, 'instagram', 'إنستجرام', 'INSTAGRAM')]
for cx, n, *_ in COL:
    art.append(f'<circle cx="{cx}" cy="1345" r="35" fill="none" stroke="#fff" stroke-width="3"/>{ic(n, cx, 1345, 37, "#fff")}')
for x in (301.5, 508.5, 717): art.append(f'<rect x="{x-1}" y="1318" width="2" height="120" fill="#fff"/>')
X = []


def t(s, x, cy, fam, wt, size, col, al='c', w=0, ar=False):
    """x = left, centre or right edge; cy = centre of the line box; w = fit to this ink width"""
    tx = {'l': '0', 'c': '-50%', 'r': '-100%'}[al]
    X.append(f"<div class='t' {'lang=ar' if ar else 'lang=en'} data-w='{w}' style=\"left:{x}px;top:{cy}px;transform:translate({tx},-50%);font-family:'{fam}';font-weight:{wt};font-size:{size}px;color:{col};direction:{'rtl' if ar else 'ltr'}\">{s}</div>")


t("LET'S STAY", 135, 470, 'PlusJakartaSans', 800, 55, T, 'l', 296)
t('CONNECTED', 135, 543, 'PlusJakartaSans', 800, 55, T, 'l', 340)
for i, (s, c) in enumerate((('Scan the code to follow us', K), ('and book your appointment.', K), ('All our links in one place', T))):
    t(s, 135, 660 + i * 42, 'Manrope', 600 if c == K else 700, 25.2, c, 'l')
t('تابعونا', 888, 455, 'Cairo', 900, 104, T, 'r', 292, True)
t('وتواصلوا معنا', 888, 549, 'Cairo', 800, 54, T, 'r', 292, True)
for i, (s, c) in enumerate((('امسح الكود وتابع صفحاتنا', K), ('واحجز موعدك بسهولة', K), ('كل الروابط في مكان واحد', T))):
    t(s, 888, 658 + i * 44, 'Cairo', 600 if c == K else 800, 29, c, 'r', 0, True)
t('امسح هنا', 463, 1209, 'Cairo', 700, 23, '#fff', 'c', 0, True); t('SCAN HERE', 588, 1210, 'Manrope', 700, 19.5, '#fff')
for cx, _, ar, en in COL:
    t(ar, cx, 1402, 'Cairo', 700, 27, '#fff', 'c', 0, True); t(en, cx, 1432, 'Manrope', 600, 18.5, '#fff')
t('@zoom_dental_clinic_cairo', 512, 1473, 'Manrope', 700, 29, '#fff')
FIT = "<script>document.fonts.ready.then(()=>{document.querySelectorAll('.t').forEach(e=>{const w=+e.dataset.w;if(w){const z=parseFloat(getComputedStyle(e).fontSize);e.style.fontSize=z*w/e.offsetWidth+'px'}})})</script>"
img = lambda s, x, y, w, h: f'<img src="{s}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px">'


def page(B):
    KK = 140 / 1024; S = 8 / 2 / KK; BB = B / KK
    h = head.replace('ZoomDental_ReviewStand_A5_v14', 'Zoom Dental Clinic - Social media stand A5')
    if B:
        h = h.replace('148mm', f'{148+2*B}mm').replace('210mm', f'{210+2*B}mm').replace('width:1082.514px;height:1536.000px', f'width:{1082.514+2*BB:.3f}px;height:{1536+2*BB:.3f}px')
    return (h + f'<body><div id="page"><div id="stage"><div style="position:absolute;left:{S+BB:.3f}px;top:{BB:.3f}px;width:1024px;height:1536px">'
            + base + '</svg>' + word + img(shadow(340, 60, .55), 96, 1104, 170, 30) + img(shadow(340, 60, .5), 748, 1176, 190, 32) + img(bubble, 78, 931, 204, 188)
            + '<svg style="position:absolute;left:0;top:0;overflow:visible" width="1024" height="1536" viewBox="0 0 1024 1536">' + ''.join(art) + '</svg>' + ''.join(X)
            + '</div></div></div>' + FIT + '</body></html>')


(H / 'plain.html').write_text(page(0), encoding='utf-8'); (H / 'bleed.html').write_text(page(3), encoding='utf-8')
