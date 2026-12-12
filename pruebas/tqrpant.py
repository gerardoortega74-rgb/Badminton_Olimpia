_t=open('/home/claude/test/tpantalla.py').read(); exec(_t[:_t.index("with sync_playwright() as p:\n  b=p.chromium.launch()")])
import zxingcpp
from PIL import Image
QRJS=open('/home/claude/Badminton_Olimpia/qrcode.js').read()
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,vh,dev in ((390,844,'movil'),(1366,700,'pc')):
    pg,errs=pagina(b,vw,vh,vw<500,sem(True),admin=True)
    pg.route('**/qrcode.js*', lambda r: r.fulfill(body=QRJS, content_type='application/javascript'))
    pg.goto('https://test.local/app.html'); pg.wait_for_timeout(4200); pg.evaluate(SALTAR); pg.wait_for_timeout(800)
    pg.evaluate("showSection('taller'); TallerApp.irATab('cola')"); pg.wait_for_timeout(500)
    ok(pg.locator('.pt-abrir').is_visible() and pg.locator('.pt-qr').is_visible(), f'{dev}: en la cola están los dos botones')
    pg.locator('.pt-qr').click(); pg.wait_for_selector('.pt-qr-img',timeout=8000)
    src=pg.get_attribute('.pt-qr-img','src'); im=Image.open(io.BytesIO(base64.b64decode(src.split(',')[1])))
    r=zxingcpp.read_barcodes(im); ok(len(r)==1 and r[0].text=='https://test.local/app.html?pantalla=1', f'{dev}: el QR se lee y lleva a la pantalla -> {[x.text for x in r]}')
    bx=pg.locator('.pt-qr-img').bounding_box(); ok(bx['width']>=240 and bx['x']>=0 and bx['x']+bx['width']<=vw and bx['y']+bx['height']<=vh, f'{dev}: el QR se ve entero y grande {int(bx["width"])}px')
    pg.screenshot(path=SP+f'qrpant_{dev}.png')
    pg.goto(r[0].text); pg.wait_for_timeout(4200); pg.evaluate(SALTAR); pg.wait_for_timeout(1200)
    ok(pg.locator('#pantallaTaller').count()==1 and 'Yonex Astrox 88D Pro' in pg.inner_text('#pantallaTaller'), f'{dev}: al abrir la dirección del QR sale la pantalla de taller con la raqueta en curso')
    ok(not errs, f'{dev}: sin errores {errs[:3]}'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
