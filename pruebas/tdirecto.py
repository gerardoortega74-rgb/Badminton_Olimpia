exec(open('/home/claude/test/tportadas.py').read().split("with sync_playwright() as p:")[0])
WEB=open('/home/claude/Badminton_Olimpia/index.html',encoding='utf-8').read()
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,vh,mov,dev in ((390,844,True,'mov'),(1366,860,False,'pc')):
    for caso,flag,enweb in (('sin torneo en juego',False,True),('torneo en juego y marcado «Mostrar en la web»',True,True),('torneo en juego SIN marcar «Mostrar en la web»',True,False),('torneo en juego, dato de web ausente',True,None),('datos antiguos',None,None)):
      pub={'web':{'eslogan':'x'},'torneo':{'meta':{'title':'Bádminton Olimpia Torrelavega'},'categories':[]},'torneoActivoId':'t1'}
      if flag is not None: pub['torneoEnDirecto']=flag
      if enweb is not None: pub['torneoActivoEnWeb']=enweb
      pg=b.new_page(viewport={'width':vw,'height':vh},is_mobile=mov); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
      pg.route('**/*',ruta(WEB)); pg.add_init_script('window.__SEED='+json.dumps({'publico/datos':pub})+';try{sessionStorage.setItem("introClubVisto","1")}catch(e){}')
      pg.goto('https://test.local/'); pg.wait_for_timeout(2000)
      hay=pg.locator('.en-directo').count()>0; area=pg.locator('#areaTorneo').is_visible()
      esp=(flag is True and enweb is True)
      ok(hay==esp and area==esp, f'{dev} {caso}: aviso en directo {"sí" if hay else "no"}, acceso torneo {"sí" if area else "no"}')
      ok(not errs, f'{dev} {caso}: sin errores {errs}'); pg.close()
  b.close()
print(sum(R),'/',len(R))
