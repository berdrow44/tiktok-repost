# coffre.py : musique et cri du createur, CHIFFRES (le depot est public). La cle vient du secret FISH_API_KEY.
# coffre.py fermer <dossier> <coffre> | coffre.py ouvrir <coffre> <dossier>
import hashlib, io, os, sys, zipfile
def cle(sel): return hashlib.scrypt(os.environ['FISH_API_KEY'].strip().encode(), salt=b'supplices' + sel, n=2 ** 14, r=8, p=1, dklen=32)
def flux(k, b): f = hashlib.shake_256(k).digest(len(b)); return (int.from_bytes(b, 'big') ^ int.from_bytes(f, 'big')).to_bytes(len(b), 'big')
def fermer(d, o):
    m = io.BytesIO(); z = zipfile.ZipFile(m, 'w')
    for f in sorted(os.listdir(d)): z.write(os.path.join(d, f), f)
    z.close(); b = m.getvalue(); sel = os.urandom(16); open(o, 'wb').write(sel + hashlib.sha256(b).digest() + flux(cle(sel), b))
def ouvrir(o, d):
    b = open(o, 'rb').read(); x = flux(cle(b[:16]), b[48:])
    if hashlib.sha256(x).digest() != b[16:48]: sys.exit('::error::coffre : la cle ne correspond pas')
    os.makedirs(d, exist_ok=True); zipfile.ZipFile(io.BytesIO(x)).extractall(d)
if __name__ == '__main__': {'fermer': fermer, 'ouvrir': ouvrir}[sys.argv[1]](*sys.argv[2:4])
