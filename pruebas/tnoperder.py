_t=open('/home/claude/test/tform2.py').read(); exec(_t[:_t.index("with sync_playwright() as p:")])
import sys
SALTAR="document.querySelectorAll('button').forEach(b=>{if(b.textContent.trim()==='Saltar')b.click()})"
INIT="try{const s=localStorage.getItem('__semilla');if(s)window.__SEED=JSON.parse(s);if(localStorage.getItem('__colgada'))window.__COLGADA=true;if(localStorage.getItem('__caida'))window.__CAIDA=true;}catch(e){}"
NUEVA="""(n)=>{const s=TallerApp.getState();s.pedidos.push({id:'P_'+n,clienteId:'c1',marcaModelo:n,cordajeId:'y1',tensionVertical:11,tensionHorizontal:11,precio:16,estado:'pendiente',horaLlegada:Date.now(),notas:'',pagado:false,articulosAdicionales:[]});TallerApp.saveLocal();TallerApp.render()}"""
LOCAL="TallerApp.getState().pedidos.map(p=>p.marcaModelo)"
NUBE="(window.__STORE['club/datos'].taller.pedidos||[]).map(p=>p.marcaModelo)"
caso=sys.argv[1]
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,vh,mov,dev in ((390,844,True,'mov'),(1366,700,False,'pc')):
    pg,errs=pagina(b,vw,vh,mov,json.loads(json.dumps(seed())),admin=True); pg.add_init_script(INIT); dl=[]; pg.on('dialog',lambda d:(dl.append(d.message),d.accept()))
    def abre(espera=3200):
      pg.goto('https://test.local/app.html'); pg.wait_for_timeout(espera); pg.evaluate(SALTAR); pg.wait_for_timeout(300)
    abre(); base=pg.evaluate(LOCAL)
    ok(pg.evaluate("!!localStorage.getItem('badmintonNubeBase') && !localStorage.getItem('badmintonNubePendiente')"), f'{dev}: al abrir queda guardada la base y nada pendiente')
    if caso=='incidente':
      # lo que pasó: el dispositivo deja de subir, se sigue trabajando y luego se recarga
      pg.evaluate("window.__COLGADA=true"); pg.evaluate(NUEVA,'Raqueta del día 4'); pg.evaluate(NUEVA,'Raqueta del día 5'); pg.wait_for_timeout(1500)
      ok('Raqueta del día 5' not in pg.evaluate(NUBE) and pg.evaluate("!!localStorage.getItem('badmintonNubePendiente')"), f'{dev}: la nube no recibe nada y el dispositivo lo anota como pendiente')
      pg.evaluate("pendienteDesde=Date.now()-185000; vigilarNube()"); pg.wait_for_timeout(300)
      t=pg.inner_text('#avisoSinGuardar') if pg.locator('#avisoSinGuardar').count() else ''
      ok('SIN GUARDAR' in t and '3 min' in t, f'{dev}: aviso rojo grande ({t[:70]})')
      bb=pg.locator('#avisoSinGuardar').bounding_box(); ok(bb and bb['width']>=vw-2 and bb['y']<=1 and pg.evaluate("document.documentElement.scrollWidth")<=vw+1, f'{dev}: ocupa todo el ancho, arriba, sin descuadrar')
      pg.screenshot(path=SP+f'singuardar_{dev}.png')
      pg.evaluate("localStorage.setItem('__semilla',JSON.stringify(window.__STORE))")
      abre()  # recarga con la nube funcionando otra vez
      l=pg.evaluate(LOCAL); pg.wait_for_timeout(2500); n=pg.evaluate(NUBE)
      ok('Raqueta del día 4' in l and 'Raqueta del día 5' in l and len(l)==len(base)+2, f'{dev}: tras recargar, las dos raquetas SIGUEN en el dispositivo')
      ok('Raqueta del día 4' in n and 'Raqueta del día 5' in n, f'{dev}: y han subido a la nube')
      ok(any('no habían llegado a subir' in x for x in dl), f'{dev}: avisa de que se han conservado')
      ok(pg.locator('#avisoSinGuardar').count()==0 and pg.evaluate("!localStorage.getItem('badmintonNubePendiente')"), f'{dev}: el aviso desaparece y ya no hay nada pendiente')
      pg.evaluate("goToClubGestion('datos')"); pg.wait_for_timeout(1200)
      ok(pg.locator('.nube-rescate').count()>=1 and 'sin subir al abrir' in pg.inner_text('.nube-rescates'), f'{dev}: queda además una copia en el propio dispositivo')
      pg.locator('.nube-rescates').scroll_into_view_if_needed(); pg.screenshot(path=SP+f'rescate_{dev}.png')
    if caso=='otro':
      # mientras este dispositivo no subía, otro añadió una raqueta y entregó otra; aquí se borró una y se añadió otra
      pg.evaluate(NUEVA,'Otra antigua'); pg.wait_for_timeout(2000)   # una subida normal: la nube queda escrita por la propia app
      pg.evaluate("window.__COLGADA=true"); pg.evaluate(NUEVA,'Mía sin subir')
      borrada=pg.evaluate("(()=>{const s=TallerApp.getState();const x=s.pedidos.shift();TallerApp.saveLocal();return x.marcaModelo})()"); pg.wait_for_timeout(1200)
      pg.evaluate("""(()=>{const S=JSON.parse(JSON.stringify(window.__STORE));const d=S['club/datos'];d.taller.pedidos.push({id:'P_otro',clienteId:'c1',marcaModelo:'Del otro dispositivo',cordajeId:'y1',tensionVertical:11,tensionHorizontal:11,precio:16,estado:'pendiente',horaLlegada:Date.now(),notas:'',pagado:false,articulosAdicionales:[]});
        d.taller.clientes[0].nombre='Nombre cambiado fuera';d._rev=(d._rev||0)+3;d._disp='otro';localStorage.setItem('__semilla',JSON.stringify(S))})()""")
      abre(); pg.wait_for_timeout(2500); l=pg.evaluate(LOCAL); n=pg.evaluate(NUBE)
      print('   local',l,'nube',n,'borrada',borrada)
      ok('Mía sin subir' in l and 'Del otro dispositivo' in l and borrada not in l, f'{dev}: se juntan los cambios de los dos dispositivos y lo borrado aquí sigue borrado')
      ok(sorted(l)==sorted(n) and pg.evaluate("window.__STORE['club/datos'].taller.clientes[0].nombre")=='Nombre cambiado fuera', f'{dev}: la nube queda igual que el dispositivo, con el cambio del otro')
    if caso=='incompleto':
      # el navegador pierde parte de sus datos locales (no es que se hayan borrado a mano): no se fusiona, manda la nube
      pg.evaluate("(()=>{const s=TallerApp.getState();for(let i=0;i<12;i++)s.clientes.push({id:'cx'+i,nombre:'Cliente '+i,telefono:'600'});TallerApp.saveLocal()})()"); pg.wait_for_timeout(2000)
      nc=pg.evaluate("window.__STORE['club/datos'].taller.clientes.length")
      pg.evaluate("window.__COLGADA=true"); pg.evaluate(NUEVA,'Pendiente'); pg.wait_for_timeout(1200)
      pg.evaluate("(()=>{const t=JSON.parse(localStorage.getItem('badmintonTallerState'));t.clientes=t.clientes.slice(0,2);localStorage.setItem('badmintonTallerState',JSON.stringify(t));const S=JSON.parse(JSON.stringify(window.__STORE));localStorage.setItem('__semilla',JSON.stringify(S))})()")
      abre(); pg.wait_for_timeout(2000)
      ok(pg.evaluate("TallerApp.getState().clientes.length")==nc and pg.evaluate("window.__STORE['club/datos'].taller.clientes.length")==nc, f'{dev}: con datos locales incompletos NO se borra nada de la nube ({nc} clientes siguen)')
      pg.evaluate("goToClubGestion('datos')"); pg.wait_for_timeout(1200)
      ok(pg.locator('.nube-rescate').count()>=1 and 'incompletos' in pg.inner_text('.nube-rescates'), f'{dev}: y lo que tenía el dispositivo queda en una copia local')
    if caso=='normal':
      # sin nada pendiente: manda la nube, como siempre, y no sale ningún aviso
      pg.evaluate("""(()=>{const S=JSON.parse(JSON.stringify(window.__STORE));const d=S['club/datos'];d.taller.pedidos=d.taller.pedidos.slice(1);d._rev=(d._rev||0)+2;d._disp='otro';localStorage.setItem('__semilla',JSON.stringify(S))})()""")
      abre(); pg.wait_for_timeout(1500); l=pg.evaluate(LOCAL)
      ok(len(l)==len(base)-1 and not dl and pg.locator('#avisoSinGuardar').count()==0, f'{dev}: sin cambios pendientes se carga lo de la nube tal cual (incluido lo borrado en otro dispositivo) {len(l)}/{len(base)} {dl}')
      # un cambio normal sube y no deja nada pendiente
      pg.evaluate(NUEVA,'Normal'); pg.wait_for_timeout(2000)
      ok('Normal' in pg.evaluate(NUBE) and pg.evaluate("!localStorage.getItem('badmintonNubePendiente') && pendienteDesde===0"), f'{dev}: un cambio normal sube y no queda nada pendiente')
      ok(pg.evaluate("JSON.parse(localStorage.getItem('badmintonNubeBase')).rev===window.__STORE['club/datos']._rev"), f'{dev}: la base guardada va al día con la nube')
      # error al subir: aviso con el motivo, y al volver la nube se sube solo
      pg.evaluate("window.__CAIDA=true"); pg.evaluate(NUEVA,'Con la nube caída'); pg.wait_for_timeout(1500)
      pg.evaluate("pendienteDesde=Date.now()-61000; ultimoReconectar=0; vigilarNube()"); pg.wait_for_timeout(400)
      t=pg.inner_text('#avisoSinGuardar') if pg.locator('#avisoSinGuardar').count() else ''; ok('SIN GUARDAR' in t and '(' in t, f'{dev}: con la nube caída sale el aviso con el motivo ({t[-40:]})')
      pg.evaluate("goToClubGestion('datos')"); pg.wait_for_timeout(1200)
      c=pg.inner_text('.nube-copias'); ok('No se pudieron leer las copias' in c and 'no hay ninguna copia' not in c, f'{dev}: sin conexión ya no dice «no hay copias», dice que no pudo leerlas')
      pg.evaluate("window.__CAIDA=false"); pg.locator('.asg-btn').click(); pg.wait_for_timeout(2500)
      ok('Con la nube caída' in pg.evaluate(NUBE) and pg.locator('#avisoSinGuardar').count()==0, f'{dev}: al volver la nube, «Reintentar» lo sube y el aviso se va')
    ok(not [e for e in errs if 'hasPending' not in e], f'{dev}: sin errores {errs[:3]}'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
