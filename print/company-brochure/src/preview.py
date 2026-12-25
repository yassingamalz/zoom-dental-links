"""Reading spreads (trim size) as PNGs from the bleed PDF."""
import subprocess, pathlib, sys
from PIL import Image
from tools import poppler
o = pathlib.Path(__file__).resolve().parent.parent/'out'; dpi = int(sys.argv[1]) if len(sys.argv)>1 else 110
d = o/'pg'; d.mkdir(exist_ok=True); [f.unlink() for f in d.glob('*')]
subprocess.run([poppler('pdftoppm'),'-r',str(dpi),'-png',str(o/'bleed_rgb.pdf'),str(d/'p')],check=True)
b = 3/25.4*dpi; P=[]
for f in sorted(d.glob('p-*.png')):
    i=Image.open(f); P.append(i.crop((round(b),round(b),round(b+148/25.4*dpi),round(b+210/25.4*dpi))))
w,h=P[0].size; print(len(P), P[0].size)
S=[(P[19],P[0])]  # flat outer sheet seen from outside: Arabic cover is left of the spine
S=[(P[0],P[19])]+[(P[i+1],P[i]) for i in range(1,19,2)]
for k,(l,r) in enumerate(S):
    m=Image.new('RGB',(2*w,h)); m.paste(l,(0,0)); m.paste(r,(w,0)); m.save(d/f'spread{k:02d}.png')
q=Image.new('RGB',(4*w+30,5*h+80),'#888')
for k in range(10):
    q.paste(Image.open(d/f'spread{k:02d}.png'),(k%2*(2*w+20)+5,k//2*(h+15)+5))
q.thumbnail((2400,2400*3)); q.save(d/'sheet.jpg',quality=88)
