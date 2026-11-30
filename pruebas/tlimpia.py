_t=open('/home/claude/test/tform2.py').read(); exec(_t[:_t.index("with sync_playwright() as p:")])
import re
SALTAR="document.querySelectorAll('button').forEach(b=>{if(b.textContent.trim()==='Saltar')b.click()})"
RUTAS="""(async()=>{const errs=[];const w=ms=>new Promise(o=>setTimeout(o,ms));
 const prueba=async(n,f)=>{try{f();await w(250)}catch(e){errs.push(n+': '+e.message)}};
 for(const s of ['torneo','plan','pagos','taller','club','home']) if(typeof showSection==='function') await prueba('sec '+s,()=>showSection(s));
 await prueba('t',()=>showSection('torneo')); for(const t of ['config','participants','groups','bracket','schedule','results','historial','circuito']) await prueba('torneo '+t,()=>TorneoApp.irATab&&TorneoApp.irATab(t));
 await prueba('ta',()=>showSection('taller')); for(const t of ['cola','nuevo','tienda','clientes','catalogo','historial','facturas','contabilidad','config']) await prueba('taller '+t,()=>TallerApp.irATab(t));
 for(const t of ['jugadores','datos','web','usuarios']) await prueba('club '+t,()=>goToClubGestion(t));
 return errs})()"""
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,vh,mov,dev in ((390,844,True,'mov'),(1366,700,False,'pc')):
    for sinlogos in (False,True):
      pg,errs=pagina(b,vw,vh,mov,json.loads(json.dumps(seed())),admin=True); ped=[]
      pg.on('request',lambda r: ped.append(r.url)); pg.on('dialog',lambda d:d.accept())
      if sinlogos: pg.route('**/logos.js',lambda r:r.fulfill(status=404,body=''))
      pg.goto('https://test.local/app.html'); pg.wait_for_timeout(2500)
      et='sin logos.js' if sinlogos else 'normal'
      if not sinlogos:
        ok(any(u.endswith('/logos.js') for u in ped), f'{dev}: la app pide logos.js')
        ok(pg.evaluate("OL_LOGO_CLUB_BLANCO.length>100000&&OL_LOGO_IDERMAY_BLANCO.length>190000"), f'{dev}: los dos logos llegan completos')
        ok(pg.evaluate("document.querySelectorAll('.ic-logo svg path, .ol-logo svg path, .dg-logo svg path').length")>0, f'{dev}: el logo se pinta en la pantalla de entrada')
        pg.screenshot(path=SP+f'limpia_{dev}.png')
      else: ok(pg.evaluate("OL_LOGO_CLUB_BLANCO===''"), f'{dev}: si logos.js no llega, la app arranca igual')
      pg.evaluate(SALTAR); pg.wait_for_timeout(500)
      r=pg.evaluate(RUTAS); ok(r==[], f'{dev} ({et}): recorrido por todas las secciones y pestañas sin fallos {r}')
      ok(not [e for e in errs if 'hasPending' not in e], f'{dev} ({et}): sin errores {errs[:3]}'); pg.close()
    for q,sel in (('raqueta=1','.tpb-logo svg path'),('tiendaonline=1','svg path'),('tallerpublico=1','.tpb-logo svg path'),('publico=1',None)):
      pg,errs=pagina(b,vw,vh,mov,json.loads(json.dumps(seed())),admin=False)
      pg.goto('https://test.local/app.html?'+q); pg.wait_for_timeout(2800)
      n=pg.evaluate("s=>document.querySelectorAll(s).length",sel) if sel else 1
      ok(n>0 and len(pg.inner_text('body').strip())>40, f'{dev} ?{q}: se ve y con su logo ({n})')
      ok(not [e for e in errs if 'hasPending' not in e], f'{dev} ?{q}: sin errores {errs[:3]}'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
