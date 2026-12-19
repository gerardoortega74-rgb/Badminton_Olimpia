_t=open('/home/claude/test/tpantalla.py').read(); exec(_t[:_t.index("with sync_playwright() as p:\n  b=p.chromium.launch()")])
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,vh,dev in ((390,844,'movil'),(360,740,'movil-estrecho'),(1366,700,'pc')):
    for confoto in (True,False):
      sd=sem(True); P=sd['club/datos']['taller']['pedidos'][0]; P['notas']='📝 Rellenado por el cliente · Cordaje: que se lo aconseje'; P['marcaModelo']='KUIKMA Lite BR560'
      if not confoto: del sd['club/datos/taller_fotos/P1']; P['tieneFotoAntes']=False
      pg,errs=pagina(b,vw,vh,vw<500,sd,admin=True)
      pg.goto('https://test.local/app.html'); pg.wait_for_timeout(4200); pg.evaluate(SALTAR); pg.wait_for_timeout(800)
      pg.evaluate("showSection('taller'); TallerApp.irATab('cola')"); pg.wait_for_timeout(900)
      r=pg.evaluate("""(()=>{const c=document.querySelector('.im-raqueta.en-curso');const C=c.getBoundingClientRect();const k=[...c.children].filter(e=>getComputedStyle(e).display!=='none').map(e=>({n:e.className||e.tagName,r:e.getBoundingClientRect()}));
        const sol=[];for(let i=0;i<k.length;i++)for(let j=i+1;j<k.length;j++){const a=k[i].r,b=k[j].r;if(a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1)sol.push(k[i].n+' / '+k[j].n);}
        return {sol,estrechos:k.filter(x=>!/im-foto/.test(x.n)&&x.r.width<C.width*0.6).map(x=>x.n),fuera:k.filter(x=>x.r.right>C.right+1||x.r.left<C.left-1).map(x=>x.n),foto:!!c.querySelector('img.im-foto'),sw:document.documentElement.scrollWidth}})()""")
      ok(not r['sol'] and not r['estrechos'] and not r['fuera'] and r['foto']==confoto and r['sw']<=vw+1, f"{dev} {'con' if confoto else 'sin'} foto: la tarjeta «Encordando ahora» no monta textos ni se sale {r}")
      if confoto: pg.locator('.im-raqueta.en-curso').scroll_into_view_if_needed(); pg.screenshot(path=SP+f'encurso_{dev}.png')
      ok(not errs, f'{dev}: sin errores {errs[:2]}'); pg.close()
  b.close()
print('TOTAL',sum(R),'/',len(R))
