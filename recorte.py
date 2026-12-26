# Quita el fondo con BiRefNet completo (el mismo motor de canopolis.info).
# La foto llega y vuelve cifrada; aqui no se guarda ni se imprime nada de ella.
import base64, io, json, os, re, sys, time
import cv2, numpy as np, onnxruntime as ort
from PIL import Image

def mascara(rgb, modelo):
    h, w = rgb.shape[:2]
    so = ort.SessionOptions(); so.enable_cpu_mem_arena = False; so.enable_mem_pattern = False
    s = ort.InferenceSession(modelo, so, providers=["CPUExecutionProvider"])
    x = np.asarray(Image.fromarray(rgb).resize((1024, 1024), Image.LANCZOS), np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    m = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]
    m = 1 / (1 + np.exp(-m))
    a = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS))
    return np.where(a < 13, 0, np.where(a > 246, 255, a)).astype(np.uint8)

def limpiar_borde(rgb, a):
    # quita del pelo y los bordes el color del fondo viejo
    f = rgb.astype(np.float32); al = a.astype(np.float32)[..., None] / 255; F = f
    k0 = max(9, int(max(rgb.shape[:2]) * .03))
    for k in (k0, max(3, k0 // 12)):
        b = lambda i: cv2.blur(i, (k, k))
        ba = b(al[..., 0])[..., None]
        bF = b(F * al) / (ba + 1e-5); bB = b(f * (1 - al)) / (1 - ba + 1e-5)
        F = np.clip(bF + al * (f - al * bF - (1 - al) * bB), 0, 255)
    parcial = (al > 0) & (al < 1)
    return np.where(parcial, F, f).astype(np.uint8)

def procesar(datos, modelo="m.onnx"):
    rgb = np.asarray(Image.open(io.BytesIO(datos)).convert("RGB"))
    a = mascara(rgb, modelo); c = limpiar_borde(rgb, a)
    o = io.BytesIO(); Image.fromarray(c).save(o, "JPEG", quality=95, subsampling=0)
    p = io.BytesIO(); Image.fromarray(a).save(p, "PNG")
    return o.getvalue(), p.getvalue()

if __name__ == "__main__":
    import candado as k
    t0 = time.time(); ref = None
    while not ref:
        if time.time() - t0 > 240: k.borrar("k-"); sys.exit("no llego la foto")
        ref = k.leer("f-")
        if not ref: time.sleep(2)
    k.borrar("k-"); k.borrar("f-")
    color, masc = procesar(k.abrir(ref, b"foto"))
    j = json.dumps({"color": base64.b64encode(color).decode(), "masc": base64.b64encode(masc).decode()})
    k.publicar("r-", k.cerrar(j.encode(), b"recorte"))
    print("listo")
