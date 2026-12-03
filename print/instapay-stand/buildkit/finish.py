import pikepdf, re, sys, subprocess
sys.path.insert(0,'/root/.claude/skills/synced/8ada44bf-4956-4524-b1b1-7231a0b961c4_b155cc3d-5da6-49a9-9d96-9556703f66bd/zoom-design/scripts')
from export_print import press_file, MM
from PIL import Image
STEM=sys.argv[1]
def is_rich_black(v): return v[3]>0.7 and min(v[:3])>0.6
def force_k(src,dst):
    pdf=pikepdf.open(src); n=0
    def fix(x):
        nonlocal n
        ops=[]
        for it in pikepdf.parse_content_stream(x):
            op=str(it.operator)
            if op in ('k','K') and is_rich_black([float(a) for a in it.operands]):
                ops.append(pikepdf.ContentStreamInstruction([0,0,0,1],it.operator)); n+=1
            else: ops.append(it)
        x.write(pikepdf.unparse_content_stream(ops))
        r=x.get('/Resources')
        if r is not None and '/XObject' in r:
            for _,y in r.XObject.items():
                if y.Subtype=='/Form': fix(y)
    pg=pdf.pages[0]
    for _,x in pg.Resources.XObject.items():
        if x.Subtype=='/Form': fix(x)
    pdf.save(dst); return n
def set_boxes(path,w_mm,h_mm,trim_off_mm=None,trim=None):
    pdf=pikepdf.open(path,allow_overwriting_input=True); pg=pdf.pages[0]
    mb=[float(v) for v in pg.MediaBox]; top=mb[3]
    W,H=w_mm*MM,h_mm*MM
    dy=H-top
    if abs(dy)>1e-3:
        pg.contents_add(pdf.make_stream(b'q 1 0 0 1 0 %.4f cm' % dy), prepend=True)
        pg.contents_add(pdf.make_stream(b'Q'))
    pg.MediaBox=[0,0,W,H]
    pg.CropBox=pg.MediaBox
    if trim:
        o=trim_off_mm*MM; tw,th=trim[0]*MM,trim[1]*MM
        pg.TrimBox=[o,o,o+tw,o+th]
        b=o-3*MM; pg.BleedBox=[b,b,o+tw+3*MM,o+th+3*MM]
    pdf.save(path)
n=force_k('out/_bleed_cmyk_raw.pdf',f'out/{STEM}_bleed_CMYK.pdf'); print('forced K100 fills:',n)
set_boxes(f'out/{STEM}_bleed_CMYK.pdf',154,216,3,(148,210))
subprocess.run(['cp','out/_plain.pdf',f'out/{STEM}_plain.pdf'])
set_boxes(f'out/{STEM}_plain.pdf',148,210)
press_file(f'out/{STEM}_bleed_CMYK.pdf',f'out/{STEM}_PRESS_cropmarks_CMYK.pdf',(148,210),3,5)
set_boxes(f'out/{STEM}_PRESS_cropmarks_CMYK.pdf',164,226,8,(148,210))
subprocess.run(['pdftoppm','-png','-r','300','-singlefile',f'out/{STEM}_plain.pdf','out/_proof'],check=True)
Image.open('out/_proof.png').save(f'out/{STEM}_300dpi.png',dpi=(300,300))
