_t=open('/home/claude/test/tform2.py').read(); exec(_t[:_t.index("with sync_playwright() as p:")])
def sem():
  sd=json.loads(json.dumps(seed())); T=sd['club/datos']['taller']
  T['articulos'].append({'id':'k1','nombre':'LLAVERO','codigo':'K1','stock':50,'precio':3,'precioCoste':1,'unidad':'unidades','tipo':'Otro','ventaTienda':True})
  T['ventasTienda']=[{'id':'v9','numero':9,'fecha':AHORA-99999,'pago':'efectivo','lineas':[],'total':1,'anulada':False,'movimientoId':None}]
  return sd
V="TallerApp.getState().ventasTienda.map(v=>v.numero+(v.numProv?'p':''))"
def vender(pg,mov):
  pg.evaluate("document.getElementById('tallerModalRoot').innerHTML=''; showSection('taller'); TallerApp.irATab('tienda')"); pg.wait_for_timeout(400)
  pg.locator('.tpv-art',has_text='LLAVERO').first.click(); pg.wait_for_timeout(250)
  if mov: pg.locator('.tpv-barra').click(); pg.wait_for_timeout(300)
  pg.locator(('#tallerModalRoot ' if mov else '')+'.tpv-ticket .tpv-cobrar').click()
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,vh,mov,dev in ((390,844,True,'mov'),(1366,700,False,'pc')):
    pg,errs=pagina(b,vw,vh,mov,sem(),admin=True); pg.on('dialog',lambda d:d.accept())
    pg.goto('https://test.local/app.html'); pg.wait_for_timeout(3500); pg.evaluate("document.querySelectorAll('button').forEach(b=>{if(b.textContent.trim()==='Saltar')b.click()})"); pg.wait_for_timeout(1500)
    vender(pg,mov); pg.wait_for_timeout(150)
    ok(pg.locator('.tpv-modal-ticket.num-espera').count()==1 and 'provisional' in pg.inner_text('.tpv-tk-vista'), f'{dev}: al cobrar, el número sale provisional y no deja imprimir')
    pg.wait_for_timeout(2500)
    ok(pg.evaluate(V)==['9','10'] and pg.locator('.num-espera').count()==0 and 'T-0010' in pg.inner_text('.tpv-tk-vista') and 'provisional' not in pg.inner_text('.tpv-tk-vista'), f'{dev}: en unos segundos queda confirmado T-0010 {pg.evaluate(V)}')
    # otro dispositivo cobra el 11 a la vez
    vender(pg,mov)
    pg.evaluate("""()=>{const S=window.__STORE,r=JSON.parse(JSON.stringify(S['club/datos']));r.taller.ventasTienda.push({id:'otro',numero:11,fecha:Date.now(),pago:'bizum',lineas:[],total:5,anulada:false,movimientoId:null});r._rev=(r._rev||0)+1;r._disp='otro';S['club/datos']=r;}""")
    pg.wait_for_timeout(3000)
    n=pg.evaluate("window.__STORE['club/datos'].taller.ventasTienda.map(v=>v.numero)"); l=pg.evaluate(V)
    ok(sorted(n)==[9,10,11,12] and sorted(l,key=int)==['9','10','11','12'], f'{dev}: si otro cobra a la vez no se repite: nube {n}, aquí {l}')
    ok('T-0012' in pg.inner_text('.tpv-tk-vista'), f'{dev}: el ticket abierto pasa a T-0012')
    c=pg.evaluate("TallerApp.getState().contabilidad.movimientos.map(m=>m.concepto.slice(0,13))"); ok('Ticket T-0012' in c and 'Ticket T-0011' not in c, f'{dev}: y la contabilidad lleva el mismo número {c}')
    # sin internet: se puede cobrar; se numera al volver
    pg.evaluate("window.__CAIDA=true"); vender(pg,mov); pg.wait_for_timeout(600); vender(pg,mov); pg.wait_for_timeout(6600)
    ok(pg.evaluate("TallerApp.getState().ventasTienda.filter(v=>v.numProv).length")==2 and 'provisional' in pg.inner_text('.tpv-num-aviso') and pg.locator('.num-espera').count()==0, f'{dev}: sin internet se cobra igual y avisa de que es provisional')
    pg.screenshot(path=SP+f'num_{dev}.png')
    pg.evaluate("""()=>{const S=window.__STORE,r=JSON.parse(JSON.stringify(S['club/datos']));r.taller.ventasTienda.push({id:'otro2',numero:13,fecha:Date.now(),pago:'bizum',lineas:[],total:5,anulada:false,movimientoId:null});r._rev++;r._disp='otro';S['club/datos']=r;window.__CAIDA=false;}""")
    pg.wait_for_timeout(8000); n=sorted(pg.evaluate("window.__STORE['club/datos'].taller.ventasTienda.map(v=>v.numero)")); l=pg.evaluate(V)
    ok(n==[9,10,11,12,13,14,15] and sorted(map(str,l))==sorted(map(str,n)), f'{dev}: al volver internet se numeran sin repetir ni saltar {n}')
    # raqueta
    pid=pg.evaluate("(()=>{const x=TallerApp.addPedido({clienteId:'c1',marcaModelo:'Raq Z',cordajeId:'y1',tensionVertical:11,tensionHorizontal:11,precio:16});x.estado='terminado';x.horaFin=Date.now();TallerApp.saveLocal();return x.id})()")
    pg.evaluate("document.getElementById('tallerModalRoot').innerHTML='';TallerApp.irATab('historial')"); pg.wait_for_timeout(500)
    pg.locator('button',has_text='💶 Cobrar').first.click(); pg.wait_for_timeout(400); pg.locator('#tallerModalRoot button',has_text='Cobrar y sacar ticket').click(); pg.wait_for_timeout(3000)
    ok('T-0016' in pg.inner_text('.tpv-tk-vista') and pg.evaluate("TallerApp.getState().ventasTienda.every(v=>!v.numProv)"), f'{dev}: el cobro de una raqueta también se confirma (T-0016)')
    ok(not [e for e in errs if 'hasPending' not in e], f'{dev}: sin errores {errs[:3]}'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
