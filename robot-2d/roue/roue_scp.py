"""roue_scp : la roue des Shorts SCP avec les VRAIS dessins « qualité max » (demande du créateur, 23 déc. 2026).
Chaque part montre le buste du SCP, tête vers l'extérieur, avec son numéro. Pour un nouveau SCP : ajouter son entrée dans MODELES."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "dessins"))
from max2d import police, lumiere, horloge, lueur
from max_roue_scp096 import scp096
from max_scp173_loup_garou import statue
from max_scp049 import medecin
from max_scp106_loup_garou import vieux

from scp_catalogue import CATALOGUE
W, H, B = 1080, 1920, 900           # B : côté du buste carré découpé
# cle -> (couleur de la part, dessin du personnage en très grand, tête vers (540, 700))
MODELES = {
    "scp096": ((150, 40, 40), lambda im: scp096(im, 540, 700 + .895 * 2300, 2300, jaw=.45, aL=(34, 20), aR=(34, 20))),
    "scp173": ((168, 122, 40), lambda im: statue(im, 540, 700 + .871 * 1750, 1750, yeux=.8)),
    "scp049": ((34, 104, 112), lambda im: medecin(im, 540, 2150, 1800, face=1, yeux=.9)),
    "scp106": ((70, 108, 60), lambda im: vieux(im, 540, 700 + .845 * 2100, 2100, rire=.8, yeux=.9, aL=(20, 14), aR=(20, 14))),
}


MODELES.update(CATALOGUE)


def inscrire(toutes):
    """ajoute les SCP du catalogue au moteur (nom affiché et dit) ; l'icône empruntée est recouverte par le vrai dessin"""
    for k in MODELES:
        if k not in toutes:
            nom = "SCP-" + k[3:]
            toutes[k] = (nom, "#%02x%02x%02x" % tuple(int(v * .5) for v in MODELES[k][0]), toutes["scp096"][2], "", nom)


def buste(cle):
    """image carrée B x B : le SCP sur sa couleur, halo derrière la tête"""
    col, dessin = MODELES[cle]
    im = Image.new("RGB", (W, H), tuple(int(v * .22) for v in col))
    lueur(im, 540, 700, 520, tuple(min(255, int(v * 1.25)) for v in col), .7)
    horloge(0.0)
    lumiere(d=(-.4, -.8), rim=(255, 236, 200), sh=(14, 10, 20), ks=.66, kr=.55, cast=.25, co=(12, 14))
    dessin(im)
    lumiere()
    return im.crop((540 - B // 2, 700 - int(B * .40), 540 + B // 2, 700 + int(B * .60)))


def roue(cles, taille):
    S, n = taille * 2, len(cles)
    R, c, seg = S // 2 - 20, S // 2, 360 / n
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for i, cle in enumerate(cles):
        col = MODELES[cle][0]
        part = Image.new("RGBA", (S, S), tuple(int(v * .22) for v in col) + (255,))
        k = int(R * min(1.04, 1.04 * seg / 90))
        b = buste(cle).resize((k, k), Image.LANCZOS)
        fm = Image.new("L", (k, k), 0); ImageDraw.Draw(fm).rectangle([int(k * .10), 0, int(k * .90), k], fill=255)
        part.paste(b, (c - k // 2, c - R + int(R * .02)), fm.filter(ImageFilter.GaussianBlur(k * .05)))
        m = Image.new("L", (S, S), 0)
        ImageDraw.Draw(m).pieslice([c - R, c - R, c + R, c + R], -90 - seg / 2, -90 + seg / 2, fill=255)
        d = ImageDraw.Draw(part)
        d.text((c, c - int(R * .30)), cle[3:], font=police(int(S * .058)), fill=(255, 224, 40), anchor="mm", stroke_width=int(S * .008), stroke_fill=(10, 6, 6))
        rot = -i * seg                       # sens horaire : la part i va à sa place, tête vers l'extérieur
        im.paste(part.rotate(rot, Image.BICUBIC), (0, 0), m.rotate(rot, Image.BICUBIC))
    d = ImageDraw.Draw(im)
    for i in range(n):
        a = math.radians(-90 - seg / 2 + i * seg)
        d.line([(c, c), (c + R * math.cos(a), c + R * math.sin(a))], fill=(255, 214, 10), width=int(S * .011))
    d.ellipse([c - R, c - R, c + R, c + R], outline=(255, 214, 10), width=int(S * .024))
    d.ellipse([c - R - 12, c - R - 12, c + R + 12, c + R + 12], outline=(60, 36, 6), width=12)
    for i in range(n * 6):                   # ampoules
        a = math.radians(-90 + (i + .5) * 360 / (n * 6))
        x, y, q = c + (R - 2) * math.cos(a), c + (R - 2) * math.sin(a), S * .009
        d.ellipse([x - q, y - q, x + q, y + q], fill=(255, 252, 224), outline=(120, 80, 10), width=2)
    return im.resize((taille, taille), Image.LANCZOS)
