_t=open('/home/claude/test/tform2.py').read(); exec(_t[:_t.index("with sync_playwright() as p:")])
import urllib.parse
def L(i,n,pr,st): return {'id':i,'nombre':n,'codigo':i,'tipo':'Llavero','precio':pr,'stock':st,'ventaTienda':True,'ventaOnline':True}
def sem():
  s=json.loads(json.dumps(seed()))
  for d in s.values(): d['taller']['articulos']+= [L('g1','Llavero volante',3,10),L('g2','Mochila azul',25,2)]
  return s
SALTAR="document.querySelectorAll('button').forEach(b=>{if(b.textContent.trim()==='Saltar')b.click()})"
PED={'nombre':'Marta <b>Gil</b>','telefono':'600333444','comentarios':'Lo recojo el lunes','consentimiento':True,'creadoEn':AHORA,'total':1,'lineas':[{'id':'g1','nombre':'x','cantidad':2,'precio':0.1},{'id':'g2','nombre':'Mochila azul','cantidad':1,'precio':25}]}
def pon(pg,k,d): pg.evaluate("([k,d])=>firebase.firestore().collection('pedidos_tienda').doc(k).set(d)",[k,d]); pg.wait_for_timeout(700)
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,vh,mov,dev in ((390,844,True,'mov'),(1366,700,False,'pc')):
    def tienda(deny):
      pg,errs=pagina(b,vw,vh,mov,sem()); pg.on('dialog',lambda d:d.accept())
      if deny: pg.add_init_script("window.__DENY=['pedidos_tienda']")
      pg.goto('https://test.local/app.html?tiendaonline=1'); pg.wait_for_timeout(3500); pg.evaluate(SALTAR); pg.wait_for_timeout(500)
      pg.evaluate("carritoTienda={g1:2,g2:1}; renderTiendaOnline()"); pg.wait_for_timeout(500); return pg,errs
    pg,errs=tienda(False)
    pg.locator('#tdoPedido').scroll_into_view_if_needed(); pg.wait_for_timeout(400); pg.screenshot(path=SP+f'pw_form_{dev}.png')
    pg.click('#tdoFenviar'); ok('nombre' in pg.inner_text('.tdo-error'),f'{dev}: pide el nombre')
    pg.fill('#tdoFnombre','Marta Gil'); pg.click('#tdoFenviar'); ok('teléfono' in pg.inner_text('.tdo-error'),f'{dev}: pide el teléfono')
    pg.fill('#tdoFtel','600333444'); pg.click('#tdoFenviar'); ok('casilla' in pg.inner_text('.tdo-error'),f'{dev}: pide aceptar')
    pg.click('#tdoFcom'); pg.keyboard.type('Lunes'); pg.evaluate("renderTiendaOnline()"); pg.keyboard.type(' tarde')
    ok(pg.input_value('#tdoFcom')=='Lunes tarde' and pg.input_value('#tdoFnombre')=='Marta Gil',f'{dev}: si se repinta no pierde lo escrito ni el cursor')
    pg.check('#tdoFacepto'); pg.click('#tdoFenviar'); pg.wait_for_timeout(900)
    d=pg.evaluate("Object.keys(__STORE).filter(k=>k.startsWith('pedidos_tienda/')).map(k=>__STORE[k])")
    ok(len(d)==1 and d[0]['total']==31 and set(d[0])=={'nombre','telefono','comentarios','lineas','total','consentimiento','creadoEn'} and d[0]['lineas'][0]=={'id':'g1','nombre':'Llavero volante','cantidad':2,'precio':3},f'{dev}: se guarda un solo pedido y completo')
    ok(pg.locator('#tdoHecho').count()==1 and pg.locator('#tdoPedido').count()==0 and '31' in pg.inner_text('#tdoHecho'),f'{dev}: el cliente ve «Pedido enviado» y el carrito vacío'); pg.screenshot(path=SP+f'pw_hecho_{dev}.png')
    ok(pg.evaluate("document.documentElement.scrollWidth")<=vw+1 and not errs,f'{dev}: tienda sin descuadre ni errores {errs}'); pg.close()
    pg,errs=tienda(True); pg.fill('#tdoFnombre','Marta Gil'); pg.fill('#tdoFtel','600333444'); pg.check('#tdoFacepto'); pg.click('#tdoFenviar'); pg.wait_for_timeout(900)
    u=urllib.parse.unquote(pg.get_attribute('#tdoFwa','href') or '')
    ok('wa.me/34600000000' in u and '2 x Llavero volante' in u and 'Marta Gil' in u and pg.evaluate("Object.keys(carritoTienda).length")==2,f'{dev}: sin la regla, el pedido sale por WhatsApp y no se pierde'); pg.screenshot(path=SP+f'pw_wa_{dev}.png'); pg.close()
    # app
    pg,errs=pagina(b,vw,vh,mov,sem(),admin=True); pg.on('dialog',lambda d:d.accept())
    pg.goto('https://test.local/app.html'); pg.wait_for_timeout(3000); pg.evaluate(SALTAR); pg.wait_for_timeout(5500)
    pon(pg,'w1',PED); ok('Marta' in pg.inner_text('#avisoPedidoWeb') and '31,00' in pg.inner_text('#avisoPedidoWeb'),f'{dev}: aviso en el menú, sin entrar en el taller'); pg.screenshot(path=SP+f'pw_aviso_{dev}.png')
    pg.locator('#avisoPedidoWeb button').first.click(); pg.wait_for_timeout(800)
    t=pg.inner_text('.im-pedweb'); ok('Marta <b>Gil</b>' in t and '31,00' in t and 'lunes' in t,f'{dev}: «Ver» lleva a la Tienda, con el precio de la app y no el que manda la web')
    ok(pg.evaluate("[...document.querySelectorAll('#tallerTabsNav .tab-badge')].length")==2,f'{dev}: número en la pestaña Tienda')
    pg.evaluate("window.scrollTo(0,0)"); pg.screenshot(path=SP+f'pw_panel_{dev}.png'); ok(pg.evaluate("document.documentElement.scrollWidth")<=vw+1,f'{dev}: panel sin descuadre')
    pg.locator('.pw-wa').click(); ok('wa.me/34600333444' in (pg.evaluate("window.__abierto||''")),f'{dev}: contestar por WhatsApp')
    b0=pg.locator('input[type=search]').first; b0.fill('Lla'); pon(pg,'w2',dict(PED,nombre='Otro',telefono='611000111',lineas=[{'id':'g2','cantidad':5}]))
    ok(b0.input_value()=='Lla' and pg.locator('.im-pedweb .im-solic-card').count()==2,f'{dev}: entra otro pedido sin borrar lo que escribes'); b0.fill('')
    ok('solo quedan 2' in pg.inner_text('.im-pedweb'),f'{dev}: avisa si no hay stock')
    pg.locator('.pw-caja').first.click(); pg.wait_for_timeout(700); pg.screenshot(path=SP+f'pw_caja_{dev}.png')
    ok(pg.locator('.tpv-ticket:visible').count()>=1 and '31,00' in pg.locator('.tpv-ticket:visible').first.inner_text(),f'{dev}: pasa a la caja con su total')
    ok(pg.evaluate("Object.keys(__STORE).filter(k=>k.startsWith('pedidos_tienda/')).length")==2,f'{dev}: sigue en la lista hasta cobrar')
    pg.locator('.tpv-ticket:visible button',has_text='Cobrar').last.click(); pg.wait_for_timeout(1500)
    st=pg.evaluate("(()=>{const s=TallerApp.getState();return [s.ventasTienda.length,s.ventasTienda[0].total,s.ventasTienda[0].clienteNombre,s.articulos.find(a=>a.id==='g1').stock,Object.keys(__STORE).filter(k=>k.startsWith('pedidos_tienda/')).length]})()")
    ok(st==[1,31,'Marta <b>Gil</b>',8,1],f'{dev}: al cobrar: ticket, stock y desaparece {st}')
    pg.evaluate("document.getElementById('tallerModalRoot').innerHTML='';TallerApp.irATab('tienda')"); pg.wait_for_timeout(400); N="Object.keys(__STORE).filter(k=>k.startsWith('pedidos_tienda/')).length"
    pg.evaluate("window.__abierto=''"); pg.locator('.pw-anular').click(); pg.wait_for_timeout(300); pg.locator('.pw-modal-anular button',has_text='No anular').click(); ok(pg.evaluate(N)==1,f'{dev}: «No anular» lo deja')
    pg.locator('.pw-anular').click(); pg.locator('.pw-anular-solo').click(); pg.wait_for_timeout(600)
    ok(pg.locator('.im-pedweb').count()==0 and pg.evaluate(N)==0 and pg.evaluate("window.__abierto")=='',f'{dev}: anular sin avisar')
    pon(pg,'w3',dict(PED,lineas=[{'id':'g1','cantidad':3}])); pg.locator('.pw-caja').click(); pg.wait_for_timeout(500); pg.evaluate("document.getElementById('tallerModalRoot').innerHTML=''")
    pg.locator('.pw-anular').click(); pg.wait_for_timeout(300); pg.fill('.pw-motivo','Se ha agotado'); pg.evaluate("document.getElementById('avisoPedidoWeb')?.remove()"); pg.screenshot(path=SP+f'pw_anular_{dev}.png'); pg.locator('.pw-anular-avisar').click(); pg.wait_for_timeout(700)
    u=urllib.parse.unquote(pg.evaluate("window.__abierto")); st=pg.evaluate("TallerApp.getState().articulos.find(a=>a.id==='g1').stock")
    ok('wa.me/34600333444' in u and '3 x Llavero volante' in u and 'Se ha agotado' in u,f'{dev}: anular avisando, con el motivo')
    ok(pg.evaluate(N)==0 and st==8 and pg.locator('.tpv-art.en-ticket').count()==0,f'{dev}: vacía la caja y no toca el stock {st}')
    ok(pg.evaluate("TallerApp.getState().ventasTienda.length")==1,f'{dev}: las ventas cobradas siguen'); ok(not errs,f'{dev}: app sin errores {errs}'); pg.close()
    pg,errs=pagina(b,vw,vh,mov,sem(),admin=True); pg.add_init_script("window.__DENY=['pedidos_tienda']"); pg.goto('https://test.local/app.html'); pg.wait_for_timeout(3000); pg.evaluate(SALTAR); pg.evaluate("showSection('taller');TallerApp.irATab('tienda')"); pg.wait_for_timeout(1200)
    ok('falta publicar la regla' in pg.inner_text('.im-pedweb'),f'{dev}: sin la regla, la app lo dice'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
