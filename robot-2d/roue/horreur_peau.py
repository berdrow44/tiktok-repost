"""horreur_peau : casse l'aspect « dessin animé » des SCP (demande du créateur, 23 déc. 2026) : volume sombre sur les bords, peau sale et
marbrée, veines, lumière dure venue d'en haut, reflets humides, couleurs éteintes. horreur(calque RGBA, graine) -> calque RGBA."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
_B = {}


def _bruit(cote, graine):
    k = (cote, graine)
    if k not in _B:
        r = np.random.default_rng(graine)
        _B[k] = np.asarray(Image.fromarray(r.integers(0, 256, (cote, cote), np.uint8)).resize((1024, 1024), Image.BICUBIC), np.float32) / 255 - .5
    return _B[k]


def _veines(graine):
    k = ("v", graine)
    if k not in _B:
        r = np.random.default_rng(graine + 7); im = Image.new("L", (1024, 1024), 0); d = ImageDraw.Draw(im)
        for _ in range(90):
            p = [(r.uniform(0, 1024), r.uniform(0, 1024))]; a = r.uniform(0, 6.28)
            for i in range(int(r.integers(6, 16))):
                a += r.uniform(-.8, .8); p.append((p[-1][0] + math.cos(a) * 17, p[-1][1] + math.sin(a) * 17))
                d.line(p[-2:], fill=int(230 - i * 11), width=max(1, 5 - i // 3))
        _B[k] = np.asarray(im.filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255
    return _B[k]


def horreur(ims, graine=0, veines=1.0, force=1.0):
    bb = ims.getbbox()
    if not bb or bb[2] - bb[0] < 24 or bb[3] - bb[1] < 24: return ims
    c = ims.crop(bb); w, h = c.size
    a = np.asarray(c, np.float32); al = a[..., 3]; rgb = a[..., :3].copy()
    q = max(w, h) / 1100                                             # échelle du personnage
    def tuile(t):                                                    # la texture suit la taille du personnage
        ys = (np.arange(h) / q).astype(int) % 1024; xs = (np.arange(w) / q).astype(int) % 1024
        return t[ys][:, xs]
    dedans = Image.fromarray(al.astype(np.uint8))
    p = 6
    flou = np.asarray(dedans.resize((max(1, w // p), max(1, h // p)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(max(1.0, 26 * q / p))).resize((w, h), Image.BILINEAR), np.float32) / 255
    lum = rgb.mean(2)
    garde = np.clip((lum - 205) / 40, 0, 1)                          # yeux et dents restent clairs
    volume = .13 + .87 * np.clip((flou - .42) * 1.7, 0, 1) ** 1.2          # bords plongés dans l'ombre
    haut = 1.14 - .62 * np.linspace(0, 1, h, dtype=np.float32)[:, None]
    cote = 1.12 - .34 * np.linspace(0, 1, w, dtype=np.float32)[None, :]
    peau = 1 + tuile(_bruit(36, 3 + graine)) * .45 + tuile(_bruit(170, 5 + graine)) * .26
    taches = np.clip((tuile(_bruit(20, 11 + graine)) - .08) * 3.0, 0, 1)
    k = volume * haut * cote * peau
    rgb *= (1 + (k - 1) * force * (1 - .8 * garde))[..., None]
    rgb *= 1 - (taches * .5 * force * (1 - garde))[..., None] * np.array((.55, .85, .90), np.float32)
    v = tuile(_veines(graine % 5)) * veines * force * (1 - garde) * .75
    rgb = rgb * (1 - v[..., None]) + np.array((58, 14, 20), np.float32) * v[..., None]
    reflet = np.clip((tuile(_bruit(90, 17 + graine)) - .22) * 4, 0, 1) * np.clip((flou - .45) * 2, 0, 1) * np.clip(1.1 - np.linspace(0, 1.6, h)[:, None], 0, 1)
    rgb += (reflet * 42 * force)[..., None]
    g = rgb.mean(2)[..., None]; rgb = g + (rgb - g) * .72            # couleurs éteintes
    rgb = (rgb - 96) * 1.16 + 92                                     # contraste
    out = ims.copy()
    out.paste(Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8), "RGBA"), bb[:2])
    return out
