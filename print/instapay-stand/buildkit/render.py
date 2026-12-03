import sys
from playwright.sync_api import sync_playwright
def shot(html, out, dpr=1054/(148*96/25.4), w=148, h=210):
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':int(round(w*96/25.4)),'height':int(round(h*96/25.4))},device_scale_factor=dpr)
        pg.goto('file://'+__import__('os').path.abspath(html)); pg.wait_for_function("document.fonts.status=='loaded'"); pg.wait_for_timeout(1500)
        pg.screenshot(path=out); b.close()
if __name__=='__main__': shot(sys.argv[1], sys.argv[2])
