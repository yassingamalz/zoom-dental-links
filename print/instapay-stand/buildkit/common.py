import base64, glob, os
FONTS={}
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','*.woff2'))):
    n=os.path.basename(f)[:-6]; fam,w=n.rsplit('-',1)
    ital='i' in w; w=w.replace('i','')
    FONTS[(fam,w,ital)]=base64.b64encode(open(f,'rb').read()).decode()
def fontface():
    out=[]
    for (fam,w,ital),b in FONTS.items():
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{'italic' if ital else 'normal'};src:url(data:font/woff2;base64,{b}) format('woff2');}}")
    return '\n'.join(out)
