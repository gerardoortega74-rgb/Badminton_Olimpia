_t=open('/home/claude/test/tform2.py').read(); exec(_t[:_t.index("with sync_playwright() as p:")])
import sys
from PIL import Image
def foto(c):
  bf=io.BytesIO(); Image.new('RGB',(300,300),c).save(bf,'JPEG'); return 'data:image/jpeg;base64,'+base64.b64encode(bf.getvalue()).decode()
def sem():
  sd=json.loads(json.dumps(seed())); T=sd['club/datos']['taller']
  for i,c in enumerate(('red','green','blue')):
    T['articulos'].append({'id':f'k{i}','nombre':f'LLAVERO {i}','codigo':f'K{i}','stock':5,'precio':3,'precioCoste':1,'unidad':'unidades','tipo':'Otro','ventaTienda':True,'ventaOnline':True,'foto':None,'tieneFoto':True})
    sd[f'club/datos/taller_fotos/k{i}']={'fotoArticulo':foto(c)}
  sd['publico/datos']={'taller':T,'club':{}}
  return sd

SAL="document.querySelectorAll('button').forEach(b=>{if(b.textContent.trim()==='Saltar')b.click()})"
F="TallerApp.getState().articulos.filter(a=>a.foto).length"; IMG="document.querySelectorAll('.tpv-foto img').length"
# cuenta y controla las descargas de fotos
CTL="""(()=>{const t=setInterval(()=>{if(!window.coleccionFotosTaller)return;clearInterval(t);window.__N=0;const o=window.coleccionFotosTaller;window.coleccionFotosTaller=()=>{const c=o();return Object.assign({},c,{doc:id=>{const d=c.doc(id);return Object.assign({},d,{get:()=>{window.__N++;(window.__IDS=window.__IDS||[]).push(id);if(window.__FALLA&&window.__FALLA(id))return Promise.reject(Object.assign(new Error('x'),{code:'unavailable'}));return new Promise(r=>setTimeout(r,window.__LENTO||0)).then(()=>d.get())}})}})}},1)})()"""
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,vh,mov,dev in ((390,844,True,'mov'),(1366,700,False,'pc')):
    def abrir(pg,sec='tienda',ms=3500):
      pg.goto('https://test.local/app.html'); pg.wait_for_timeout(ms); pg.evaluate(SAL); pg.wait_for_timeout(300); pg.evaluate("showSection('taller');TallerApp.irATab('%s')"%sec); pg.wait_for_timeout(500)
    sd=sem(); sd['club/datos/taller_fotos/k0__extra']={'fotos':[foto('pink')]}
    pg,errs=pagina(b,vw,vh,mov,sd,admin=True); pg.on('dialog',lambda d:d.accept()); pg.add_init_script(CTL)
    abrir(pg); ok(pg.evaluate(F)==3 and pg.evaluate(IMG)==3 and pg.evaluate("TallerApp.getState().articulos.find(a=>a.id==='k0').fotosExtra.length")==1, f'{dev}: salen las fotos de los artículos y las extras')
    n1=pg.evaluate('window.__N'); abrir(pg,ms=2500); n2=pg.evaluate('window.__N'); ids=pg.evaluate('window.__IDS||[]')
    ok(pg.evaluate(IMG)==3 and not [i for i in ids if i.startswith('k')], f'{dev}: al volver a abrir salen del dispositivo, sin descargarlas otra vez ({n1} -> {n2} descargas)')
    # cambia una foto en otro dispositivo
    pg.evaluate("""f=>{const S=window.__STORE;S['club/datos/taller_fotos/k1']={fotoArticulo:f};const r=JSON.parse(JSON.stringify(S['club/datos']));r.taller.articulos.find(a=>a.id==='k1').fotoV=777;r._rev=(r._rev||0)+1;r._disp='otro';firebase.firestore().collection('club').doc('datos').set(r);}""",foto('yellow')); pg.wait_for_timeout(4500)
    ok(pg.evaluate("TallerApp.getState().articulos.find(a=>a.id==='k1').foto")==foto('yellow'), f'{dev}: una foto cambiada en otro dispositivo llega sola')
    pg.evaluate("f=>{const a=TallerApp.getState().articulos.find(a=>a.id==='k2');a.foto=f;guardarFotoArticuloTallerEnNube('k2',f);TallerApp.saveLocal();}",foto('black')); pg.wait_for_timeout(2500)
    ok(pg.evaluate("window.__STORE['club/datos/taller_fotos/k2'].fotoArticulo")==foto('black') and pg.evaluate("window.__STORE['club/datos'].taller.articulos.find(a=>a.id==='k2').fotoV>0"), f'{dev}: cambiar una foto aquí se guarda y avisa a los demás')
    pg.evaluate("TallerApp.getState().articulos.find(a=>a.id==='k2').foto=null;guardarFotoArticuloTallerEnNube('k2',null);TallerApp.saveLocal()"); pg.wait_for_timeout(2000)
    ok(pg.evaluate("window.__STORE['club/datos'].taller.articulos.find(a=>a.id==='k2').tieneFoto")==False, f'{dev}: quitar una foto la quita de verdad')
    ok(not errs, f'{dev}: sin errores {errs[:3]}'); pg.close()
    # fallos: una falla 2 veces y se recupera; otra falla siempre
    pg,errs=pagina(b,vw,vh,mov,sem(),admin=True); pg.add_init_script(CTL+";window.__c={};window.__FALLA=id=>{if(id==='k1')return !window.__OK1;if(id==='k0'){window.__c.k0=(window.__c.k0||0)+1;return window.__c.k0<3}return false};")
    abrir(pg); pg.wait_for_timeout(9000)
    st=pg.evaluate("TallerApp.getState().articulos.filter(a=>a.id[0]==='k').map(a=>!!a.foto)")
    ok(st==[True,False,True] and 'No se han podido descargar 1 foto' in pg.inner_text('#avisoFotos'), f'{dev}: si falla una, salen las demás, reintenta y avisa {st}')
    pg.screenshot(path=SP+f'fotos_{dev}.png')
    pg.evaluate("TallerApp.getState().articulos[0].stock=1;TallerApp.saveLocal()"); pg.wait_for_timeout(2000)
    ok(pg.evaluate("window.__STORE['club/datos'].taller.articulos.find(a=>a.id==='k1').tieneFoto")==True, f'{dev}: la que no se ha bajado no se marca como «sin foto»')
    pg.evaluate("window.__OK1=1"); pg.locator('#avisoFotos button',has_text='Reintentar').click(); pg.wait_for_timeout(3000)
    ok(pg.evaluate(IMG)==3 and pg.locator('#avisoFotos').count()==0, f'{dev}: «Reintentar» la trae'); pg.close()
    # lenta: progreso, y no borra lo que se escribe en Nuevo
    pg,errs=pagina(b,vw,vh,mov,sem(),admin=True); pg.add_init_script(CTL+";window.__LENTO=2500;")
    abrir(pg,'tienda',2600); pg.wait_for_function("document.getElementById('avisoFotos')",timeout=8000); v=pg.locator('#avisoFotos').count() and 'Descargando fotos' in pg.inner_text('#avisoFotos')
    pg.evaluate("TallerApp.irATab('nuevo')"); pg.wait_for_timeout(300); pg.evaluate("(()=>{const i=[...document.querySelectorAll('#tallerMainArea input[type=text]')].filter(e=>e.offsetParent)[0];i.id='zz';i.value='Ana';})()"); pg.wait_for_timeout(16000)
    ok(v and pg.locator('#zz').count()==1 and pg.input_value('#zz')=='Ana' and pg.evaluate(F)==3, f'{dev}: con conexión lenta enseña el progreso y no borra lo que se está escribiendo {v} {pg.locator('#zz').count()} {pg.evaluate(F)}'); pg.close()
    # publico
    sd=sem(); sd['club/datos/taller_fotos/PX']={'fotoAntes':foto('red')}; sd['publico/datos']['taller']['pedidos']=[{'id':'PX','clienteId':'c1','estado':'pendiente','horaLlegada':AHORA,'marcaModelo':'R'}]
    pg,errs=pagina(b,vw,vh,mov,sd); pg.add_init_script(CTL); pg.goto('https://test.local/app.html?tiendaonline=1'); pg.wait_for_timeout(4500)
    ok(pg.evaluate("document.querySelectorAll('.tdo-foto img').length")>=3 and 'PX' not in pg.evaluate('window.__IDS'), f'{dev}: la tienda online enseña las fotos y ya no descarga las raquetas de los clientes'); ok(not errs, f'{dev}: online sin errores {errs[:3]}'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
