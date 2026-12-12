_t=open('/home/claude/test/tform2.py').read(); exec(_t[:_t.index("with sync_playwright() as p:")])
import io
from PIL import Image, ImageDraw
im=Image.new('RGB',(600,900),'#D8C7A8'); dr=ImageDraw.Draw(im); dr.ellipse((150,60,450,480),outline='white',width=14); dr.line((300,480,300,860),fill='white',width=14)
bf=io.BytesIO(); im.save(bf,'JPEG',quality=70); FOTO='data:image/jpeg;base64,'+base64.b64encode(bf.getvalue()).decode()
SALTAR="document.querySelectorAll('button').forEach(b=>{if(b.textContent.trim()==='Saltar')b.click()})"
def sem(curso=True, largo=False):
  sd=json.loads(json.dumps(seed())); t=sd['club/datos']['taller']
  t['articulos'].append({'id':'g1','nombre':'GRIP COLORES · morado','codigo':'G1','stock':5,'precio':2,'unidad':'unidades','tipo':'Otro'})
  p=t['pedidos'][0]
  p.update({'id':'P1','marcaModelo':'Yonex Astrox 88D Pro 4U Edición Especial' if largo else 'Yonex Astrox 88D Pro','cordajeId':'s088','cordajeIdH':'y1','tensionVertical':11.5,'tensionHorizontal':12,'pretensado':True,
     'cantidadCordaje':5,'cantidadCordajeH':4,'notas':'Cuidado con el ojal 7, está tocado. Nudo de inicio arriba.' + (' El cliente quiere que le avisemos si vemos alguna grieta en el marco antes de tensar.' if largo else ''),
     'fotoAntes':None,'tieneFotoAntes':True,'estado':'en_proceso' if curso else 'pendiente','horaInicio':(AHORA-12*60000) if curso else None,'horaLlegada':AHORA-40*60000,
     'articulosAdicionales':[{'articuloId':'g1','cantidad':1,'precioUnitario':2,'nombre':'GRIP COLORES · morado'}]})
  t['pedidos'].append({'id':'P2','clienteId':'c1','marcaModelo':'Victor Thruster K','cordajeId':'y1','tensionVertical':11,'tensionHorizontal':11,'precio':16,'estado':'pendiente','horaLlegada':AHORA-10*60000,'notas':'','pagado':False,'articulosAdicionales':[],'aplazado':False})
  sd['club/datos']['club']={'nombre':'Bádminton Olimpia','localidad':'Torrelavega'}
  sd['club/datos/taller_fotos/P1']={'fotoAntes':FOTO,'fotoDespues':None}
  return sd
with sync_playwright() as p:
  b=p.chromium.launch()
  import sys
  for vw,vh,dev,largo in [x for x in ((1280,800,'tablet-horizontal',False),(800,1280,'tablet-vertical',False),(1024,768,'ipad',True),(390,844,'movil',False),(1366,700,'pc',True)) if x[2] in sys.argv[1:]]:
    pg,errs=pagina(b,vw,vh,vw<500,sem(True,largo),admin=True)
    pg.goto('https://test.local/app.html?pantalla=1'); pg.wait_for_timeout(4200); pg.evaluate(SALTAR); pg.wait_for_timeout(1200)
    ok(pg.locator('#pantallaTaller').count()==1, f'{dev}: con ?pantalla=1 se abre sola la pantalla de taller')
    t=pg.inner_text('#pantallaTaller')
    ok(all(x in t for x in ('Yonex Astrox 88D Pro','Lucía','VERTICALES','HORIZONTALES','11,5','12','PRETENSADO','HÍBRIDO','GRIP COLORES · morado','ojal 7','5 m','4 m')), f'{dev}: raqueta, dueño, los dos cordajes, tensiones, opciones, extras y notas')
    ok(pg.locator('.pt-foto img').count()==1 and pg.evaluate("document.querySelector('.pt-foto img').naturalWidth")==600, f'{dev}: trae y muestra la foto de la raqueta')
    a=pg.inner_text('.pt-llevas'); pg.wait_for_timeout(2100); c=pg.inner_text('.pt-llevas'); r=pg.inner_text('.pt-resta')
    ok(a!=c and a.startswith('12:') and ':' in r, f'{dev}: el tiempo corre ({a} → {c}) y marca lo que queda ({r})')
    m=pg.evaluate("""(()=>{const R=document.getElementById('pantallaTaller').getBoundingClientRect();const fuera=[...document.querySelectorAll('#pantallaTaller .pt-crono, #pantallaTaller .pt-raqueta, #pantallaTaller .pt-cuerda, #pantallaTaller .pt-notas, #pantallaTaller .pt-foto, #pantallaTaller .pt-chips')].filter(e=>{const r=e.getBoundingClientRect();return r.bottom>R.bottom+1||r.right>R.right+1||r.left<-1||r.top<0}).map(e=>e.className);
      const i=document.querySelector('.pt-info');return {fuera,desborda:i.scrollHeight-i.clientHeight,ancho:document.documentElement.scrollWidth}})()""")
    ok(not m['fuera'] and m['desborda']<=1, f'{dev}: todo cabe en la pantalla, sin cortes {m}')
    pg.screenshot(path=SP+f'pantalla_{dev}.png')
    # se pasa de la hora: en rojo
    pg.evaluate("(()=>{const s=TallerApp.getState();s.pedidos.find(p=>p.id==='P1').horaInicio=Date.now()-70*60000;})()"); pg.wait_for_timeout(1300)
    ok(pg.locator('.pt-crono.tarde').count()==1 and pg.inner_text('.pt-resta').startswith('+'), f'{dev}: si se pasa del tiempo previsto, sale en rojo con el retraso')
    # se termina en otro dispositivo y se empieza la siguiente
    pg.evaluate("(()=>{const s=TallerApp.getState();const a=s.pedidos.find(p=>p.id==='P1');a.estado='terminado';a.horaFin=Date.now();})()"); pg.wait_for_timeout(1300)
    t=pg.inner_text('#pantallaTaller'); ok('Ninguna raqueta en curso' in t and 'SIGUIENTE' in t and 'Victor Thruster K' in t, f'{dev}: al terminar, avisa de que no hay ninguna y enseña la siguiente de la cola')
    pg.screenshot(path=SP+f'pantalla_nada_{dev}.png')
    pg.evaluate("(()=>{const s=TallerApp.getState();const a=s.pedidos.find(p=>p.id==='P2');a.estado='en_proceso';a.horaInicio=Date.now();})()"); pg.wait_for_timeout(1300)
    t=pg.inner_text('#pantallaTaller'); ok('Victor Thruster K' in t and 'CORDAJE' in t and 'Sin foto' in t and pg.inner_text('.pt-llevas').startswith('0:0'), f'{dev}: al empezar otra, cambia sola a la nueva')
    pg.locator('.pt-cerrar').click(); ok(pg.locator('#pantallaTaller').count()==0, f'{dev}: se cierra con la ✕')
    pg.evaluate("TallerApp.irATab('cola')"); pg.wait_for_timeout(500); pg.locator('.pt-abrir').click(); pg.wait_for_timeout(400)
    ok(pg.locator('#pantallaTaller').count()==1, f'{dev}: y se abre desde el botón de la cola'); 
    ok(not [e for e in errs if 'hasPending' not in e], f'{dev}: sin errores {errs[:3]}'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
