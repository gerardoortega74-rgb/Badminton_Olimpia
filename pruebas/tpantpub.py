_t=open('/home/claude/test/tpantalla.py').read(); exec(_t[:_t.index("with sync_playwright() as p:\n  b=p.chromium.launch()")])
import zxingcpp, sys, re
from PIL import Image
QRJS=open('/home/claude/Badminton_Olimpia/qrcode.js').read()
modo=sys.argv[1]
with sync_playwright() as p:
  b=p.chromium.launch()
  if modo=='app':
    pg,errs=pagina(b,1366,700,False,sem(True),admin=True)
    pg.route('**/qrcode.js*', lambda r: r.fulfill(body=QRJS, content_type='application/javascript'))
    pg.goto('https://test.local/app.html'); pg.wait_for_timeout(4200); pg.evaluate(SALTAR); pg.wait_for_timeout(800)
    ok(not pg.evaluate("Object.keys(window.__STORE).some(k=>k.includes('pantalla_'))"), 'mientras no se pide el QR no se publica nada')
    pg.evaluate("showSection('taller'); TallerApp.irATab('cola')"); pg.wait_for_timeout(500)
    pg.locator('.pt-qr').click(); pg.wait_for_selector('.pt-qr-img',timeout=8000); pg.wait_for_timeout(2500)
    src=pg.get_attribute('.pt-qr-img','src'); url=zxingcpp.read_barcodes(Image.open(io.BytesIO(base64.b64decode(src.split(',')[1]))))[0].text
    ok(re.fullmatch(r'https://test\.local/app\.html\?pantalla=[0-9a-f]{32}',url) is not None, f'el QR lleva un código secreto de 32 caracteres -> {url[:60]}…')
    k='historial_raquetas/pantalla_'+url.split('=')[1]; d=pg.evaluate("window.__STORE['%s']"%k)
    ok(d and d['datos']['p']['raqueta']=='Yonex Astrox 88D Pro' and d['datos']['p']['cliente'].startswith('Lucía') and d['datos']['p']['filas'][0]['kg']==11.5 and d['datos']['sig']['raqueta']=='Victor Thruster K', 'se publica la raqueta en curso para la tablet')
    f=d['datos']['p']['foto']; ok(f.startswith('data:image/jpeg') and len(f)<400000, f'con su foto ({len(f)//1024} KB)')
    ok('Pantalla activada' in pg.inner_text('.pt-qr-estado'), 'el aviso dice que ya está activada')
    pg.screenshot(path=SP+'pantpub_qr.png')
    pg.evaluate("document.getElementById('tallerModalRoot').innerHTML=''")
    pg.evaluate("(()=>{const s=TallerApp.getState();const a=s.pedidos.find(p=>p.id==='P1');a.estado='terminado';a.horaFin=Date.now();TallerApp.saveLocal();})()"); pg.wait_for_timeout(1500)
    d2=pg.evaluate("window.__STORE['%s']"%k); ok(d2['datos']['p'] is None and d2['datos']['enCola']==1, 'al terminar la raqueta se actualiza lo publicado')
    pg.evaluate("(()=>{const s=TallerApp.getState();const a=s.pedidos.find(p=>p.id==='P2');a.estado='en_proceso';a.horaInicio=Date.now();TallerApp.saveLocal();})()"); pg.wait_for_timeout(1500)
    ok(pg.evaluate("window.__STORE['%s'].datos.p.raqueta"%k)=='Victor Thruster K', 'y al empezar otra, también')
    # cambiar código
    pg.locator('.pt-qr').click(); pg.wait_for_selector('.pt-qr-img'); pg.once('dialog', lambda dl: dl.accept()); pg.locator('.pt-qr-cambiar').click(); pg.wait_for_timeout(2500)
    ks=pg.evaluate("Object.keys(window.__STORE).filter(k=>k.includes('pantalla_'))"); ok(len(ks)==1 and ks[0]!=k, '«Cambiar código» anula el QR anterior y crea otro')
    ok(not errs, f'sin errores {errs[:3]}'); pg.close()
    json.dump({'url':url,'k':k,'doc':d}, open('/home/claude/test/pantpub.json','w'))
    # sin la regla
    pg,errs=pagina(b,1366,700,False,sem(True),admin=True); pg.add_init_script("window.__DENY=['^historial_raquetas/']")
    pg.route('**/qrcode.js*', lambda r: r.fulfill(body=QRJS, content_type='application/javascript'))
    pg.goto('https://test.local/app.html'); pg.wait_for_timeout(4200); pg.evaluate(SALTAR); pg.wait_for_timeout(800)
    pg.evaluate("showSection('taller'); TallerApp.irATab('cola')"); pg.wait_for_timeout(500); pg.locator('.pt-qr').click(); pg.wait_for_selector('.pt-qr-img'); pg.wait_for_timeout(2000)
    ok('Falta la regla' in pg.inner_text('.pt-qr-estado') and not errs, 'sin la regla en Firebase lo avisa en el propio QR'); pg.close()
  else:
    J=json.load(open('/home/claude/test/pantpub.json')); T=J['url'].split('=')[1]
    for vw,vh,dev in ((1280,800,'tablet-h'),(800,1280,'tablet-v'),(390,844,'movil')):
      sd=sem(True); sd[J['k']]=J['doc']; del sd['club/datos/taller_fotos/P1']
      pg,errs=pagina(b,vw,vh,vw<500,sd)   # SIN sesión
      pg.add_init_script("window.__DENY=['^club/']")
      pg.goto(J['url']); pg.wait_for_timeout(4000)
      t=pg.inner_text('#pantallaTaller')
      ok(pg.locator('#pantallaTaller').count()==1 and all(x in t for x in ('Yonex Astrox 88D Pro','Lucía','11,5','PRETENSADO','GRIP COLORES','ojal 7')), f'{dev}: SIN iniciar sesión sale la pantalla con la raqueta en curso')
      ok(pg.locator('.pt-foto img').count()==1 and pg.evaluate("document.querySelector('.pt-foto img').naturalWidth")>300, f'{dev}: con la foto')
      vis=pg.evaluate("[...document.querySelectorAll('input[type=password], #loginScreen, .login')].filter(e=>e.offsetParent).length")
      ok(vis==0 and pg.locator('.pt-cerrar').count()==0 and 'ookies' not in pg.evaluate("document.body.innerText"), f'{dev}: no pide usuario ni clave, ni se puede salir a la app, ni sale el aviso de cookies')
      a=pg.inner_text('.pt-llevas'); pg.wait_for_timeout(2100); ok(a!=pg.inner_text('.pt-llevas'), f'{dev}: el tiempo corre')
      m=pg.evaluate("(()=>{const i=document.querySelector('.pt-info');const R=document.getElementById('pantallaTaller').getBoundingClientRect();const c=document.querySelector('.pt-crono').getBoundingClientRect();return [i.scrollHeight-i.clientHeight, c.bottom<=R.bottom+1]})()")
      ok(m[0]<=1 and m[1], f'{dev}: todo cabe {m}')
      pg.screenshot(path=SP+f'pantpub_{dev}.png')
      # otro dispositivo empieza otra raqueta -> llega sola
      nd=json.loads(json.dumps(J['doc'])); nd['datos']['p'].update({'raqueta':'Victor Thruster K','cliente':'Pepe','foto':'','tieneFoto':False,'horaInicio':AHORA+5000,'chips':[],'notas':''})
      pg.evaluate("d=>firebase.firestore().collection('historial_raquetas').doc('pantalla_%s').set(d)"%T, nd); pg.wait_for_timeout(1500)
      t=pg.inner_text('#pantallaTaller'); ok('Victor Thruster K' in t and 'Pepe' in t and 'Sin foto' in t, f'{dev}: al empezar otra raqueta en la tienda, la tablet cambia sola')
      nd['datos']['p']=None; pg.evaluate("d=>firebase.firestore().collection('historial_raquetas').doc('pantalla_%s').set(d)"%T, nd); pg.wait_for_timeout(1500)
      ok('Ninguna raqueta en curso' in pg.inner_text('#pantallaTaller') and 'SIGUIENTE' in pg.inner_text('#pantallaTaller'), f'{dev}: y al terminar enseña la siguiente')
      pg.evaluate("firebase.firestore().collection('historial_raquetas').doc('pantalla_%s').delete()"%T); pg.wait_for_timeout(1500)
      ok('ya no vale' in pg.inner_text('#pantallaTaller'), f'{dev}: si se cambia el código, el QR viejo deja de enseñar nada')
      ok(not [e for e in errs if 'permission' not in e.lower()], f'{dev}: sin errores {errs[:3]}'); pg.close()
    pg,errs=pagina(b,1280,800,False,sem(True)); pg.goto('https://test.local/app.html?pantalla='+'a'*32); pg.wait_for_timeout(3500)
    ok('ya no vale' in pg.inner_text('#pantallaTaller') and 'Yonex' not in pg.inner_text('#pantallaTaller'), 'con un código inventado no se ve nada'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
