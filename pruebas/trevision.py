_t=open('/home/claude/test/tform2.py').read(); exec(_t[:_t.index("with sync_playwright() as p:")])
def P(i,cli,est,**k):
  d={'id':i,'clienteId':cli,'marcaModelo':'Raq '+i,'cordajeId':'y1','tensionVertical':11,'tensionHorizontal':11,'precio':16,'estado':est,'horaLlegada':AHORA-90*60000,'horaInicio':None,'horaFin':None,'notas':'','pagado':False,'articulosAdicionales':[],'aplazado':False}; d.update(k); return d
with sync_playwright() as p:
  b=p.chromium.launch(); sd=json.loads(json.dumps(seed())); T=sd['club/datos']['taller']
  T['pedidos']=[P('A','c1','en_proceso',horaInicio=AHORA-20*60000),P('B','c1','en_proceso',horaInicio=AHORA-5*60000,horaLlegada=AHORA-80*60000),
     P('C','c1','terminado',pagado=True,fechaPago=AHORA,horaFin=AHORA),P('D','c1','terminado',pagado=True,fechaPago=AHORA,horaFin=AHORA)]
  T['ventasTienda']=[{'id':'v1','numero':10,'fecha':AHORA,'pago':'efectivo','tipo':'encordado','pedidoId':'C','pedidoIds':['C','D'],'clienteId':'c1','clienteNombre':'X','lineas':[{'pedidoId':'C','nombre':'Raq C','cantidad':1,'precio':16},{'pedidoId':'D','nombre':'Raq D','cantidad':1,'precio':16}],'total':32,'anulada':False,'movimientoId':None}]
  pg,errs=pagina(b,1366,700,False,sd,admin=True); pg.on('dialog',lambda d:d.accept())
  pg.goto('https://test.local/app.html'); pg.wait_for_timeout(4000); pg.evaluate("document.querySelectorAll('button').forEach(b=>{if(b.textContent.trim()==='Saltar')b.click()})"); pg.wait_for_timeout(500)
  d=pg.evaluate("TallerApp.pantallaPlano()"); ok(d['p']['id']=='B' and abs(d['p']['estimada']-(AHORA+30*60000))<2000, 'con dos raquetas empezadas la tablet tiene hora prevista')
  print('2 FUSION numeros', pg.evaluate("fusionar3({v:[{id:'a',numero:1}]},{v:[{id:'a',numero:1},{id:'l',numero:2}]},{v:[{id:'a',numero:1},{id:'r',numero:2}]}).v.map(x=>x.id+':'+x.numero)"))
  pg.evaluate("programarSyncNube()"); pg.evaluate("subirCopiaPublica()"); pg.wait_for_timeout(4000)
  pub=pg.evaluate("(window.__STORE['publico/datos']||{}).taller"); ok('Herrera' not in json.dumps(pub,ensure_ascii=False) and pub['clientes'][0]['nombre']=='Lucía','lo público no lleva apellidos'); print('3 PUBLICO', json.dumps(pub and {'clientes':pub['clientes'][:3],'pedido':{k:pub['pedidos'][0].get(k) for k in ('marcaModelo','clienteId','precio','pagado')},'n':len(pub['pedidos'])},ensure_ascii=False))
  pg.evaluate("showSection('taller'); TallerApp.irATab('cola')"); pg.wait_for_timeout(700)
  n=pg.locator('.im-editar-lista').count(); pg.locator('.im-editar-lista').first.click(); pg.wait_for_timeout(500)
  pg.locator('.im-editar textarea').last.fill('una nota'); pg.locator('#tallerModalRoot button',has_text='Guardar').first.click(); pg.wait_for_timeout(600)
  v=pg.evaluate("TallerApp.getState().ventasTienda[0]"); ok(v['total']==32 and [l.get('pedidoId') for l in v['lineas']]==['C','D'],'editar una raqueta no rompe el ticket conjunto')
  print('4 TICKET CONJUNTO tras editar una nota', n, pg.evaluate("(()=>{const v=TallerApp.getState().ventasTienda[0];return [v.total,v.lineas.length,v.pedidoIds]})()"))
  print('5 errores',errs[:3]); b.close()

print('TOTAL',sum(R),'/',len(R))
