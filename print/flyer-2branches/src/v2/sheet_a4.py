# 4-up A4 sheet: true size flyers (85x120 mm), 3 mm bleed each, cut marks outside
import pikepdf,sys
from pikepdf import Name,Array,Dictionary
mm=72/25.4
src=pikepdf.open('release/v2/Zoom_Flyer_QR_v2_PRESS_bleed.pdf'); out=pikepdf.new()
out.add_blank_page(page_size=(210*mm,297*mm)); pg=out.pages[0]
H=float(src.pages[0].mediabox[3])
fx=out.copy_foreign(src.pages[0].as_form_xobject())
fx.BBox=Array([5*mm,H-131*mm,96*mm,H-5*mm])
pg.obj.Resources=Dictionary(XObject=Dictionary(F=fx))
gx,gy=(210-182)/2,(297-252)/2; c=''
xs,ys=[],[]
for i in(0,1):
  for j in(0,1):
    x,y=gx+91*i,gy+126*j   # bleed-box corner, mm from bottom left
    c+=f'q 1 0 0 1 {(x-5)*mm:.4f} {y*mm-(H-131*mm):.4f} cm /F Do Q\n'
  xs+=[gx+91*i+3,gx+91*i+88]; ys+=[gy+126*i+3,gy+126*i+123]
c+='0 0 0 1 K .3 w\n'
L=lambda a,b,d,e:f'{a*mm:.3f} {b*mm:.3f} m {d*mm:.3f} {e*mm:.3f} l S\n'
for x in xs: c+=L(x,gy-7,x,gy-1)+L(x,gy+253,x,gy+259)
for y in ys: c+=L(gx-7,y,gx-1,y)+L(gx+183,y,gx+189,y)
pg.obj.Contents=out.make_stream(c.encode()); out.docinfo['/Title']='Zoom Dental Clinic Flyer A4 x4'
out.save('release/v2/Zoom_Flyer_A4_x4.pdf')
