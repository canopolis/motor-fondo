import os,subprocess,time,pathlib
from playwright.sync_api import sync_playwright
os.makedirs('cap',exist_ok=True); T=os.environ['GH_TOKEN']; foto=os.path.abspath('dog.jpg')
def ver_todo():
  from PIL import ImageGrab,Image; import io,base64,glob
  try: ImageGrab.grab().save('cap/ahora.png')
  except Exception as e: print(e)
  for f in glob.glob('cap/*.png'):
    i=Image.open(f).convert('RGB'); i.thumbnail((1000,800)); o=io.BytesIO(); i.save(o,'JPEG',quality=60); print('IMG',os.path.basename(f),base64.b64encode(o.getvalue()).decode())
def flujo(pg,n,baja):
  pg.on('pageerror',lambda e:print(n,'PAGEERROR',e)); pg.wait_for_function("typeof cutPhoto==='function' && document.getElementById('qrImg').src.length>50")
  pg.set_input_files('#photoInput',foto); pg.wait_for_function("document.getElementById('cutStatus').textContent.includes('Connect the key')"); print(n,'pide llave ok')
  t=time.time(); pg.fill('#engineKey',T); pg.click('#keySave'); pg.wait_for_function('cutBusy',timeout=30000)
  pg.wait_for_function('!cutBusy',timeout=600000); print(n,pg.inner_text('#cutStatus'),round(time.time()-t),'s'); assert 'removed' in pg.inner_text('#cutStatus')
  baja(pg); time.sleep(4)
with sync_playwright() as p:
  if os.environ.get('HTML'):
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1180,'height':900}); pg.goto(pathlib.Path('editor/usaservicedogregistration_card_editor.html').absolute().as_uri())
    def bj(pg):
      with pg.expect_download() as d: pg.click('#dlBtn')
      d.value.save_as('cap/html.png'); print('html',d.value.suggested_filename)
    flujo(pg,'html',bj); pg.screenshot(path='cap/html_pantalla.png'); b.close()
  os.environ['WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS']='--remote-debugging-port=9222'
  def abre():
    x=subprocess.Popen([os.path.abspath('sale/Editor-Tarjetas.exe')])
    for _ in range(60):
      try: return x,p.chromium.connect_over_cdp('http://127.0.0.1:9222')
      except Exception as e: er=e; time.sleep(1)
    print(er); print(subprocess.run('tasklist',capture_output=True,text=True).stdout.count('msedgewebview2'),subprocess.run('netstat -ano | findstr 9222',shell=True,capture_output=True,text=True).stdout); ver_todo()
    raise SystemExit('no abre '+str(x.poll()))
  x,b=abre(); time.sleep(3); pg=b.contexts[0].pages[0]; print(pg.url)
  dl=pathlib.Path.home()/'Downloads'
  def be(pg):
    pg.click('#dlBtn'); time.sleep(6); print('exe descargas',[f.name for f in dl.glob('*')])
  flujo(pg,'exe',be); pg.screenshot(path='cap/exe_pantalla.png')
  pg.fill('#f_animal','REX')
  from PIL import ImageGrab; ImageGrab.grab().save('cap/escritorio.png')
  b.close(); subprocess.run(['taskkill','/IM','Editor-Tarjetas.exe'],env={**os.environ,'MSYS_NO_PATHCONV':'1'}); print('cierra',x.wait(20))
  time.sleep(3); x,b=abre(); time.sleep(4); pg=b.contexts[0].pages[0]
  r=pg.evaluate("[document.getElementById('f_animal').value,photoState,!!photoDataURL,engineKey.length>10,localStorage.getItem(ENGINE_KEY)]"); print('reabre',r); assert r==['REX','done',True,True,None]
  d=open(os.path.expandvars(r'%LOCALAPPDATA%\Editor-Tarjetas\llave.dat'),'rb').read(); print('llave cifrada',T.encode() not in d)
  b.close(); x.kill(); ver_todo()
