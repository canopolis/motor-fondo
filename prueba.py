import os,subprocess,time,json,urllib.request,pathlib,websocket,io,base64
from PIL import ImageGrab
subprocess.Popen([os.path.abspath('sale/Editor-Tarjetas.exe')])
for _ in range(60):
  try: u=json.load(urllib.request.urlopen('http://127.0.0.1:9222/json'))[0]['webSocketDebuggerUrl']; break
  except Exception: time.sleep(1)
time.sleep(4); w=websocket.create_connection(u,suppress_origin=True)
w.send(json.dumps({'id':1,'method':'Runtime.evaluate','params':{'expression':"document.getElementById('dlBtn').click()",'userGesture':True}})); print(w.recv()); time.sleep(8)
for f in (pathlib.Path.home()/'Downloads').glob('*'): print('DESCARGA',f.name,f.stat().st_size)
o=io.BytesIO(); ImageGrab.grab().convert('RGB').save(o,'JPEG',quality=60); print('IMG d.png',base64.b64encode(o.getvalue()).decode())
