import base64, tarfile, json
from playwright.sync_api import sync_playwright
qr = tarfile.open('qrcodejs-1.0.0.tgz').extractfile('package/qrcode.min.js').read()
css = "".join(f"@font-face{{font-family:Cairo;font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(f'fonts/Cairo-{w}.woff2','rb').read()).decode()})}}" for w in (400, 600, 700, 800))
html = open('../index.html', encoding='utf-8').read()

def route(r):
    u = r.request.url
    if u.startswith('https://demo.local/'): r.fulfill(body=html, content_type='text/html; charset=utf-8')
    elif 'googleapis' in u: r.fulfill(body=css, content_type='text/css')
    elif 'qrcode' in u: r.fulfill(body=qr, content_type='application/javascript')
    elif 'script.google.com' in u: r.fulfill(body=json.dumps({'ok': True}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})
    else: r.abort()

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 820, 'height': 1080}, device_scale_factor=2)
    pg.route('**/*', route)
    pg.goto('https://demo.local/reviews/?src=ipad'); pg.wait_for_timeout(700)
    pg.fill('#name', 'أحمد محمد'); pg.fill('#phone', '01000000000')
    pg.get_by_role('button', name='كشف شامل').click()
    pg.get_by_role('button', name='تنظيف و تلميع الاسنان').click()
    cards = pg.locator('form .card'); print('cards', cards.count())
    pg.locator('body').click(position={'x': 3, 'y': 3})
    cards.nth(0).screenshot(path='s1.png'); cards.nth(1).screenshot(path='s2.png')
    pg.locator('[role=radio]').nth(3).click()
    pg.locator('#overall-why-t').fill('الدكتور شرح لي كل حاجة، بس استنيت شوية')
    pg.locator('body').click(position={'x': 3, 'y': 3}); pg.wait_for_timeout(300)
    c = cards.nth(2); c.scroll_into_view_if_needed(); bb = c.bounding_box()
    c.screenshot(path='s3_full.png'); print(bb)
    pg.click('#send'); pg.wait_for_selector('#thanks:not([hidden])'); pg.wait_for_timeout(600)
    pg.locator('#thanks').screenshot(path='s4.png')
    b.close()
