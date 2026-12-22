"""Review flyer: v12 source -> v13 (values of 3 Dec 2026) -> v14 (DENTAL CLINIC heavier, A5 148x210)."""
import re, sys, json, subprocess, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
def sub1(p, f, h):
    assert len(re.findall(p, h)) == 1, p; return re.sub(p, f, h)
def logo(h, ds, dcy, dstroke, dash):
    pz = r'<path transform="translate\(361\.345,317\.896\)" d="([^"]+)" fill="#0A7183" stroke="#0A7183" stroke-width="1\.5" stroke-linejoin="round"/>'
    h = sub1(pz, lambda m: '<g transform="translate(513.0,245.0) scale(1.08) translate(-513.0,-245.0)">'
        f'<path transform="translate(361.345,317.896)" d="{m[1]}" fill="#0A7183" stroke="#0A7183" stroke-width="{3.2/1.08:.4f}" stroke-linejoin="round"/></g>', h)
    pd = r'<path transform="translate\(415\.353,350\.755\)" d="([^"]+)" fill="#0A7183" stroke="#0A7183" stroke-width="0\.9" stroke-linejoin="round"/>'
    h = sub1(pd, lambda m: f'<g transform="translate(513.0,{dcy}) scale({ds}) translate(-513.0,-341.5)">'
        f'<path transform="translate(415.353,350.755)" d="{m[1]}" fill="#0A7183" stroke="#0A7183" stroke-width="{dstroke/ds:.4f}" stroke-linejoin="round"/></g>', h)
    w, y, t = dash
    for old, x in (('364', 352), ('622', 674 - w)):
        o = f'<rect x="{old}" y="339" width="41" height="3" fill="#0A7183"/>'; assert h.count(o) == 1
        h = h.replace(o, f'<rect x="{x}" y="{y}" width="{w}" height="{t}" fill="#0A7183"/>')
    return h
CH = {2:(1.15,600),3:(1.15,600),4:(1.15,600),7:(1.15,600),8:(1.15,600),9:(1.15,800),10:(1.06,700),11:(1.06,700),
      12:(1.12,700),14:(1.12,700),16:(1.12,700),18:(1.12,700),13:(1.12,600),15:(1.12,600),17:(1.12,600),19:(1.12,600)}
def body(h):
    parts = re.split(r'(<svg style="position:absolute;left:0;top:0"[^>]*>)', h)
    parts[4] = parts[4].replace('fill="#0A7183" fill-rule="evenodd"/>', 'fill="#0A7183" fill-rule="evenodd" stroke="#0A7183" stroke-width="1" stroke-linejoin="round"/>')
    h = ''.join(parts); assert h.count('stroke-width="1" stroke-linejoin="round"/>') == 2
    i = -1
    def e(m):
        nonlocal i; i += 1
        if i not in CH: return m[0]
        f, w = CH[i]; s = re.sub(r'font-weight:\d+', f'font-weight:{w}', m[0], count=1)
        return re.sub(r'font-size:([\d.]+)px', lambda n: f'font-size:{float(n[1])*f:.2f}px', s, count=1)
    h = re.sub(r'<div class="t"[^>]*>', e, h); assert i == 19
    return h
def measure(h):
    open('_m.html','w').write(h); out = []; cw, ch = 140*96/25.4, 210*96/25.4
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox']); pg = b.new_page(viewport={'width':round(cw),'height':round(ch)}, device_scale_factor=2048/cw)
        pg.goto('file:///home/claude/rv/_m.html'); pg.wait_for_timeout(1200)
        pg.add_style_tag(content='#stage svg,#stage img{visibility:hidden} .t{visibility:hidden} body,#page,#stage{background:#000 !important} #stage>div:not(.t){visibility:hidden}')
        for i in range(20):
            pg.evaluate(f"document.querySelectorAll('.t').forEach((e,j)=>{{e.style.visibility=j=={i}?'visible':'hidden';e.style.color='#fff';e.querySelectorAll('span').forEach(s=>s.style.color='#fff')}})")
            pg.screenshot(path='/tmp/_m.png', clip={'x':0,'y':0,'width':cw,'height':ch})
            a = np.array(Image.open('/tmp/_m.png').convert('L').resize((2048,3072))) > 100
            ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]; out.append((xs[0]/2, (xs[-1]+1)/2, ys[0]/2, (ys[-1]+1)/2))
        b.close()
    return out
def anchor(h, A, N):
    i = -1
    def f(m):
        nonlocal i; i += 1
        if i not in CH: return m[0]
        a, n = A[i], N[i]
        dx = a[0]-n[0] if i in (2,3,4,11) else (a[0]+a[1]-n[0]-n[1])/2
        dy = (a[2]+a[3]-n[2]-n[3])/2
        return re.sub(r'left:([-\d.]+)px;top:([-\d.]+)px', lambda q: f'left:{float(q[1])+dx:.2f}px;top:{float(q[2])+dy:.2f}px', m[0], count=1)
    return re.sub(r'<div class="t"[^>]*>', f, h)
def page(h, wide_mm, bleed):
    """Re-page to wide_mm x 210. Content keeps its size and is centred; frame, band and clips widen."""
    K = 140/1024; S = (wide_mm-140)/2/K; B = bleed/K
    if S:
        def w(d):       # move the straight sides of a frame path outwards
            return d
        n = lambda v: f'{v:.2f}'
        rep = [('M54,18H970A36,36 0 0 1 1006,54V1485A36,36 0 0 1 970,1521H54A36,36 0 0 1 18,1485V54A36,36 0 0 1 54,18Z', None),
               ('M54.5,32.5H969.5A22,22 0 0 1 991.5,54.5V1484.5A22,22 0 0 1 969.5,1506.5H54.5A22,22 0 0 1 32.5,1484.5V54.5A22,22 0 0 1 54.5,32.5Z', None),
               ('M54.7,33.2H969.3A21.5,21.5 0 0 1 990.8,54.7V1484.3A21.5,21.5 0 0 1 969.3,1505.8H54.7A21.5,21.5 0 0 1 33.2,1484.3V54.7A21.5,21.5 0 0 1 54.7,33.2Z', None),
               ('M54.0,25.25H970.0A28.75,28.75 0 0 1 998.75,54.0V1485.0A28.75,28.75 0 0 1 970.0,1513.75H54.0A28.75,28.75 0 0 1 25.25,1485.0V54.0A28.75,28.75 0 0 1 54.0,25.25Z', None)]
        for d, _ in rep:
            assert d in h
            m = re.match(r'M([\d.]+),([\d.]+)H([\d.]+)A([\d.]+),\4 0 0 1 ([\d.]+),([\d.]+)V([\d.]+)A\4,\4 0 0 1 \3,([\d.]+)H\1A\4,\4 0 0 1 ([\d.]+),', d)
            x0, y0, x1, r, X, ya, yb, Y, x = map(float, m.groups())
            nd = (f'M{n(x0-S)},{y0}H{n(x1+S)}A{r},{r} 0 0 1 {n(X+S)},{ya}V{yb}A{r},{r} 0 0 1 {n(x1+S)},{Y}H{n(x0-S)}A{r},{r} 0 0 1 {n(x-S)},{yb}V{ya}A{r},{r} 0 0 1 {n(x0-S)},{y0}Z')
            h = h.replace(d, nd)
        cy = 1127.26-(884.3**2-512**2)**.5; y = cy+(884.3**2-572**2)**.5
        d = 'M0,1127.26A884.3,884.3 0 0 0 1024,1127.26L1024,1540L0,1540Z'; assert d in h
        h = h.replace(d, f'M-60,{y:.2f}A884.3,884.3 0 0 0 1084,{y:.2f}L1084,1540L-60,1540Z')
    PW, PH = 1024+2*S+2*B, 1536+2*B; pw, ph = wide_mm+2*bleed, 210+2*bleed; s = 96/25.4*K
    h = h.replace('size:140.0mm 210.0mm', f'size:{pw}mm {ph}mm').replace('width:140.0mm;height:210.0mm', f'width:{pw}mm;height:{ph}mm')
    h = re.sub(r'#stage\{position:absolute;left:0;top:0;width:[\d.]+px;height:[\d.]+px;transform:scale\([\d.]+,[\d.]+\)',
               f'#stage{{position:absolute;left:0;top:0;width:{PW:.3f}px;height:{PH:.3f}px;transform:scale({s:.8f},{s:.8f})', h)
    a = h.index('<div id="stage">')+len('<div id="stage">'); e = h.rindex('</div></div></body>')
    inner = h[a:e].replace('<svg style="position:absolute;left:0;top:0"', '<svg style="position:absolute;left:0;top:0;overflow:visible"')
    return h[:a]+f'<div style="position:absolute;left:{S+B:.3f}px;top:{B:.3f}px;width:1024px;height:1536px">'+inner+'</div>'+h[e:]
src = open('v12.html', encoding='utf-8').read()
b = body(src); b = anchor(b, measure(src), measure(b))
v13 = logo(b, 1.15, 350.5, 1.5, (37, 348.75, 3.5))
v14 = logo(b, 1.345, 353.0, 2.3, (21, 350.7, 4.6))
for n, h in (('v13_140', page(v13,140,0)), ('v14_plain', page(v14,148,0)), ('v14_bleed', page(v14,148,3))):
    open(n+'.html','w',encoding='utf-8').write(h.replace('ZoomDental_ReviewStand_140x210_v12','ZoomDental_ReviewStand_A5_v14'))
