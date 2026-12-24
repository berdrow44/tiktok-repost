"""m3d.py : colle un monstre 3D (monstre3d/rendus/<nom>/*.webp, transparent) dans un décor dessiné à plat.
import m3d ; s = m3d.image("pale", "vitre", e * 15, 1330, (.6, .65, .8)) ; img.paste(s, (x, y), s)      (15 images par seconde)
m3d.coller(img, s, x, bas) : pose le monstre, x = milieu, bas = pieds."""
import glob, os
import numpy as np
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "monstre3d", "rendus"); _C, _L = {}, {}
def prets(): return sorted(d for d in os.listdir(R) if glob.glob(f"{R}/{d}/*.webp"))
def liste(nom, plan):
    if (nom, plan) not in _L: _L[nom, plan] = sorted(glob.glob(f"{R}/{nom}/{plan}_*.webp")); assert _L[nom, plan], f"pas d'image 3D {nom}/{plan} ; monstres prêts : {prets()}"
    return _L[nom, plan]
def nombre(nom, plan): return len(liste(nom, plan))
def image(nom, plan, i, h, col=None):
    """image i du plan (bloquée sur la dernière), hauteur h en pixels ; col = teinte multipliée (nuit : (.5, .55, .75))"""
    L = liste(nom, plan); k = (nom, plan, max(0, min(len(L) - 1, int(i))), int(h), col)
    if k not in _C:
        im = Image.open(L[k[2]]).convert("RGBA"); im = im.resize((int(im.width * h / im.height), int(h)), Image.LANCZOS)
        if col: r = np.asarray(im).astype(np.float32); r[..., :3] *= np.array(col); im = Image.fromarray(np.clip(r, 0, 255).astype(np.uint8), "RGBA")
        if len(_C) > 40: _C.clear()
        _C[k] = im
    return _C[k]
def coller(img, s, x, bas): img.paste(s, (int(x - s.width / 2), int(bas - s.height)), s)
