import segno,base64,re,sys,math
from playwright.sync_api import sync_playwright
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
W,H=921,1300; BL='#0b3f9f'; RD='#e30613'; BK='#0a0a0a'
o=[]; T=[]
def a(s): o.append(s)
def t(s,x0,x1,yc,w=800,c=BK,mx=99,font='Cairo',ls=0,sx=1): 
  o.append(f'<g class="t" data-x0="{x0}" data-x1="{x1}" data-yc="{yc}" data-w="{w}" data-c="{c}" data-mx="{mx}" data-f="{font}" data-ls="{ls}" data-sx="{sx}">{s}</g>')
def rpoly(pts,r):
  n=len(pts);d=''
  for i in range(n):
    p0,p,p1=pts[i-1],pts[i],pts[(i+1)%n]
    def to(q):
      L=math.dist(p,q);return (p[0]+(q[0]-p[0])*r/L,p[1]+(q[1]-p[1])*r/L)
    s,e=to(p0),to(p1); d+=f"{'M' if i==0 else 'L'}{s[0]:.2f} {s[1]:.2f}Q{p[0]} {p[1]} {e[0]:.2f} {e[1]:.2f}"
  return d+'Z'
def lg(i,st,x1=0,y1=0,x2=0,y2=1,ex=''):
  return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" {ex}>'+''.join(f'<stop offset="{p}" stop-color="{c}" stop-opacity="{q}"/>' for p,c,q in st)+'</linearGradient>'
def rg(i,st): return f'<radialGradient id="{i}">'+''.join(f'<stop offset="{p}" stop-color="{c}" stop-opacity="{q}"/>' for p,c,q in st)+'</radialGradient>'
TP='M28 700C28 560 130 428 275 424C350 424 380 466 430 466C490 466 500 422 590 422C715 424 812 560 812 690C812 790 757 870 738 945C715 1060 690 1240 652 1350C625 1430 592 1491 554 1491C515 1491 500 1420 485 1360C460 1250 455 1136 410 1136C365 1136 345 1250 325 1360C312 1430 295 1492 258 1492C215 1492 190 1420 165 1340C130 1220 118 1070 100 965C82 880 28 810 28 700Z'
defs=(lg('bb',[(0,'#0a4bb8',1),(1,'#062f86',1)])+lg('rr',[(0,'#f2101c',1),(1,'#cf0511',1)])
+lg('bg',[(0,'#eef7ff',1),(.25,'#ffffff',1),(.6,'#f4faff',1),(1,'#d5ebff',1)])
+lg('cn',[(0,'#0a5fe0',1),(1,'#1190ff',1)])
+lg('lf',[(0,'#052f8a',1),(.22,'#0a62df',1),(.5,'#1190f5',1),(.72,'#0d6fe0',1),(.8,'#4fb0fb',.85),(1,'#d8eeff',0)],0,200,0,775,'gradientUnits="userSpaceOnUse"')
+lg('fd',[(0,'#fff',1),(.62,'#fff',1),(1,'#fff',0)],0,0,275,0,'gradientUnits="userSpaceOnUse"')
+lg('bt',[(0,'#3aa0ff',1),(.3,'#0f6be6',1),(1,'#0847b5',1)])
+lg('rb',[(0,'#ff2030',1),(1,'#cc0713',1)],0,0,1,1)
+lg('cell',[(0,'#ffffff',1),(1,'#eef3fb',1)])
+lg('ring',[(0,'#f4f4f4',1),(.3,'#77787c',1),(.5,'#dfe1e4',1),(.75,'#5a5b60',1),(1,'#b9bbc0',1)],0,0,1,1)
+lg('gl',[(0,'#63b4f2',1),(.38,'#9fd2f8',1),(.5,'#ffffff',1),(.58,'#f2f9ff',1),(.72,'#8ccaf7',1),(1,'#4ea6ea',1)],0,.15,1,.95)
+lg('hd',[(0,'#4d4e53',1),(.3,'#f6f6f7',1),(.55,'#a5a7ab',1),(.8,'#54555a',1),(1,'#8d8f94',1)],0,0,1,0)
+lg('gr',[(0,'#77797e',1),(.3,'#fafafa',1),(.65,'#c3c4c7',1),(1,'#66686c',1)],0,0,1,0)
+lg('rf',[(0,'#fff',.55),(1,'#fff',0)],0,0,0,1)
+lg('rm',[(0,'#fff',.6),(1,'#fff',0)],0,639,0,700,'gradientUnits="userSpaceOnUse"')
+rg('sh',[(0,'#04256b',.75),(1,'#04256b',0)])+rg('gs',[(0,'#5e8fc9',.35),(1,'#5e8fc9',0)])
+f'<clipPath id="tc"><path d="{TP}"/></clipPath><mask id="mf" maskUnits="userSpaceOnUse" x="-40" y="0" width="400" height="900"><rect x="-40" y="0" width="400" height="900" fill="url(#fd)"/></mask><mask id="mr" maskUnits="userSpaceOnUse" x="-40" y="600" width="400" height="200"><rect x="-40" y="600" width="400" height="200" fill="url(#rm)"/></mask>')
# ---- background
a('<rect x="-40" y="-40" width="1001" height="1380" fill="url(#bg)"/>')
a('<g mask="url(#mf)"><path d="M-40 190C0 270 60 335 135 352C200 372 262 420 290 490V790H-40Z" fill="url(#lf)"/></g>')
a('<path d="M-40 -40H128C70 5 14 60 2 160L-40 240Z" fill="#7cc4ff"/><path d="M-40 -40H112C58 5 4 60 -6 160L-40 240Z" fill="url(#cn)"/>')
a('<path d="M961 -40H806C866 5 908 60 919 150L961 260Z" fill="#8bcbff"/><path d="M961 -40H822C880 5 916 60 927 150L961 240Z" fill="url(#cn)"/>')
a('<path d="M-40 20C-14 190 40 292 140 326V356C60 338 -4 276 -40 196Z" fill="#fff"/><path d="M-40 20C-14 190 40 292 140 326V352C60 334 -4 272 -40 190Z" fill="url(#rb)"/>')
a('<path d="M-40 812C30 745 110 706 215 690C120 722 30 780 -40 880Z" fill="#fff" opacity=".85"/>')
a('<path d="M-40 838C0 925 60 985 150 1010H790C860 985 915 900 961 770V1340H-40Z" fill="#a9d8ff"/><path d="M-40 862C5 945 70 1000 150 1020H800C870 995 922 920 961 806V1340H-40Z" fill="url(#bt)"/>')
a('<path d="M60 1340C260 1300 430 1290 520 1230C600 1180 760 1160 961 1010V1060C800 1190 640 1230 560 1280C500 1318 420 1330 330 1340Z" fill="#cfe9ff" opacity=".75"/><path d="M-40 1240C120 1300 300 1320 520 1340H-40Z" fill="#2f95ff" opacity=".6"/>')
# ---- mirror + tooth
a('<g transform="translate(0,269) scale(.25)">')
a('<ellipse cx="430" cy="1490" rx="430" ry="38" fill="url(#sh)"/>')
a('<g transform="translate(882,590) rotate(10.2)"><rect x="-28" y="-10" width="56" height="400" fill="url(#hd)" stroke="#3d3e42" stroke-width="3"/><path d="M-34 372H34L44 402V902Q44 918 28 918H-28Q-44 918 -44 902V402Z" fill="url(#gr)" stroke="#55565a" stroke-width="4"/>'+''.join(f'<path d="M-42 {y}H42" stroke="#6d6f74" stroke-width="3" opacity=".45"/>' for y in range(420,900,13))+'</g>')
a('<g transform="rotate(-8 772 342)"><ellipse cx="772" cy="342" rx="234" ry="260" fill="url(#gl)" stroke="#3f4044" stroke-width="38"/><ellipse cx="772" cy="342" rx="234" ry="260" fill="none" stroke="url(#ring)" stroke-width="29"/></g></g>')
im=b('v2/tooth.png')
tooth=f'<g transform="translate(0,269) scale(.25)"><g clip-path="url(#tc)"><image href="data:image/png;base64,{im}" x="0" y="400" width="840" height="1120" preserveAspectRatio="none"/></g></g>'
a(f'<g mask="url(#mr)"><g transform="translate(0,1285.5) scale(1,-1)">{tooth}</g></g>')
a(tooth)
# ---- logo
a('<circle cx="152" cy="142" r="128" fill="url(#gs)"/><circle cx="150.500" cy="137" r="121" fill="#fff"/><circle cx="150.500" cy="136" r="118" fill="#01525A"/>')
ms=open('mark.svg').read(); vb=re.search(r'viewBox="([^"]+)"',ms)[1]; inner=re.sub(r'<metadata>.*?</metadata>','',re.sub(r'^.*?<svg[^>]*>|</svg>\s*$','',ms,flags=re.S),flags=re.S)
MARK=lambda x,y,w,ht:f'<svg class="mk" data-b="{x},{y},{w},{ht}" viewBox="{vb}" overflow="visible">{inner}</svg>'
a(MARK(64.500,50,172,172))
a('<path id="arc" d="M57.500 136A93 93 0 0 1 243.500 136" fill="none"/><text font-family="Montserrat" font-weight="700" font-size="19" letter-spacing="2.300" fill="#fff" text-anchor="middle"><textPath href="#arc" startOffset="50%">ZOOM DENTAL CLINIC</textPath></text>')
# ---- header
a(f'<path d="M282 31V227" stroke="{BL}" stroke-width="3.500" stroke-linecap="round"/>')
t(f'<tspan fill="#0a2f86">عيادات </tspan><tspan fill="{RD}">زووم</tspan><tspan fill="#0a2f86"> للأسنان</tspan>',309,881,64,900)
t(f'<tspan fill="{RD}">ZOOM</tspan> DENTAL CLINIC',373,823,121,800,'#0a2f86',font='Montserrat',ls=.07)
a(f'<path d="M311 121H357M838 121H882" stroke="{BL}" stroke-width="3.500"/>')
a('<g transform="translate(0,2)">')
a(f'<path d="M355 180H812M273 284C274 318 300 333 332 333H838C870 333 892 318 893 284" fill="none" stroke="{BL}" stroke-width="2.800"/>')
sw='M366 180C338 182 322 206 306 232C293 254 278 270 257 280C284 274 301 268 313 246C328 217 336 192 366 180Z'
a(f'<path d="{sw}" fill="url(#rr)" stroke="{RD}" stroke-width="1"/><path d="{sw}" transform="translate(1167,0) scale(-1,1)" fill="url(#rr)" stroke="{RD}"/>')
a(f'<path d="{rpoly([(442,151),(718,151),(740,200),(418,200)],14)}" fill="url(#bb)"/>')
t('الأستاذ الدكتور',474,683,175,800,'#fff')
t('محمد ابو اليزيد',343,827,238,900,RD)
a('<rect x="290" y="279" width="578" height="48" rx="24" fill="url(#bb)"/>')
t('أستاذ ورئيس قسم التقويم وطب اسنان الأطفال',311,846,303,800,'#fff')
a('</g><g transform="translate(0,5)">')
a('<ellipse cx="524" cy="416" rx="262" ry="13" fill="url(#gs)"/><rect x="266" y="354" width="516" height="63" rx="31.500" fill="#fff"/><rect x="268" y="356" width="512" height="59" rx="29.500" fill="url(#rr)"/>')
t('رعاية متكاملة لصحة و جمال أسنانك',292,756,385.5,800,'#fff')
a(f'<g fill="{RD}"><path d="M831 399Q834 394 838 397L843 418Q841 421 838 419Z"/><path d="M865 381Q869 376 873 381L868 420Q865 423 862 419Z"/><path d="M896 390Q901 388 902 393L882 422Q878 423 877 420Z"/><path d="M907 415Q911 416 909 420L886 431Q882 431 883 427Z"/></g></g>')
# ---- services
a('<g transform="translate(0,7)">')
R1,R2=(440,575),(583,709)
tooth0='M0 -19C-5 -24 -15 -26 -20 -19C-25 -11 -21 -2 -18 4C-15 11 -15 25 -9 26C-4 27 -6 10 0 10C6 10 4 27 9 26C15 25 15 11 18 4C21 -2 25 -11 20 -19C15 -26 5 -24 0 -19Z'
sb=f'fill="none" stroke="{BL}" stroke-width="4.200" stroke-linejoin="round" stroke-linecap="round"'
sr=f'fill="none" stroke="{RD}" stroke-width="4.200" stroke-linejoin="round" stroke-linecap="round"'
star=lambda x,y,r:f'<path d="M{x} {y-r}Q{x} {y} {x+r} {y}Q{x} {y} {x} {y+r}Q{x} {y} {x-r} {y}Q{x} {y} {x} {y-r}Z" fill="{BL}"/>'
ic=dict(
clean=f'<path d="{tooth0}" {sb} transform="translate(-1,1)"/>'+star(24,-22,6.5)+star(32,-14,5),
root=f'<path d="{tooth0}" {sb}/><path d="M-7 25C-6 14 -6 1 0 1C6 1 6 14 7 25" {sr}/>',
implant=f'<path d="M-17 1C-23 -6 -23 -22 -13 -24C-7 -25 -5 -21 0 -21C5 -21 7 -25 13 -24C23 -22 23 -6 17 1Q0 6 -17 1Z" {sb}/><path d="M-12 8H12M-10 14H10M-8 20H8M-5 26H5" {sr}/>',
bridge=''.join(f'<ellipse cx="{x}" cy="-9" rx="9.500" ry="15" {sb}/>' for x in(-27,-9,9,27))+f'<path d="M-41 17C-34 9 -28 11 -20 14S-6 17 0 15S14 10 21 14S34 20 41 15" {sr}/>',
kids=f'<path d="{tooth0}" {sb}/><path d="M-12 -9Q-8.500 -13 -5 -9M5 -9Q8.500 -13 12 -9M-9 -2Q0 7 9 -2" {sr} stroke-width="3.200"/>',
braces=''.join(f'<ellipse cx="{x}" cy="0" rx="14" ry="18" {sb}/>' for x in(-26,0,26))+f'<path d="M-42 0H42" {sr}/>'+''.join(f'<rect x="{x-5.5}" y="-6" width="11" height="12" rx="1.500" fill="{RD}"/>' for x in(-26,0,26)),
jaw=f'<path d="{tooth0}" {sb} transform="translate(-8,6) scale(.8)"/><path d="M-10 -14L10 -26M2 -8L36 -21" {sb} stroke-width="6"/>',
gum=f'<path d="M-15 8C-17 2 -22 -4 -20 -14C-18 -25 -6 -23 0 -18C6 -23 18 -25 20 -14C22 -4 17 2 15 8" {sb}/><path d="M-36 20C-31 7 -20 6 -14 11C-9 16 -11 24 -7 24C-3 24 -4 11 0 11C4 11 3 24 7 24C11 24 9 16 14 11C20 6 31 7 36 20" {sr}/>')
cells=[((232,350,219,344),R1,'clean',('تنظيف','وتجميل الأسنان')),((360,463,351,460),R1,'root',('علاج','الجذور')),((473,575,468,571),R1,'implant',('زراعة','الأسنان')),((587,693,583,690),R1,'bridge',('تركيبات','الأسنان')),
((215,344,202,333),R2,'kids',('علاج','أسنان الأطفال')),((355,466,340,460),R2,'braces',('تقويم','الأسنان')),((480,584,463,575),R2,'jaw',('جراحة','الفكين')),((595,695,583,693),R2,'gum',('علاج','اللثة'))]
for (x0,x1,x2,x3),(y0,y1),k,(l1,l2) in cells:
  d=rpoly([(x0,y0),(x1,y0),(x3,y1),(x2,y1)],20); m=(x0+x1+x2+x3)/4
  a(f'<ellipse cx="{m}" cy="{y1}" rx="{(x1-x0)*.56}" ry="9" fill="url(#gs)"/><path d="{d}" fill="#fff" stroke="#fff" stroke-width="7"/><path d="{d}" fill="url(#cell)" stroke="{BL}" stroke-width="3"/>')
  r1=y0==440
  a(f'<g transform="translate({m+2},{y0+(37 if r1 else 33)}) scale({.95 if r1 else .84})">{ic[k]}</g>')
  hw=(x1-x0)/2-7
  t(l1,m-hw,m+hw,y0+(84 if r1 else 75),900,BK,24.5); t(l2,m-hw,m+hw,y0+(112 if r1 else 103),900,BK,24.5,sx=.76 if k=='clean' else .86 if k=='kids' else 1)
# ---- QR panel
a('<ellipse cx="807" cy="776" rx="104" ry="13" fill="url(#gs)"/>')
a(f'<rect x="702.500" y="435.500" width="208" height="338" rx="44" fill="{BL}"/><rect x="708" y="441" width="197" height="327" rx="39" fill="#fff"/><rect x="711" y="444" width="191" height="321" rx="36" fill="url(#bb)"/><path d="M711 534V480A36 36 0 0 1 747 444H866A36 36 0 0 1 902 480V534Z" fill="{RD}"/><rect x="715.500" y="502.500" width="182" height="185" rx="12" fill="#fff"/>')
t('احجز موعدك الآن',722,889,475,800,'#fff'); t('امسح الكود',739,874,710,800,'#fff',29); t('أو تواصل معنا',733,882,741,800,'#fff',29)
U='https://zoom-dental-links.zoomdentalcliniccairo.workers.dev/?src=flyer'
m=[list(r) for r in segno.make(U,error='q',micro=False,boost_error=False).matrix]; n=len(m); S=166; p=S/n
d=''
for r in range(n):
  c=0
  while c<n:
    if m[r][c]:
      e=c
      while e<n and m[r][e]: e+=1
      d+=f'M{c} {r}H{e}V{r+1.02}H{c}Z'; c=e
    else: c+=1
a(f'<g transform="translate({806.5-S/2},{595-S/2}) scale({p})" fill="#01454c"><path d="{d}"/></g><circle cx="806.500" cy="595" r="20.500" fill="#fff"/><circle cx="806.500" cy="595" r="18.500" fill="#0A7183"/>')
a(MARK(791,579.5,31,31)); a('</g>')
# ---- trio
a('<g transform="translate(0,10)">')
a(f'<path d="M155 737C164 745 176 749 186 749C187 772 180 789 155 799C130 789 123 772 124 749C134 749 146 745 155 737Z" fill="#fff" stroke="{BL}" stroke-width="6" stroke-linejoin="round"/><path d="M143 768L152 777L169 760" fill="none" stroke="{RD}" stroke-width="7"/>')
a(f'<g fill="none" stroke="{BL}" stroke-linecap="round" stroke-linejoin="round"><circle cx="396" cy="743" r="9" fill="{BL}" stroke="none"/><path d="M379 749L397 776H440" stroke-width="7"/><path d="M394 758L408 767H445L462 774" stroke-width="10"/><path d="M400 783H444" stroke-width="5"/><path d="M425 784V796" stroke-width="13" stroke-linecap="butt"/><path d="M410 798H441" stroke-width="5"/></g>')
def person(x,y,s): return f'<g transform="translate({x},{y}) scale({s})"><circle cx="0" cy="-19" r="13" fill="{BL}" stroke="#fff" stroke-width="2"/><path d="M-26 25C-26 5 -20 -3 -9 -3L0 5L9 -3C20 -3 26 5 26 25Z" fill="{BL}" stroke="#fff" stroke-width="2.500"/><path d="M-3 -2H3L1.500 3L4 14L0 19L-4 14L-1.500 3Z" fill="#fff"/></g>'
a(person(653,780,.72)+person(707,780,.72)+person(680,776,.88))
for x in(293,545): a(f'<path d="M{x} 768V876" stroke="{RD}" stroke-width="3.500"/>')
t('تعقيم كامل',56,250,825,900,RD);t('وفق أعلى معايير السلامة',28,282,860,800,sx=.88)
t('أحدث الأجهزة',323,513,821,900,RD);t('ووسائل التشخيص',317,517,860,800)
t('فريق طبي متخصص',571,844,826,900,RD);t('ذو خبرة عالية',622,792,864,800)
a('</g><g transform="translate(0,14)">')
a('<rect x="40" y="894" width="866" height="84" rx="42" fill="#fff"/><rect x="50" y="897" width="853" height="78" rx="39" fill="url(#bb)"/><circle cx="68" cy="937" r="49.500" fill="#fff"/><circle cx="68" cy="937" r="46" fill="url(#rr)"/>')
hs='M-14 -20C-19 -17 -22 -11 -19 -3C-15 9 -5 19 7 22C14 24 20 20 21 14C21 12 20 11 18 10L9 6C7 5 5 6 4 8L2 11C-4 8 -8 4 -10 -2L-7 -5C-6 -6 -5 -8 -6 -10L-10 -19C-11 -21 -12 -21 -14 -20Z'
a(f'<path d="{hs}" fill="#fff" transform="translate(67,937) scale(1.1)"/>')
t('01019433676',138,366,937.5,800,'#fff',sx=.82);t('01224471397',412,626,937.5,800,'#fff',sx=.82);t('0115 2225589',676,886,937.5,800,'#fff',sx=.82)
a(f'<path d="M389 914V960M651 914V960" stroke="{RD}" stroke-width="5"/>')
a('</g><g transform="translate(0,17)">')
for x,w in((19,436),(470,436)): a(f'<rect x="{x}" y="987" width="{w}" height="268" rx="42" fill="#fff" stroke="{RD}" stroke-width="3.500"/>')
a('<rect x="52" y="995" width="378" height="61" rx="30.500" fill="url(#bb)"/><rect x="503" y="997" width="368" height="59" rx="29.500" fill="url(#bb)"/>')
t('فرع حدائق المعادي',109,384,1026,800,'#fff',38);t('فرع المعـراج',581,796,1027,800,'#fff',38)
for x in(103,556): a(f'<ellipse cx="{x}" cy="1090" rx="32" ry="27" fill="{RD}"/><path d="{hs}" fill="#fff" transform="translate({x},1090) scale(.78)"/>')
t('0223793859',145,400,1090,800,sx=.85);t('0224473794',601,856,1090,800,sx=.85)
t('63 امتداد شارع 9',107,388,1143,800,BK,31.5);t('حدائق المعادي',107,367,1184,800,BK,31.5);t('أمام سور المترو',107,367,1222,800,BK,31.5)
t('7205 المجاورة السابعة – المعراج السفلي',488,889,1153,800,sx=.8);t('المعادي – أمام ماركت أسواق الفتح.',504,874,1196,800,sx=.82)
a('</g>')
JS='''async()=>{for(const w of [700,800,900])await document.fonts.load(w+' 50px Cairo','عيادات 0123');await document.fonts.load('800 50px Montserrat');await document.fonts.ready;
const cx=document.createElement('canvas').getContext('2d'),NS='http://www.w3.org/2000/svg',rep=[];
for(const g of document.querySelectorAll('g.t')){const D=g.dataset,x0=+D.x0,x1=+D.x1,txt=g.textContent,ar=/[\\u0600-\\u06ff]/.test(txt),ls=+D.ls;
cx.font=D.w+' 200px '+D.f;cx.direction=ar?'rtl':'ltr';cx.textAlign='center';cx.letterSpacing=(ls*200)+'px';const m=cx.measureText(txt),L=m.actualBoundingBoxLeft/200,R=m.actualBoundingBoxRight/200,A=m.actualBoundingBoxAscent/200,B=m.actualBoundingBoxDescent/200;
let s=Math.min((x1-x0)/(L+R),+D.mx);const sx=+D.sx;s=Math.min((x1-x0)/(L+R)/sx,+D.mx);const X=(x0+x1)/2+(L-R)/2*s*sx,Y=+D.yc+(A-B)/2*s;
const e=document.createElementNS(NS,'text');e.innerHTML=g.innerHTML;for(const[k,v]of Object.entries({x:X,y:Y,'font-family':D.f,'font-weight':D.w,'font-size':s,fill:D.c,'text-anchor':'middle',direction:ar?'rtl':'ltr','letter-spacing':ls*s}))e.setAttribute(k,v);if(sx!=1){e.setAttribute('transform',`translate(${X},0) scale(${sx},1)`);e.setAttribute('x',0)}g.replaceChildren(e);rep.push(txt+' | '+s.toFixed(1)+'px = '+(s*85/921*72/25.4).toFixed(1)+'pt h='+((A+B)*s).toFixed(0))}
for(const k of document.querySelectorAll('svg.mk')){const[x,y,w,h]=k.dataset.b.split(',').map(Number);const b=k.getBBox();k.setAttribute('viewBox',[b.x,b.y,b.width,b.height].join(' '));for(const[q,v]of Object.entries({x,y,width:w,height:h}))k.setAttribute(q,v)}
return rep}'''
def html(press):
  # 1 mm = 921/85 px
  if not press: pw,ph,sv=85,120,f'<svg style="position:absolute;left:0;top:0;width:85mm;height:120mm" viewBox="0 0 {W} {H}" preserveAspectRatio="none">BODY</svg>'
  else:
    k=W/85; B=3*k; pw,ph=101,136
    mk=''.join(f'<path d="{q}"/>' for q in ['M8 0V4M93 0V4M8 132V136M93 132V136','M0 8H4M0 128H4M97 8H101M97 128H101'])
    sv=f'<svg style="position:absolute;left:5mm;top:5mm;width:91mm;height:126mm;overflow:hidden" viewBox="{-B} {-B} {W+2*B} {H+2*B}" preserveAspectRatio="none">BODY</svg><svg style="position:absolute;left:0;top:0;width:101mm;height:136mm" viewBox="0 0 101 136"><g stroke="#000" stroke-width=".09" fill="none">{mk}</g></svg>'
  f=''.join(f"@font-face{{font-family:Cairo;font-weight:{w};src:url(data:font/woff2;base64,{b(f'v2/fonts/Cairo-{w}.woff2')})}}" for w in(700,800,900))
  return pw,ph,f'<!doctype html><meta charset="utf-8"><title>Zoom Dental Clinic Flyer</title><style>{f}@page{{size:{pw}mm {ph}mm;margin:0}}html,body{{margin:0}}#p{{position:relative;width:{pw}mm;height:{ph}mm;overflow:hidden}}</style><div id="p">'+sv.replace('BODY',f'<defs>{defs}</defs>'+''.join(o))+'</div>'
import pikepdf
with sync_playwright() as P:
  B=P.chromium.launch()
  for press,name in((0,'Zoom_Flyer_QR_v2.pdf'),(1,'Zoom_Flyer_QR_v2_PRESS_bleed.pdf')):
    pw,ph,h=html(press); open(f'v2/{name[:-4]}.html','w').write(h)
    g=B.new_page(); g.set_content(h); rep=g.evaluate(JS)
    if not press: print('\n'.join(rep))
    g.pdf(path='v2/tmp.pdf',width=f'{pw}mm',height=f'{ph}mm',print_background=True,prefer_css_page_size=True)
    q=pikepdf.open('v2/tmp.pdf')
    if '/Info' in q.trailer: del q.trailer['/Info']
    if '/Metadata' in q.Root: del q.Root['/Metadata']
    q.docinfo['/Title']='Zoom Dental Clinic Flyer'
    if press:
      mm=72/25.4; H0=float(q.pages[0].mediabox[3]); W0=float(q.pages[0].mediabox[2])
      q.pages[0].TrimBox=[8*mm,H0-128*mm,93*mm,H0-8*mm]; q.pages[0].BleedBox=[5*mm,H0-131*mm,96*mm,H0-5*mm]
    q.save(name)
