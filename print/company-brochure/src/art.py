"""Generated artwork for the layout: resized to the printed size, with its shadow as a separate blurred PNG."""
import base64, functools, io, pathlib
import numpy as np
from PIL import Image, ImageFilter
A = pathlib.Path(__file__).resolve().parent.parent/'assets-in'
DPI = 300
def uri(im, fmt='PNG', **k):
    b = io.BytesIO(); im.save(b, fmt, **k)
    return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
@functools.lru_cache(None)
def load(n): return Image.open(A/f'{n}.png').convert('RGBA')
def size(n, h=None, w=None):
    """printed size in mm, from one side"""
    i = load(n); return (h*i.width/i.height, h) if h else (w, w*i.height/i.width)
def fit(n, w, h):
    """largest size inside w x h"""
    i = load(n); k = min(w/i.width, h/i.height); return i.width*k, i.height*k
@functools.lru_cache(None)
def sprite(n, w, flip=False, gain=1.0):
    im = load(n); px = min(im.width, round(w/25.4*DPI))
    im = im.convert('RGBa').resize((px, round(px*im.height/im.width)), Image.LANCZOS).convert('RGBA')
    if gain != 1:
        a = np.asarray(im).astype(np.float32); a[..., :3] = np.clip(a[..., :3]*gain, 0, 255); im = Image.fromarray(a.astype(np.uint8), 'RGBA')
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return uri(im, optimize=True)
def tint(alpha, col): 
    s = Image.new('RGBA', alpha.size, col); s.putalpha(alpha); return uri(s, optimize=True)
@functools.lru_cache(None)
def cast(n, w, blur, op, col='#00282D', flip=False, dpi=110):
    """shadow in the shape of the object; returns (uri, padding in mm)"""
    im = load(n).getchannel('A'); k = dpi/25.4; pad = blur*3
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((round(w*k), round(w*k*im.height/im.width)))
    c = Image.new('L', (im.width+2*round(pad*k), im.height+2*round(pad*k))); c.paste(im, (round(pad*k),)*2)
    return tint(c.filter(ImageFilter.GaussianBlur(blur*k)).point(lambda v: v*op), col), pad
@functools.lru_cache(None)
def floor(w, h, op, col='#01525A', dpi=110):
    """soft ellipse under an object"""
    k = dpi/25.4; y, x = np.mgrid[0:round(h*k), 0:round(w*k)]
    r = np.hypot((x+.5)/(w*k)*2-1, (y+.5)/(h*k)*2-1)
    return tint(Image.fromarray((np.clip(1-r, 0, 1)**1.6*255*op).astype(np.uint8), 'L'), col)
@functools.lru_cache(None)
def backdrop(n, w, h, dpi=220):
    """opaque art cropped to w x h mm, enlarged smoothly so that hairlines stay clean"""
    im = load(n).convert('RGB'); k = max(w/im.width, h/im.height); cw, ch = w/k, h/k
    x, y = (im.width-cw)/2, (im.height-ch)/2
    return uri(im.resize((round(w/25.4*dpi), round(h/25.4*dpi)), Image.LANCZOS, box=(x, y, x+cw, y+ch)), 'JPEG', quality=93, subsampling=0)
