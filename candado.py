# Cifrado de extremo a extremo: cada foto usa claves nuevas (ECDH P-256 + HKDF + AES-GCM) que mueren al terminar.
# La clave privada vive solo en la maquina temporal de GitHub; en el repo solo se ven claves publicas y datos cifrados.
import base64, os, re, sys
import requests
from cryptography.hazmat.primitives import hashes, serialization as s
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

JOB, PUB = os.environ["JOB"], os.environ["PUB"]
if not re.fullmatch(r"[a-z0-9]{8,40}", JOB) or not re.fullmatch(r"[A-Za-z0-9+/=]{80,100}", PUB): sys.exit("datos invalidos")
API = f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/git/"
ARCH = os.path.join(os.environ["RUNNER_TEMP"], "clave")
R = requests.Session()
R.headers.update({"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Accept": "application/vnd.github+json"})

def _aes(info):
    priv = s.load_der_private_key(open(ARCH, "rb").read(), None)
    otra = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), base64.b64decode(PUB))
    return AESGCM(HKDF(hashes.SHA256(), 32, JOB.encode(), info).derive(priv.exchange(ec.ECDH(), otra)))

def cerrar(d, info):
    iv = os.urandom(12); return iv + _aes(info).encrypt(iv, d, None)

def abrir(d, info):
    return _aes(info).decrypt(d[:12], d[12:], None)

def publicar(pre, d):
    r = R.post(API + "blobs", json={"content": base64.b64encode(d).decode(), "encoding": "base64"}, timeout=300); r.raise_for_status()
    r = R.post(API + "refs", json={"ref": f"refs/tags/{pre}{JOB}", "sha": r.json()["sha"]}, timeout=60); r.raise_for_status()

def leer(pre):
    r = R.get(API + f"ref/tags/{pre}{JOB}", timeout=60)
    if r.status_code != 200: return None
    r = R.get(API + "blobs/" + r.json()["object"]["sha"], timeout=300); r.raise_for_status()
    return base64.b64decode(r.json()["content"])

def borrar(pre):
    R.delete(API + f"refs/tags/{pre}{JOB}", timeout=60)

if __name__ == "__main__":
    k = ec.generate_private_key(ec.SECP256R1())
    with open(os.open(ARCH, os.O_CREAT | os.O_WRONLY, 0o600), "wb") as f:
        f.write(k.private_bytes(s.Encoding.DER, s.PrivateFormat.PKCS8, s.NoEncryption()))
    publicar("k-", k.public_key().public_bytes(s.Encoding.X962, s.PublicFormat.UncompressedPoint))
