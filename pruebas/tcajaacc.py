_t=open("/home/claude/test/tcaja.py").read(); exec(_t[:_t.rindex("with sync_playwright() as p:")])
def sd2():
  sd=seedC(); P=sd['club/datos']['taller']['pedidos']
  P[0]['articulosAdicionales']=[{'articuloId':'x','cantidad':1,'precioUnitario':0,'precioBase':3,'dtoTipo':'%','dtoValor':100,'nombre':'CINTA PROTECCIÓN BORDE'}]
  P[1]['articulosAdicionales']=[{'articuloId':'g','cantidad':2,'precioUnitario':2.8,'nombre':'Llavero volante'}]
  P[3]['articulosAdicionales']=[{'articuloId':'z','cantidad':1,'precioUnitario':5,'nombre':'Cosa de ayer'}]
  g=dict(P[2]); g.update({'id':'gar','garantia':True,'pagado':False,'precio':0,'articulosAdicionales':[{'articuloId':'x','cantidad':1,'precioUnitario':3,'nombre':'CINTA PROTECCIÓN BORDE'}]}); P.append(g)
  return sd
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,vh,mov,dev in ((390,844,True,'mov'),(1366,860,False,'pc')):
    pg,errs=pagina(b,vw,vh,mov,sd2(),admin=True)
    pg.goto('https://test.local/app.html'); pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelectorAll('button').forEach(b=>{if(b.textContent.trim()==='Saltar')b.click()})"); pg.wait_for_timeout(300)
    pg.evaluate("showSection('taller'); TallerApp.irATab('contabilidad')"); pg.wait_for_timeout(500); pg.click('#imTabCaja'); pg.wait_for_timeout(600)
    filas=pg.evaluate("(()=>{const t=[...document.querySelectorAll('#imCajaDia .vis-tit')].find(e=>e.textContent==='Artículos vendidos');return t?[...t.nextElementSibling.querySelectorAll('.im-caja-fila')].map(f=>[...f.children].map(c=>c.textContent.trim())):[]})()")
    d={f[1]:f for f in filas}
    ok('CINTA PROTECCIÓN BORDE' in d and d['CINTA PROTECCIÓN BORDE'][0]=='2 ×' and d['CINTA PROTECCIÓN BORDE'][3].startswith('0,00') and d['CINTA PROTECCIÓN BORDE'][2]=='con raqueta', f"{dev}: el protector a 0 € (y el de garantía) sale en «Artículos vendidos» {d.get('CINTA PROTECCIÓN BORDE')}")
    ok(d['Llavero volante'][0]=='4 ×' and d['Llavero volante'][3].startswith('14,60') and d['Llavero volante'][2]=='2 con raqueta', f"{dev}: lo vendido en tienda y lo llevado con raqueta se suman {d['Llavero volante']}")
    ok('Cosa de ayer' not in d and 'Llavero 3D' in d, f'{dev}: solo lo de ese día')
    t=pg.inner_text('#imCajaDia'); ok('(+ 1 × CINTA PROTECCIÓN BORDE)' in t, f'{dev}: en el movimiento de la raqueta se ve lo que llevaba')
    cards=pg.evaluate("[...document.querySelectorAll('#imCajaDia .stat-card')].map(c=>c.innerText.replace(/\\s+/g,' '))")
    ok(cards[0]=='81,00 € Cobrado' and pg.evaluate("document.documentElement.scrollWidth")<=vw+1, f'{dev}: el total cobrado no cambia (81 €) y no descuadra')
    pg.locator('#imCajaDia .vis-tit', has_text='Artículos vendidos').scroll_into_view_if_needed(); pg.screenshot(path=SP+f'cajaacc_{dev}.png')
    ok(not [e for e in errs if 'hasPending' not in e], f'{dev}: sin errores {errs[:2]}'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
