#!/usr/bin/env python3
"""Zoom Dental ad for the Engineers Syndicate guide: half page, 150 x 120 mm. Units are trim mm.
python3 build.py v1  ->  ../release/v1/"""
import sys, re, io, base64, pathlib, subprocess, segno, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
import pikepdf, cv2
from pypdf import PdfReader, PdfWriter, PageObject, Transformation
from pypdf.generic import RectangleObject
R = pathlib.Path(__file__).resolve().parent; PR = R.parent.parent
F = PR/'flyer-a5/src'; A = PR/'company-brochure/assets-in'
sys.path[:0] = [str(F), str(PR/'company-brochure/src')]; import footer_parts as FP
from tools import gs, poppler, browser          # finds Ghostscript, Poppler and Chrome on Windows, macOS and Linux
import tempfile; TMP = pathlib.Path(tempfile.mkdtemp())
sys.stdout.reconfigure(encoding='utf-8')
V = sys.argv[1] if len(sys.argv) > 1 else 'v1'
OUT = R.parent/'release'/V; OUT.mkdir(parents=True, exist_ok=True)
W, H, B, M = 150, 120, 3, 5
T, D, G = '#0A7183', '#01525A', '#C89E4B'
URL = 'https://zoom-dental-links.zoomdentalcliniccairo.workers.dev/?src=engineers'
HEAD = 'رعاية متكاملة<br>لأسنانك'
PROF = ('د. محمد أبو اليزيد', 'أستاذ ورئيس قسم التقويم<br>وطب أسنان الأطفال')
TEAM = ['د. أمنية', 'د. عمر', 'د. زياد']
SERV = ['كشف شامل','علاج أسنان الأطفال','تقويم الأسنان','حشوات تجميلية','علاج الجذور','التركيبات الثابتة و المتحركة','الڤينيرز',
        'تركيبات الزيركون و الايماكس','ابتسامة هوليوود الثابتة و المتحركة','تنظيف و تلميع الاسنان','تبييض الاسنان','زراعة الاسنان']
CLIN = [('فرع المعراج، المعادي', '٧٢٠٥ المجاورة السابعة، المعراج السفلي', 'أمام سوبر ماركت أسواق الفتح', [('p','010 9241 9234'),('w','010 1943 3676')]),
        ('فرع حدائق المعادي', '٦٣ امتداد شارع ٩، حدائق المعادي', 'ثالث عمارة بعد مسجد الخليل إبراهيم', [('p','012 2447 1397'),('p','011 5222 5589')])]
HOURS = 'السبت إلى الخميس، من ١٠ صباحًا إلى ١٠ مساءً'

b64 = lambda b, m: f'data:{m};base64,' + base64.b64encode(b).decode()
font = lambda n, w, f: f"@font-face{{font-family:{n};font-weight:{w};src:url({b64((F/'fonts'/f).read_bytes(),'font/woff2')})}}"
FONT = ''.join(font('Cairo', w, f'Cairo-{w}.woff2') for w in (500,600,700,800)) + ''.join(font('Mont', w, f'Mont-{w}.woff2') for w in (600,700)) + font('Quest', 400, 'Questrial-400.woff2')
MARK = b64(re.sub(r'<metadata>.*?</metadata>', '', (F/'assets/zoom-logo-mark.svg').read_text(encoding='utf-8'), flags=re.S).encode(), 'image/svg+xml')
TOOTH = b64((A/'cover-tooth.png').read_bytes(), 'image/png')
CORNER = 'M 45 -3 C 20 0 5 12 -3 36'
WAVE = 'M -5.00 87.48 C -1.70 87.26 8.19 86.48 14.79 86.13 C 21.39 85.78 27.99 85.40 34.58 85.40 C 41.18 85.40 47.78 85.78 54.38 86.13 C 60.97 86.48 67.57 87.01 74.17 87.48 C 80.76 87.95 87.36 88.58 93.96 88.94 C 100.56 89.31 107.15 89.69 113.75 89.67 C 120.35 89.65 126.94 89.24 133.54 88.84 C 140.14 88.44 150.03 87.54 153.33 87.28'
GEN = R.parent/'assets-in'   # artwork made with codex/generate.py; whatever is missing falls back to the v1 drawing
def art(n, x, y, w=None, h=None):
    p = GEN/f'{n}.png'
    if not p.exists(): return ''
    iw, ih = Image.open(p).size
    if w and h: k = min(w/iw, h/ih); x += (w-iw*k)/2; y += h-ih*k; w, h = iw*k, ih*k      # fit in the box, standing on its base
    else: h = w*ih/iw
    return f"<img class=a src='{b64(p.read_bytes(),'image/png')}' style='left:{x:.2f}mm;top:{y:.2f}mm;width:{w:.2f}mm;height:{h:.2f}mm'>"
def box(x, y, w, h, css='', inner='', id=''):
    hh = f'height:{h}mm;' if h else ''
    return f"<div class=a id='{id}' style='left:{x}mm;top:{y}mm;width:{w}mm;{hh}{css}'>{inner}</div>"
def tx(x, y, w, pt, wt, col, t, lh=1.4, css='', id=''): return box(x, y, w, None, f'font-size:{pt}pt;font-weight:{wt};color:{col};line-height:{lh};{css}', t, id)
def full(inner): return f"<svg class=a style='left:-{B}mm;top:-{B}mm;width:{W+2*B}mm;height:{H+2*B}mm' viewBox='-{B} -{B} {W+2*B} {H+2*B}'>{inner}</svg>"
def lockup(x, y, w):
    """the front v11 lockup of the A5 flyer, same proportions; w = width of ZOOM in mm"""
    k = w/290
    t = lambda top, h, css, s: f"<div style='position:absolute;left:-30px;width:350px;top:{top}px;text-align:center;line-height:{h}px;white-space:nowrap;paint-order:stroke fill;{css}'>{s}</div>"
    return (f"<div class=a dir=ltr style='left:{x}mm;top:{y}mm;width:290px;height:365px;transform:scale({k*96/25.4});transform-origin:0 0'>"
      f"<img src='{MARK}' style='position:absolute;left:61px;top:0;width:168px;height:168px'>" +
      t(170,100,f"font-family:Quest;font-size:100px;letter-spacing:3.5px;text-indent:3.5px;color:{T};-webkit-text-stroke:3.6px {T}",'ZOOM') +
      t(261,36.8,f"font-family:Quest;font-size:36.76px;letter-spacing:1.21px;color:{D};-webkit-text-stroke:2px {D}",'DENTAL CLINIC') +
      f"<div style='position:absolute;left:8px;top:308px;width:274px;height:4px;background:{T}'></div>" +
      t(312,56,f"font-family:Cairo;font-weight:700;font-size:33px;direction:rtl;color:{T}",'ابتسامتك.. أولويتنا') + '</div>')
def html(ox):
    pw, ph = W+2*ox, H+2*ox; h = []
    # decoration: corner wedge and the wave, in the flyer's curve language
    wave = 'M -3 89 C 20 82.5 44 82.5 70 86 S 122 91 153 82.5'
    h.append(art('backdrop', -B, -B, W+2*B))
    if V == 'v1':
        h.append(full(f"<path d='M -3 -3 H 45 C 20 0 5 12 -3 36 Z' fill='{T}'/><path d='M 50 -3 C 24 1 8 14 -3 40' fill='none' stroke='{G}' stroke-width='.45'/>"))
        h.append(full(f"<path d='{wave} V 123 H -3 Z' fill='{T}'/><path d='{wave}' transform='translate(0 -1.3)' fill='none' stroke='{G}' stroke-width='.45'/>"))
    else:   # flat teal with one gold line on its edge
        for e, close in ((CORNER, 'V -3 Z'), (WAVE, 'V 123 H -3 Z')):
            h.append(full(f"<path d='{e} {close}' fill='{T}'/><path d='{e}' fill='none' stroke='{G}' stroke-width='.45'/>"))
    h.append(lockup(105, 6, 36))
    h.append(art('hero', 6, 3.5, 40, 49.5) or f"<img class=a src='{TOOTH}' style='left:9mm;top:7mm;height:45mm'>")
    h.append(art('accents-3', 42.5, 8, 3.4))   # the star only: the two spheres made the page too busy
    # message
    h.append(tx(47, 5.2, 50, 21, 800, T, HEAD, 1.32))
    h.append(box(82, 27.2, 15, .7, f'background:{G}'))
    h.append(tx(47, 29.2, 50, 12.5, 800, D, PROF[0], 1.5)); h.append(tx(47, 35.6, 50, 9, 700, T, PROF[1], 1.45))
    h.append(tx(47, 45.7, 50, 9.5, 700, D, f"<i></i>".join(TEAM), 1.5, '', 'team'))
    # services: the doctors' list, order runs down each column from the right
    ck = f"<svg viewBox='0 0 20 20'><circle cx='10' cy='10' r='10' fill='{T}'/><path d='M5.6 10.4 L8.8 13.5 L14.4 7.2' fill='none' stroke='#fff' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'/></svg>"
    cols = ''.join('<div>' + ''.join(f'<p>{ck}<span>{s}</span></p>' for s in SERV[i:i+4]) + '</div>' for i in (0,4,8))
    h.append(box(8, 54.2, 134, 6.5, f'display:flex;align-items:center;gap:3mm;font-size:12.5pt;font-weight:800;color:{T};line-height:1', f"<span style='line-height:6.5mm'>خدماتنا</span><b style='flex:1;height:.35mm;background:{G}'></b>"))
    h.append(box(8, 60.7, 134, None, '', cols, 'serv'))
    # clinics
    ic = lambda k: FP.svg_whatsapp(11.2) if k == 'w' else FP.svg_phone(11.2)
    for x, (n, a, l, ph_) in zip((90.25, 36.5), CLIN):
        nums = ''.join(f"<span class=n>{ic(k)}<b>{v}</b></span>" for k, v in ph_)
        h.append(box(x, 90.5, 51.75, 20.5, 'background:#fff;border-radius:2.6mm'))
        h.append(tx(x+2.4, 91.1, 47, 10.5, 800, T, n, 1.5)); h.append(tx(x+2.4, 96.5, 47, 7.6, 700, D, a, 1.5, 'white-space:nowrap')); h.append(tx(x+2.4, 100.4, 47, 7.4, 700, D, l, 1.5, 'white-space:nowrap'))
        h.append(box(x+2.2, 105.4, 47.3, 4.4, 'display:flex;justify-content:space-between;direction:ltr', nums, ''))
    h.append(tx(36.5, 112.2, 105.5, 8.6, 700, '#fff', HOURS, 1.5))
    h.append(tx(36.5, 112.4, 50, 7.6, 600, '#fff', FP.HANDLE, 1.6, 'direction:ltr;text-align:left;font-family:Mont'))
    # QR
    q = segno.make(URL, error='m', boost_error=False); n = q.symbol_size(border=0)[0]; s = 21.6
    d = ''.join(f'M{x} {y}h1v1h-1z' for y, row in enumerate(q.matrix) for x, v in enumerate(row) if v)
    h.append(box(8, 89.4, 26, 28.4, 'background:#fff;border-radius:2.6mm'))
    h.append(box(8+(26-s)/2, 91.4, s, s, '', f"<svg viewBox='0 0 {n} {n}' style='width:100%;display:block' shape-rendering='crispEdges'><path d='{d}' fill='{D}'/></svg>"))
    h.append(tx(8, 113.2, 26, 7, 700, T, 'كل روابط العيادة', 1.5, 'text-align:center'))
    print('QR modules', n, 'module mm %.3f' % (s/n))
    css = f"""{FONT}@page{{size:{pw}mm {ph}mm;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{pw}mm;height:{ph}mm;overflow:hidden;-webkit-print-color-adjust:exact}}
#page{{position:relative;width:{pw}mm;height:{ph}mm;overflow:hidden;background:#fff}}#t{{position:absolute;left:{ox}mm;top:{ox}mm;width:{W}mm;height:{H}mm;direction:rtl;font-family:Cairo}}svg{{overflow:visible}}.a{{position:absolute}}
#team i{{display:inline-block;width:.35mm;height:2.8mm;background:{G};margin:0 2.2mm;vertical-align:-.3mm}}#serv{{display:flex;justify-content:space-between}}
#serv p{{display:flex;align-items:center;gap:1.5mm;height:5.35mm;font-size:8.8pt;font-weight:700;color:{D};white-space:nowrap;line-height:5.35mm}}#serv svg{{width:2.9mm;height:2.9mm;flex:none}}
.n{{display:flex;align-items:center;gap:.7mm;font-family:Mont;font-size:7.6pt;color:{T};white-space:nowrap}}"""
    return f"<!doctype html><html lang=ar><meta charset=utf-8><title>Zoom Dental Clinic</title><style>{css}</style><body><div id=page><div id=t>{''.join(h)}</div></div></body></html>"

def meta(p):
    with pikepdf.open(p, allow_overwriting_input=True) as d:
        for k in list(d.docinfo.keys()): del d.docinfo[k]
        if '/Metadata' in d.Root: del d.Root.Metadata
        d.docinfo['/Title'] = 'Zoom Dental Clinic, 150 x 120 mm'; d.docinfo['/Author'] = 'Zoom Dental Clinic'; d.save(p)
N = f'ZoomDental_EngineersGuide_150x120_{V}'
with sync_playwright() as p:
    b = browser(p); g = b.new_page()
    for ox, name in ((0, f'{N}_plain.pdf'), (B, 'bleed_rgb.pdf')):
        t = html(ox)
        if not ox: (OUT/f'{N}_source.html').write_text(t, encoding='utf-8')
        g.set_content(t); g.evaluate('document.fonts.ready')
        over = g.evaluate("""()=>[...document.querySelectorAll('.a')].filter(e=>e.scrollWidth>e.clientWidth+1&&e.tagName=='DIV').map(e=>e.innerText.slice(0,40)+' '+e.scrollWidth+'>'+e.clientWidth)"""); print('overflow', over)
        g.pdf(path=str(OUT/name), prefer_css_page_size=True, print_background=True)
    b.close()
src, cm = OUT/'bleed_rgb.pdf', OUT/f'{N}_bleed_CMYK.pdf'
def cmyk(i, o): subprocess.run([gs(),'-dBATCH','-dNOPAUSE','-dSAFER','-dQUIET','-sDEVICE=pdfwrite','-dProcessColorModel=/DeviceCMYK','-sColorConversionStrategy=CMYK','-dPDFSETTINGS=/prepress',
    '-dAutoFilterColorImages=false','-dColorImageFilter=/FlateEncode','-dDownsampleColorImages=false','-dEmbedAllFonts=true','-dSubsetFonts=true',f'-sOutputFile={o}',str(i)], check=True)
cmyk(src, cm); src.unlink()
mm = 72/25.4; o = (B+M)*mm; PW, PH = W*mm+2*o, H*mm+2*o; x0, x1, y0, y1 = o, o+W*mm, o, o+H*mm; g0, g1 = 8*mm, 4*mm
ops = ['0 0 0 1 K','0.25 w'] + [f'{x:.3f} {y+s*g1:.3f} m {x:.3f} {y+s*g0:.3f} l S' for x in (x0,x1) for y,s in ((y0,-1),(y1,1))] + [f'{x+s*g1:.3f} {y:.3f} m {x+s*g0:.3f} {y:.3f} l S' for y in (y0,y1) for x,s in ((x0,-1),(x1,1))]
d = pikepdf.Pdf.new(); pg = d.add_blank_page(page_size=(PW,PH)); pg.Contents = d.make_stream('\n'.join(ops).encode()); pg.Resources = pikepdf.Dictionary(); buf = io.BytesIO(); d.save(buf)
pg = PageObject.create_blank_page(width=PW, height=PH); pg.merge_transformed_page(PdfReader(str(cm)).pages[0], Transformation().translate(M*mm, M*mm)); pg.merge_page(PdfReader(buf).pages[0])
pg.trimbox = RectangleObject((x0,y0,x1,y1)); pg.bleedbox = RectangleObject((M*mm,M*mm,PW-M*mm,PH-M*mm))
w = PdfWriter(); w.add_page(pg); z = OUT/f'{N}_PRESS_cropmarks_CMYK.pdf'; w.write(str(z))
for f in (z, cm, OUT/f'{N}_plain.pdf'): meta(f)
subprocess.run([poppler('pdftoppm'),'-r','300','-png','-singlefile',str(OUT/f'{N}_plain.pdf'),str(OUT/f'{N}_300dpi')], check=True)
# checks on the exported press file
info = subprocess.run([poppler('pdfinfo'),str(z)],capture_output=True,text=True).stdout; print(re.findall(r'(Pages.*|Page size.*)', info), 'expected %.1f x %.1f' % (PW,PH))
rows = subprocess.run([poppler('pdffonts'),str(z)],capture_output=True,text=True).stdout.splitlines()[2:]; print('fonts', len(rows), 'not embedded', sum(r.split()[-5]=='no' for r in rows))
subprocess.run([gs(),'-dBATCH','-dNOPAUSE','-dQUIET','-sDEVICE=tiff32nc','-r300','-sOutputFile='+str(TMP/'c.tif'),str(z)],check=True)
c = np.asarray(Image.open(TMP/'c.tif')).astype(int); s = c.sum(2)/2.55; print('TAC max %.0f%%, px over 300: %d, over 260: %.3f%%' % (s.max(), (s>300).sum(), (s>260).mean()*100))
yy, xx = int(2/25.4*300), int(8/25.4*300); print('crop mark CMYK', c[yy, xx-4:xx+5].max(0)); print('teal CMYK %', (c[int(125/25.4*300), int(60/25.4*300)]/2.55).round())
subprocess.run([poppler('pdftoppm'),'-r','300','-png','-singlefile',str(z),str(TMP/'z')],check=True); print('QR:', cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(TMP/'z.png'))[1080:1520, 150:560])[0])
