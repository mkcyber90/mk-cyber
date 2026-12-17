"""Refresh the data inside the encrypted Mk Cyber site, keeping its files (PDFs, Excel).

Usage: MK_PASSWORD='...' python3 update.py new_data.json
- Reads the encrypted vault from index.html, decrypts it with MK_PASSWORD,
  replaces payload["data"] with new_data.json (keeping "extraFiles" and "docs" if missing),
  re-encrypts with a fresh salt/iv, and rebuilds index.html from template.html.
- new_data.json must NEVER be committed (it holds private data in plain text).
"""
import base64, json, os, re, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

HERE = os.path.dirname(os.path.abspath(__file__))
PW = os.environ["MK_PASSWORD"].encode("utf-8")
ITER = 310000


def kdf(salt):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(PW)


html_now = open(os.path.join(HERE, "index.html"), encoding="utf-8").read()
m = re.search(r"const VAULT = (\{.*?\});\n", html_now)
vault = json.loads(m.group(1))
salt, iv = base64.b64decode(vault["salt"]), base64.b64decode(vault["iv"])
payload = json.loads(AESGCM(kdf(salt)).decrypt(iv, base64.b64decode(vault["ct"]), None))

new = json.load(open(sys.argv[1], encoding="utf-8"))
old = payload["data"]
for k in ("docs", "extraFiles", "company", "links", "legal"):
    if k not in new and k in old:
        new[k] = old[k]
payload["data"] = new

salt, iv = os.urandom(16), os.urandom(12)
ct = AESGCM(kdf(salt)).encrypt(iv, json.dumps(payload, ensure_ascii=False).encode("utf-8"), None)
vault = {"iter": ITER, "salt": base64.b64encode(salt).decode(), "iv": base64.b64encode(iv).decode(),
         "ct": base64.b64encode(ct).decode()}
icon = re.search(r'<link rel="apple-touch-icon" href="([^"]+)">', html_now).group(1)
tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
out = tpl.replace("__ICON__", icon).replace("__VAULT__", json.dumps(vault))
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(out)
print("updated index.html; data date:", new.get("updated"))
