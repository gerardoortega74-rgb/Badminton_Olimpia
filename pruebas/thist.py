_t=open('/home/claude/test/tform2.py').read(); exec(_t[:_t.index("with sync_playwright() as p:")])
import sys, re
from PIL import Image, ImageDraw
im=Image.new('RGB',(1100,1500),'#D8C7A8'); dr=ImageDraw.Draw(im); dr.ellipse((300,100,800,800),outline='white',width=20); dr.line((550,800,550,1450),fill='white',width=20)
bf=io.BytesIO(); im.save(bf,'JPEG',quality=80); FOTO='data:image/jpeg;base64,'+base64.b64encode(bf.getvalue()).decode()
SALTAR="document.querySelectorAll('button').forEach(b=>{if(b.textContent.trim()==='Saltar')b.click()})"
D=86400000
def ped(i,cli,raq,cV,cH,tV,tH,dias,pre=False,est='entregado'):
  return {'id':i,'clienteId':cli,'marcaModelo':raq,'cordajeId':cV,'cordajeIdH':cH,'tensionVertical':tV,'tensionHorizontal':tH,'pretensado':pre,'precio':24,'estado':est,'horaLlegada':AHORA-dias*D,'horaInicio':None,'horaFin':None,'notas':'','pagado':True,'articulosAdicionales':[],'aplazado':False}
def sem():
  sd=json.loads(json.dumps(seed())); t=sd['club/datos']['taller']
  sd['club/datos']['club']={'nombre':'Bádminton Olimpia','localidad':'Torrelavega'}
  t['clientes']=[{'id':'c1','nombre':'Lucía Herrera','telefono':'600 111 222'},{'id':'c2','nombre':'Marta Gil','telefono':'600333444'},{'id':'c3','nombre':'Pablo Sin Teléfono','telefono':''}]
  t['pedidos']=[ped('P1','c1','Yonex Astrox 88D Pro','s088','y1',11.5,12,2,True), ped('P0','c1','yonex astrox 88d pro','y1',None,11,11,40), ped('P00','c1','Yonex Astrox 88D Pro','y1',None,11,11,90),
                ped('P3','c1','Victor Thruster K','s999',None,10.5,10.5,20), ped('P4','c3','Li-Ning X','y1',None,11,11,5)]
  t['pedidos'][0]['tieneFotoAntes']=True
  sd['club/datos/taller_fotos/P1']={'fotoAntes':FOTO,'fotoDespues':None}
  sd['publico/datos']={'taller':t}
  return sd
HIST="Object.keys(window.__STORE).filter(k=>k.startsWith('historial_raquetas/'))"
with sync_playwright() as p:
  b=p.chromium.launch()
  modo=sys.argv[1]
  if modo=='app':
    pg,errs=pagina(b,1366,700,False,sem(),admin=True)
    pg.goto('https://test.local/app.html'); pg.wait_for_timeout(4200); pg.evaluate(SALTAR); pg.wait_for_timeout(9500)
    ks=pg.evaluate(HIST); ok(len(ks)==1, f'se publica un documento solo para la clienta con teléfono y raquetas (ni la que no tiene raquetas ni el que no tiene teléfono) -> {len(ks)}')
    d=pg.evaluate("window.__STORE[%s[0]]"%HIST); txt=json.dumps(d,ensure_ascii=False)
    ok(re.fullmatch(r'historial_raquetas/[0-9a-f]{64}',ks[0]) is not None and '600' not in txt.replace(d['raquetas'][0]['foto'],'') and 'Herrera' not in txt and d['nombre']=='Lucía', 'el documento va por huella; dentro no hay teléfono ni apellidos')
    r=d['raquetas']; ok([x['n'] for x in r]==['Yonex Astrox 88D Pro','Victor Thruster K'] and r[0]['veces']==3 and r[1]['veces']==1, f"agrupa por raqueta aunque cambien mayúsculas: {[(x['n'],x['veces']) for x in r]}")
    o=r[0]['opciones']; ok(len(o)==2 and o[0]['cV'].endswith('ROJO') and o[0]['cH']=='Yonex BG65 · Blanco' and o[0]['tV']==11.5 and o[0]['tH']==12 and o[0]['pre'] and o[1]['veces']==2 and o[1]['tV']==11, f'guarda las opciones usadas, la última primero y las repetidas contadas -> {o}')
    f=r[0]['foto']; w,h=Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).size
    ok(f.startswith('data:image/jpeg') and max(w,h)==420 and len(f)<60000 and r[1]['foto']=='', f'la foto va reducida ({w}x{h}, {len(f)//1024} KB) y la raqueta sin foto va sin ella')
    a=d['actualizadoEn']; pg.evaluate("publicarHistorialRaquetas()"); pg.wait_for_timeout(1500)
    ok(pg.evaluate("window.__STORE[%s[0]].actualizadoEn"%HIST)==a, 'si no cambia nada no vuelve a subirlo')
    # ficha del cliente
    pg.evaluate("showSection('taller'); TallerApp.irATab('cuentas')"); pg.wait_for_timeout(500)
    pg.locator('.card-head', has_text='Lucía Herrera').click(); pg.wait_for_timeout(400)
    t=pg.inner_text('.im-hraq'); ok(pg.locator('.im-hraq-card').count()==2 and pg.locator('.im-hraq-card img').count()==1 and '3 veces' in t and 'Última: CORDAJE TOPO' in t and '11,5 / 12 kg' in t and 'pretensado' in t, 'la ficha del cliente enseña «Sus raquetas» con foto, veces y opciones')
    pg.screenshot(path=SP+'hist_ficha.png')
    pg.locator('.im-hraq-card img').click(); pg.wait_for_timeout(300); ok(pg.evaluate("document.querySelectorAll('img[src^=\"data:image/jpeg\"]').length")>=2, 'al tocar la foto se abre en grande')
    # nueva raqueta -> se actualiza
    pg.evaluate("(()=>{TallerApp.addPedido({clienteId:'c1',marcaModelo:'Victor Thruster K',cordajeId:'y1',tensionVertical:11,tensionHorizontal:11,precio:24});TallerApp.saveLocal();})()"); pg.wait_for_timeout(9500)
    d2=pg.evaluate("window.__STORE[%s[0]]"%HIST); ok(d2['raquetas'][0]['n']=='Victor Thruster K' and d2['raquetas'][0]['veces']==2, 'al entrar otra raqueta el historial se actualiza solo')
    pg.evaluate("(()=>{TallerApp.getState().clientes.find(c=>c.id==='c1').telefono='';TallerApp.saveLocal();})()"); pg.wait_for_timeout(9500)
    ok(len(pg.evaluate(HIST))==0, 'si se le quita el teléfono, su historial publicado se borra')
    open('/home/claude/test/hist_doc.json','w').write(json.dumps({ks[0]:d}))
    ok(not errs, f'sin errores {errs[:3]}'); pg.close()
    # sin permiso en las reglas: no rompe nada
    sd=sem(); pg,errs=pagina(b,1366,700,False,sd,admin=True); pg.add_init_script("window.__DENY=['^historial_raquetas/']")
    pg.goto('https://test.local/app.html'); pg.wait_for_timeout(4200); pg.evaluate(SALTAR); pg.wait_for_timeout(9500)
    pg.evaluate("showSection('taller')"); pg.wait_for_timeout(400)
    ok(len(pg.evaluate(HIST))==0 and not errs and pg.locator('#tallerScreen').is_visible(), 'sin la regla nueva en Firebase la app sigue funcionando igual'); pg.close()
  else:
    doc=json.load(open('/home/claude/test/hist_doc.json'))
    vw,vh,dev=((390,844,'mov') if modo=='mov' else (1366,700,'pc'))
    sd=sem(); sd.update(doc); pg,errs=pagina(b,vw,vh,dev=='mov',sd)
    pg.goto('https://test.local/app.html?raqueta=1'); pg.wait_for_timeout(3000)
    ok(not pg.locator('#frmHistorial').is_visible(), f'{dev}: sin datos no enseña nada')
    pg.fill('#frmNombre','lucia'); pg.wait_for_timeout(900); ok(not pg.locator('#frmHistorial').is_visible(), f'{dev}: solo con el nombre NO enseña nada')
    pg.fill('#frmTelefono','600999888'); pg.wait_for_timeout(1000)
    ok('primera raqueta' in pg.inner_text('#frmHistorial') and pg.locator('.tph-card').count()==0, f'{dev}: nombre correcto con otro teléfono: no ve nada de ella y le dice que es su primera raqueta')
    pg.fill('#frmNombre','Marta'); pg.fill('#frmTelefono','600 111 222'); pg.wait_for_timeout(1000)
    ok(pg.locator('.tph-card').count()==0, f'{dev}: teléfono correcto con otro nombre: tampoco')
    pg.fill('#frmNombre','  LUCIA '); pg.fill('#frmApellidos','Herrera'); pg.fill('#frmTelefono','+34 600 11 12 22'); pg.wait_for_timeout(1000)
    t=pg.inner_text('#frmHistorial')
    ok(pg.locator('.tph-card').count()==2 and 'Hola de nuevo, Lucía' in t and 'La has traído 3 veces' in t and pg.locator('.tph-card img').count()==1, f'{dev}: con su nombre (sin tilde) y su teléfono (con +34 y espacios) ve sus 2 raquetas con foto')
    ok('La última vez' in t and '11,5 / 12 kg' in t and 'pretensado' in t and 'Yonex BG65 · Blanco · 11 kg' in t and '2 veces' in t, f'{dev}: y las opciones que usó antes')
    ok(pg.evaluate("document.activeElement && document.activeElement.id")=='frmTelefono', f'{dev}: no le quita el cursor mientras escribe')
    pg.screenshot(path=SP+f'hist_form_{dev}.png',full_page=True)
    pg.locator('.tph-card[data-raqueta="0"] .tph-cab').click(); pg.wait_for_timeout(400)
    v=pg.evaluate("({raq:document.getElementById('frmRaqueta').value,tV:document.getElementById('frmTensionV').value,tH:document.getElementById('frmTensionH').value,pre:document.getElementById('frmPretensado').checked,f:frmRaq})")
    ok(v['raq']=='Yonex Astrox 88D Pro' and v['tV']=='11,5' and v['tH']=='12' and v['pre'] and v['f']['hibrido'] and v['f']['cordajeId']=='s088' and v['f']['cordajeIdH']=='y1', f"{dev}: al tocar su raqueta se rellena todo como la última vez (híbrido, 11,5/12, pretensado) -> {v['raq']},{v['tV']},{v['tH']}")
    ok('Ya la conocemos' in pg.inner_text('#frmRaqNueva') and pg.locator('.tph-card.on').count()==1 and 'como la última vez' in pg.inner_text('.tph-aviso'), f'{dev}: le dice que esa raqueta ya la conocemos')
    pg.locator('.tph-card[data-raqueta="0"] .tph-op[data-opcion="1"]').click(); pg.wait_for_timeout(400)
    v=pg.evaluate("({tV:document.getElementById('frmTensionV').value,pre:document.getElementById('frmPretensado').checked,f:frmRaq})")
    ok(v['tV']=='11' and not v['pre'] and not v['f']['hibrido'] and v['f']['cordajeId']=='y1', f'{dev}: puede repetir otra opción anterior (BG65 a 11 kg)')
    pg.locator('.tph-card[data-raqueta="1"] .tph-cab').click(); pg.wait_for_timeout(400)
    ok('no nos queda' in pg.inner_text('.tph-aviso') and pg.evaluate("frmRaq.cordajeId")=='' and pg.evaluate("document.getElementById('frmTensionV').value")=='10,5', f'{dev}: si aquel cordaje está agotado, avisa y deja elegir otro')
    pg.click('#frmHistNueva'); pg.wait_for_timeout(300); pg.fill('#frmRaqueta','Babolat X-Feel'); pg.wait_for_timeout(200)
    ok('Raqueta nueva' in pg.inner_text('#frmRaqNueva'), f'{dev}: si escribe otra raqueta le dice que es nueva')
    pg.fill('#frmRaqueta','astrox 88d'); pg.wait_for_timeout(200); ok('Ya la conocemos' in pg.inner_text('#frmRaqNueva'), f'{dev}: y si escribe una suya (aunque sea a medias) la reconoce')
    m=pg.evaluate("(()=>{const r=document.getElementById('frmHistorial').getBoundingClientRect();return {ancho:document.documentElement.scrollWidth,der:Math.round(r.right),btn:Math.min(...[...document.querySelectorAll('.tph-op,.tph-cab,.tph-nueva')].map(e=>e.getBoundingClientRect().height))}})()")
    ok(m['ancho']<=vw and m['der']<=vw and m['btn']>=44, f'{dev}: cabe en la pantalla y los botones se pueden tocar bien {m}')
    # enviar sigue funcionando
    pg.locator('.tph-card[data-raqueta="0"] .tph-cab').click(); pg.wait_for_timeout(300); pg.check('#frmConsent'); pg.click('#frmEnviar'); pg.wait_for_timeout(1500)
    sol=pg.evaluate("Object.keys(window.__STORE).filter(k=>k.startsWith('solicitudes_raqueta/')).map(k=>window.__STORE[k])")
    ok(len(sol)==1 and regla_ok(sol[0]) and sol[0]['raqueta']=='Yonex Astrox 88D Pro' and sol[0]['tension']==11.5 and sol[0]['pretensado'] is True, f'{dev}: se envía bien y cumple la regla de Firebase del formulario')
    ok(not errs, f'{dev}: sin errores {errs[:3]}'); pg.close()
    # sin la regla: el formulario funciona como siempre
    pg,errs=pagina(b,vw,vh,dev=='mov',sd); pg.add_init_script("window.__DENY=['^historial_raquetas/']")
    pg.goto('https://test.local/app.html?raqueta=1'); pg.wait_for_timeout(3000); pg.fill('#frmNombre','Lucia'); pg.fill('#frmTelefono','600111222'); pg.wait_for_timeout(1200)
    ok(not pg.locator('#frmHistorial').is_visible() and not errs, f'{dev}: sin la regla en Firebase el formulario sigue como hasta ahora'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
