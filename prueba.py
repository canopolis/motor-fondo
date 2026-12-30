import base64,io,zxingcpp
from PIL import Image
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    g=p.chromium.connect_over_cdp('http://127.0.0.1:9222').contexts[0].pages[0]
    print(g.url,g.title()); g.click('[data-card="5"]')
    for on in (True,False):
        g.set_checked('#s_useChip',on)
        if on: g.fill('#s_chip','956000018525950')
        g.wait_for_timeout(500)
        d=base64.b64decode(g.evaluate("document.getElementById('s_c').toDataURL().split(',')[1]"));open(f'c{int(on)}.png','wb').write(d)
        r=[(str(b.format),b.text) for b in zxingcpp.read_barcodes(Image.open(io.BytesIO(d)).convert('RGB'))];print(on,r)
    assert ('Code 39','1401769439') in r
    g.screenshot(path='v.jpg',type='jpeg',quality=50); print('VEN'+base64.b64encode(open('v.jpg','rb').read()).decode())
    print('Verdana:',g.evaluate("document.fonts.check('20px Verdana')")); print('PRUEBA OK')
