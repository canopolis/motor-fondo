import subprocess,time,traceback
from pathlib import Path
from pywinauto import Desktop
from PIL import ImageGrab, Image
esc=Path.home()/'Desktop'; esc.mkdir(exist_ok=True); des=Path.home()/'Downloads'; otra=Path('C:/tarjetas'); otra.mkdir(exist_ok=True)
def pngs(d): return sorted(x.name for x in d.glob('*.png')) if d.exists() else []
pr=subprocess.Popen(['sale/Tarjeta-de-Servicio.exe']); time.sleep(15)
def dlg():
    d=Desktop(backend='win32').window(title='Save card as'); d.wait('ready',20); time.sleep(1.5); return d
def edit(d): return [e for e in d.descendants() if e.class_name()=='Edit'][0]
def save(d):
    for i in range(4):
        x=[b for b in d.descendants() if b.class_name()=='Button' and b.window_text().replace('&','')=='Save']
        if not x: return
        x[0].click_input(); time.sleep(1.2)
        if not d.exists() or any('Confirm' in v.window_text() for v in Desktop(backend='win32').windows()): return
def foto(n): ImageGrab.grab().save(f'prueba/{n}.png')
try:
    w=Desktop(backend='uia').window(title='Tarjeta de Servicio')
    bt=w.child_window(title_re='.*Save PNG.*',control_type='Button'); bt.wait('exists',40)
    def click():
        x=bt.wrapper_object()
        x.iface_scroll_item.ScrollIntoView(); time.sleep(.7); x.click_input()
    click(); d=dlg(); foto('dialogo'); print('1 nombre propuesto:',edit(d).window_text()); d.type_keys('{ESC}'); time.sleep(1.5); foto('cancelado'); print('1 cancelado:',pngs(esc),pngs(des))
    click(); d=dlg(); edit(d).set_edit_text(str(esc/'Zeus de Amber Larnett.png')); save(d); time.sleep(1.5); foto('guardado'); print('2 escritorio:',pngs(esc),'descargas:',pngs(des),Image.open(esc/'Zeus de Amber Larnett.png').size)
    time.sleep(4); click(); d=dlg(); foto('recuerda'); edit(d).set_edit_text('segunda'); save(d); time.sleep(2); print('3 recuerda carpeta:',pngs(esc),pngs(des))
    click(); d=dlg(); edit(d).set_edit_text(str(otra/'x.png')); save(d); time.sleep(2); foto('cuatro'); print('4 otra carpeta:',pngs(otra))
    click(); d=dlg(); edit(d).set_edit_text(str(otra/'x.png')); save(d); time.sleep(2); foto('reemplazar')
    print('5 repetir nombre:',[v.window_text() for v in Desktop(backend='win32').windows() if v.is_visible() and v.window_text()]); print('FIN')
except Exception: traceback.print_exc(); foto('error')
pr.kill()
