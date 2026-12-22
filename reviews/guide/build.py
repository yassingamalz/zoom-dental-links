import base64, segno
from PIL import Image
from playwright.sync_api import sync_playwright
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
im=Image.open('s3_full.png').convert('RGB'); im.crop((0,0,1208,1165)).save('s3.png')
fonts="".join(f"@font-face{{font-family:Cairo;font-weight:{w};src:url(data:font/woff2;base64,{b64(f'fonts/Cairo-{w}.woff2')})}}" for w in (400,600,700,800))
T="https://zoom-dental-links.zoomdentalcliniccairo.workers.dev/reviews?src=ipad"
P="https://zoom-dental-links.zoomdentalcliniccairo.workers.dev/reviews"
S="https://docs.google.com/spreadsheets/d/12eImD3ermXPTQr-J4wURAYQmQNjeJK-3SbCTpQZUpU0/edit"
qr=lambda u:segno.make(u,error='m').svg_inline(scale=4,border=2,dark='#01525A')
img=lambda n:f"<img src='data:image/png;base64,{b64(n)}'>"
ltr=lambda t:f"<bdi dir=ltr>{t}</bdi>"
link=lambda u:f"<a class=url dir=ltr href='{u}'>{u.replace('https://','').replace('/','/<wbr>')}</a>"
html=f"""<!doctype html><html lang=ar dir=rtl><meta charset=utf-8><title>دليل صفحة تقييم المرضى - Zoom Dental Clinic</title><style>{fonts}
@page{{size:A4;margin:15mm 16mm 17mm}}*{{box-sizing:border-box}}
body{{margin:0;font:400 11.5pt/1.75 Cairo;color:#16323a}}
.page{{break-after:page}}.page:last-child{{break-after:auto}}
h1{{font:800 24pt/1.4 Cairo;color:#01525A;margin:0 0 2mm}}h2{{font:800 17pt/1.4 Cairo;color:#01525A;margin:0 0 3mm;padding-bottom:1.5mm;border-bottom:.6mm solid #0A7183}}
h3{{font:700 12.5pt/1.5 Cairo;color:#0A7183;margin:5mm 0 1mm}}p{{margin:0 0 2.5mm}}
ol,ul{{margin:0 0 2mm;padding-inline-start:6mm}}li{{margin-bottom:1.3mm}}li::marker{{color:#0A7183;font-weight:700}}
.brand{{color:#0A7183;font-weight:700;font-size:10.5pt}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin:4mm 0}}
.card{{border:.3mm solid #c9dde1;border-radius:3mm;padding:4mm;text-align:center;break-inside:avoid}}
.card svg{{width:48mm;height:48mm}}.card h3{{margin:0}}
.url{{display:block;font-size:9pt;line-height:1.5;color:#0A7183;text-decoration:none;overflow-wrap:anywhere}}
.shot{{break-inside:avoid}}.shot div{{height:90mm;background:#edf4f7;border-radius:3mm;padding:2.5mm;display:flex;align-items:center;justify-content:center}}
.shot img{{max-width:100%;max-height:100%;border-radius:2mm}}.shot p{{font-size:10.5pt;line-height:1.6;margin:1.5mm 0 0}}
b{{font-weight:700}}table{{width:100%;border-collapse:collapse;margin:2mm 0 3mm;font-size:10.8pt}}td,th{{border-bottom:.25mm solid #c9dde1;padding:1.7mm 2mm;text-align:start;vertical-align:top}}th{{background:#0A7183;color:#fff;font-weight:700}}td:first-child{{font-weight:600;width:45mm}}
.note{{background:#edf4f7;border-radius:3mm;padding:3mm 4mm;margin:3mm 0}}
</style>
<section class=page><div class=brand>{ltr('Zoom Dental Clinic')}</div><h1>دليل صفحة تقييم المرضى</h1>
<p>بعد الكشف، المريض بيملا تقييم قصير على تابلت العيادة أو من موبايله. التقييم بيتسجل لوحده في ملف جوجل خاص بالعيادة، ومفيش أي تقييم بيتنشر للناس.</p>
<div class=two><div class=card><h3>لينك التابلت</h3>{qr(T)}{link(T)}</div><div class=card><h3>لينك موبايل المريض</h3>{qr(P)}{link(P)}</div></div>
<h3>الفرق بين اللينكين</h3>
<table><tr><th></th><th>التابلت</th><th>موبايل المريض</th></tr>
<tr><td>عدد التقييمات</td><td>من غير حد، مريض ورا التاني</td><td>تقييم واحد كل 6 ساعات من نفس الموبايل</td></tr>
<tr><td>بعد الإرسال</td><td>الصفحة بترجع فاضية بعد 45 ثانية</td><td>بتفضل على رسالة الشكر</td></tr>
<tr><td>تقييم جوجل</td><td>كود المريض يصوره بموبايله</td><td>زرار بيفتح صفحة التقييم على جوجل</td></tr></table>
<p>الصفحة بالعربي، وفيها زرار {ltr('EN')} فوق للي يفضل الإنجليزي.</p></section>

<section class=page><h2>المريض بيملا إيه</h2><p>الاسم والتقييم العام بس هما الإجباريين. البيانات اللي في الصور للتوضيح.</p>
<div class=two style="gap:4mm 6mm"><div class=shot><div>{img('s1.png')}</div><p><b>1. بياناته.</b> الاسم، ورقم الموبايل لو حابب، وعرف العيادة منين.</p></div>
<div class=shot><div>{img('s2.png')}</div><p><b>2. زيارته.</b> الدكتور اللي عالجه وسبب الزيارة، ويقدر يختار أكتر من خدمة.</p></div>
<div class=shot><div>{img('s3.png')}</div><p><b>3. تقييمه.</b> من 1 (سيئ جدًا) لـ 5 (عجبني). مع كل تقييم بتفتح خانة يكتب فيها السبب. بعدها يقدر يقيّم الدكتور والنظافة والانتظار والاستقبال والسعر، ويكتب مقترحاته.</p></div>
<div class=shot><div>{img('s4.png')}</div><p><b>4. الإرسال.</b> يدوس "ابعت التقييم" فتظهر رسالة الشكر، ومعاها كود لو حابب يكتب رأيه على جوجل كمان.</p></div></div></section>

<section class=page><h2>العيادة بتشوف التقييمات فين</h2>
<p>في ملف {ltr('Google Sheets')} اسمه {ltr('Zoom Dental — Patient feedback')}، جوه {ltr('Google Drive')} بتاع العيادة في فولدر {ltr('Marketing / 06_ADMIN')}. لازم تكون داخل بحساب جوجل بتاع العيادة عشان يفتح.</p>
{link(S)}
<table style="margin-top:4mm"><tr><th>الصفحة جوه الملف</th><th>فيها إيه</th></tr>
<tr><td>{ltr('Feedback')}</td><td>كل تقييم في سطر: التاريخ، بيانات المريض، الدكتور، سبب الزيارة، النجوم والأسباب، والمقترحات. النجوم ملونة من الأحمر (1) للأخضر (5).</td></tr>
<tr><td>{ltr('Summary')}</td><td>عدد التقييمات، المتوسط العام ومتوسط كل جزء، وعدد التقييمات اللي أخدت نجمة أو اتنين.</td></tr></table>
<p>آخر عمود في {ltr('Feedback')} اسمه "ملاحظات العيادة". اكتبوا فيه اللي اتعمل مع المريض، زي "كلمناه يوم الأحد".</p>
<div class=note>ما تغيروش ترتيب الأعمدة ولا أساميها، لأن الصفحة بتسجل التقييمات على الترتيب ده.</div>
<h2 style="margin-top:8mm">الاستخدام كل يوم</h2>
<ol><li>قبل ما تدي التابلت للمريض، اتأكد إن الصفحة فاضية وباللغة اللي هو عايزها. الصفحة بتفضل على آخر لغة اتختارت.</li>
<li>سيب المريض يملا براحته من غير ما حد يبص على إجاباته.</li>
<li>بعد رسالة الشكر استنى 45 ثانية، أو دوس "تقييم جديد" للمريض اللي بعده.</li></ol>
<h3>لو حصلت مشكلة</h3>
<table><tr><td>المريض ساب التقييم في النص</td><td>اعمل تحديث للصفحة، أو امسح اسمه ورقمه قبل ما تدي التابلت لحد تاني.</td></tr>
<tr><td>ظهرت رسالة "التقييم ما اتبعتش"</td><td>اتأكد من الواي فاي ودوس "ابعت التقييم" تاني. اللي اتكتب مش هيضيع طول ما الصفحة مفتوحة.</td></tr>
<tr><td>الصفحة مش بتفتح</td><td>جرب أي موقع تاني على التابلت. لو مش بيفتح برضه تبقى المشكلة في النت.</td></tr></table></section>

<section class=page><h2>تجهيز التابلت</h2><p>بيتعمل مرة واحدة. بعده التابلت يفضل على صفحة التقييم، والمريض ما يقدرش يخرج منها من غير الرقم السري.</p>
<h3>لو التابلت أندرويد (سامسونج ولينوفو وغيرهم)</h3>
<ol><li>نزّل برنامج {ltr('Fully Kiosk Browser')} من {ltr('Google Play')} وافتحه.</li>
<li>حط لينك التابلت في خانة {ltr('Start URL')}. أسهل طريقة إنك تبعته لنفسك وتعمل نسخ ولصق.</li>
<li>اسحب من حرف الشاشة الشمال عشان تفتح القائمة، وادخل على {ltr('Settings')}.</li>
<li>في {ltr('Device Management')} شغّل {ltr('Keep Screen On')}.</li>
<li>في {ltr('Web Auto Reload')} شغّل التحديث عند عدم الاستخدام ({ltr('Auto Reload on Idle')}) على 300 ثانية، ولو لقيت {ltr('Skip Auto Reload If Showing the Start URL')} سيبها مقفولة. كده لو مريض ساب التقييم في النص، الصفحة تفضى لوحدها بعد 5 دقايق.</li>
<li>في {ltr('Kiosk Mode')} اكتب رقم سري في {ltr('Kiosk Mode PIN')} الأول، وبعدها شغّل {ltr('Enable Kiosk Mode')}.</li>
<li>لو طلب يبقى هو الشاشة الرئيسية ({ltr('Home App')})، وافق.</li></ol>
<p>عشان تخرج: اسحب من الشمال واكتب الرقم السري. قفل التابلت محتاج رخصة {ltr('PLUS')}: حوالي 10.99 دولار للجهاز غير الضريبة، وبتتدفع مرة واحدة. تقدر تجربه الأول ببلاش، بس هتظهر علامة على الشاشة.</p>
<h3>لو التابلت آيباد</h3>
<ol><li>افتح لينك التابلت في {ltr('Safari')}.</li>
<li>ادخل {ltr('Settings > Accessibility > Guided Access')} وشغّلها.</li>
<li>من {ltr('Passcode Settings')} اعمل رقم سري، ومن {ltr('Display Auto-Lock')} اختار أطول مدة.</li>
<li>ارجع لصفحة التقييم ودوس 3 مرات ورا بعض على الزرار اللي فوق، أو زرار {ltr('Home')} في الأجهزة القديمة.</li>
<li>دوس {ltr('Start')}. عشان تخرج، دوس 3 مرات تاني واكتب الرقم السري.</li></ol>
<div class=note><b>قبل أول يوم شغل:</b> ابعت تقييم تجربة من التابلت نفسه، وافتح الملف واتأكد إنه وصل، وبعدين امسح السطر بتاعه.</div>
</section></html>"""
open('guide.html','w').write(html)
O='Zoom_Dental_دليل_صفحة_التقييم.pdf'
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page();g.set_content(html,wait_until='load');g.evaluate('document.fonts.ready')
    g.pdf(path=O,prefer_css_page_size=True,print_background=True,display_header_footer=True,header_template='<i></i>',footer_template="<div style='font-size:8px;width:100%;text-align:center;color:#567'><span class=pageNumber></span> / <span class=totalPages></span></div>")
