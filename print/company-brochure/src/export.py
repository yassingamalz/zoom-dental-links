#!/usr/bin/env python3
"""bleed_rgb.pdf -> approval PDF (reading spreads) + press PDF (single pages, bleed, crop marks, CMYK) + checks."""
import subprocess, pathlib, sys, glob, tempfile
import pikepdf, cv2, numpy as np
from pypdf import PdfReader, PdfWriter, PageObject, Transformation
from pypdf.generic import RectangleObject
V = sys.argv[1] if len(sys.argv) > 1 else 'v1'
o = pathlib.Path(__file__).resolve().parent.parent/'out'; mm = 72/25.4
src, cm = o/'bleed_rgb.pdf', o/'bleed_cmyk.pdf'
W, H, B, M = 148*mm, 210*mm, 3*mm, 5*mm
def meta(p, title, **kw):
    with pikepdf.open(p, allow_overwriting_input=True) as d:
        for k in list(d.docinfo.keys()): del d.docinfo[k]
        if '/Metadata' in d.Root: del d.Root.Metadata
        d.docinfo['/Title'] = title; d.docinfo['/Author'] = 'Zoom Dental Clinic'
        d.Root.ViewerPreferences = pikepdf.Dictionary(Direction=pikepdf.Name.R2L) if kw.get('rtl') else pikepdf.Dictionary()
        d.save(p, compress_streams=True)
# approval: outer cover first, then the spreads
P = lambda: PdfReader(str(src)).pages
w = PdfWriter()
for l, r in [(0,19)] + [(i+1, i) for i in range(1,19,2)]:
    pg = PageObject.create_blank_page(width=2*W, height=H)
    for k, dx in ((l,0),(r,W)):
        q = P()[k]; q.cropbox = q.mediabox = q.trimbox = q.artbox = q.bleedbox = RectangleObject((B,B,B+W+(.6 if dx==0 else 0),B+H))   # tiny overlap: no hairline at the fold
        pg.merge_transformed_page(q, Transformation().translate(dx-B, -B))
    w.add_page(pg)
w.compress_identical_objects(); a = o/f'Zoom_Dental_Company_Brochure_{V}_preview.pdf'; w.write(str(a)); meta(a, 'Zoom Dental Clinic, company brochure')
# press
subprocess.run(['gs','-dBATCH','-dNOPAUSE','-dSAFER','-dQUIET','-sDEVICE=pdfwrite','-dProcessColorModel=/DeviceCMYK','-sColorConversionStrategy=CMYK',
 '-dAutoFilterColorImages=false','-dColorImageFilter=/FlateEncode','-dDownsampleColorImages=false','-dEmbedAllFonts=true','-dSubsetFonts=true','-dPDFSETTINGS=/prepress',
 '-dDownsampleColorImages=false',f'-sOutputFile={cm}',str(src)],check=True)
off = M; PW, PH = W+2*(B+M), H+2*(B+M); t0x, t1x, t0y, t1y = B+M, B+M+W, B+M, B+M+H; g0, g1 = 8*mm, 4*mm
ops = ['0 0 0 1 K','0.25 w']
for x in (t0x,t1x):
    for y,s in ((t0y,-1),(t1y,1)): ops.append(f'{x:.3f} {y+s*g1:.3f} m {x:.3f} {y+s*g0:.3f} l S')
for y in (t0y,t1y):
    for x,s in ((t0x,-1),(t1x,1)): ops.append(f'{x+s*g1:.3f} {y:.3f} m {x+s*g0:.3f} {y:.3f} l S')
mk = o/'marks.pdf'; d = pikepdf.Pdf.new(); pg = d.add_blank_page(page_size=(PW,PH)); pg.Contents = d.make_stream('\n'.join(ops).encode()); pg.Resources = pikepdf.Dictionary(); d.save(mk)
w = PdfWriter(); art = PdfReader(str(cm))
for q in art.pages:
    pg = PageObject.create_blank_page(width=PW, height=PH)
    pg.merge_transformed_page(q, Transformation().translate(off, off)); pg.merge_page(PdfReader(str(mk)).pages[0])
    pg.trimbox = RectangleObject((t0x,t0y,t1x,t1y)); pg.bleedbox = RectangleObject((M,M,PW-M,PH-M)); w.add_page(pg)
w.compress_identical_objects(); z = o/f'Zoom_Dental_Company_Brochure_{V}_PRESS_CMYK.pdf'; w.write(str(z)); meta(z, 'Zoom Dental Clinic, company brochure, print', rtl=True)
# checks on the exported files
print(subprocess.run(f"pdfinfo {z} | grep -E 'Pages|Page size|File size'; echo not embedded: $(pdffonts {z} | awk 'NR>2' | grep -cE ' no +(yes|no) +(yes|no) +[0-9]'); pdffonts {z} | awk 'NR>2{{print $1}}' | sed 's/.*+//' | sort | uniq -c",shell=True,capture_output=True,text=True).stdout)
with tempfile.TemporaryDirectory() as t:
    subprocess.run(['gs','-dBATCH','-dNOPAUSE','-dQUIET','-sDEVICE=tiff32nc','-r100',f'-sOutputFile={t}/c%02d.tif',str(z)],check=True)
    from PIL import Image
    for n, f in enumerate(sorted(glob.glob(t+'/c*.tif')),1):
        c = np.asarray(Image.open(f)).astype(np.uint16); s = c.sum(2)/2.55
        if n == 1:
            y = int((PH-(t1y+6*mm))/72*100); x = int(t0x/72*100); print('mark CMYK', c[y,x-2:x+3].max(0))
        print(n, 'TAC max %.0f, over 300: %.2f%%' % (s.max(), (s>300).mean()*100), end=' | ')
    print()
    subprocess.run(['pdftoppm','-r','300','-f','10','-l','11','-png',str(z),t+'/q'],check=True)
    for f in sorted(glob.glob(t+'/q*.png')):
        im = cv2.imread(f); h = im.shape[0]; ok = [cv2.QRCodeDetector().detectAndDecode(im[int(h*.62):int(h*.88), a:b])[0] for a,b in ((0,im.shape[1]//3),(im.shape[1]*2//3,im.shape[1]))]; print(ok)
