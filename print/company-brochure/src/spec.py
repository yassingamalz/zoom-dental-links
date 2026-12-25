"""One-page Arabic print sheet for the print shop."""
import pathlib
from tools import browser
from build import FONT, T, D, G, MK
from playwright.sync_api import sync_playwright
o = pathlib.Path(__file__).resolve().parent.parent/'out'
rows = [('المقاس بعد القص','A5 طولي، 148 × 210 مم'),('عدد الصفحات','20 صفحة (5 أفرخ A4 مطوية)'),('التجليد','دبوس من <b>الجهة اليمنى</b>، لأن الكتيب يبدأ بالعربي'),
('ترتيب الصفحات','الملف مرتب من 1 إلى 20: صفحة 1 الغلاف العربي، وصفحة 20 الغلاف الإنجليزي'),('صفحتا المنتصف','10 و 11 تصميم واحد متصل على فرخ واحد. صفحة 10 على اليمين و 11 على اليسار'),
('الألوان','CMYK، أربعة ألوان وجهين'),('الزيادة','3 مم من كل جهة، مع علامات القص'),('الورق (اقتراح)','الغلاف كوشيه 300 جم مع سلوفان مط، والداخل كوشيه 150 جم'),
('المقياس','طباعة 100% بدون تصغير أو تكبير')]
h = f"""<html dir=rtl><meta charset=utf-8><title>Print sheet</title><style>{FONT}@page{{size:A4;margin:0}}*{{-webkit-print-color-adjust:exact}}body{{margin:0;padding:22mm;font-family:Cairo;color:{D};font-size:13pt;line-height:1.7}}
h1{{font-size:24pt;color:{T};margin:6mm 0 2mm;font-weight:800}}td{{border-bottom:.3mm solid #BFD9DD;padding:3.2mm 0;vertical-align:top}}td:first-child{{width:48mm;font-weight:700;color:{T}}}</style>
<img src='{MK}' width=80><h1>تعليمات طباعة كتيب الشركات</h1><table style='border-collapse:collapse;width:100%'>{''.join(f'<tr><td>{a}<td>{b}' for a,b in rows)}</table>
<p style='border-right:1.2mm solid {G};padding-right:4mm;margin-top:9mm;font-weight:700'>قبل طباعة الكمية: نسخة واحدة مطبوعة ومجلّدة للمراجعة، مع تجربة رمزي QR في صفحتي المنتصف بالموبايل.</p></html>"""
(o/'spec.html').write_text(h, encoding='utf-8')
with sync_playwright() as p:
    b=browser(p); g=b.new_page(); g.goto((o/'spec.html').as_uri()); g.pdf(path=str(o/'Print_instructions_AR.pdf'),prefer_css_page_size=True,print_background=True); b.close()
import pikepdf
with pikepdf.open(o/'Print_instructions_AR.pdf', allow_overwriting_input=True) as d:
    for k in list(d.docinfo.keys()): del d.docinfo[k]
    d.docinfo['/Title'] = 'Zoom Dental Clinic, print sheet'; d.save(o/'Print_instructions_AR.pdf')
