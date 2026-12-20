"""Fausse interface (HUD) des Shorts Légendes illustrés : caméra de surveillance, chrono, alarme.
Textes réglables par plan (ou via "hud_defaut" de l'épisode) : "compteur_label", "cam"."""
import math
from PIL import Image, ImageDraw, ImageOps
import horreur_auto as HA

E = HA.E
W, H = HA.W, HA.H
ROUGE, JAUNE = (200, 20, 30), E.JAUNE
_SCAN = None


def scale(im, k):
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))))


def hud(fr, s, t, e):
    global _SCAN
    kind = s.get("hud")
    if not kind:
        return fr
    if kind == "camera":
        g = ImageOps.colorize(fr.convert("L"), (4, 14, 8), (175, 225, 185)).convert("RGBA")
        if _SCAN is None:
            _SCAN = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d_ = ImageDraw.Draw(_SCAN)
            for y in range(0, H, 6):
                d_.line([0, y, W, y], fill=(0, 0, 0, 70), width=2)
        g.alpha_composite(_SCAN)
        d_ = ImageDraw.Draw(g)
        d_.rectangle([40, 40, W - 40, H - 40], outline=(220, 220, 220, 160), width=4)
        if int(t * 2) % 2 == 0:
            d_.ellipse([80, 110, 120, 150], fill=(230, 30, 30, 255))
        g.alpha_composite(E.texte_img("REC", 50, fill=(240, 240, 240), stroke=4), (135, 100))
        g.alpha_composite(E.texte_img(s.get("cam", "CAM-04"), 44, fill=(240, 240, 240), stroke=4), (80, 175))
        g.alpha_composite(E.texte_img(f"03:{20 + int(t) // 60:02d}:{int(t) % 60:02d}", 50, fill=(240, 240, 240), stroke=4), (W - 330, 100))
        return g
    if kind == "compteur":
        lab = E.texte_img(s.get("compteur_label", "SANS CLIGNER"), 58, fill=(255, 255, 255), stroke=8)
        fr.alpha_composite(lab, (W // 2 - lab.width // 2, 150))
        k = E.ease_back(min(1, e / .3))
        c = s.get("compteur", "")
        num = scale(E.texte_img(c, 190, fill=ROUGE if s.get("compteur_rouge", c >= "00:30") else JAUNE, stroke=14), max(.05, k))
        fr.alpha_composite(num, (W // 2 - num.width // 2, 230))
        return fr
    if kind == "alarme":
        fr = fr.copy()
        fr.alpha_composite(Image.new("RGBA", (W, H), (200, 0, 0, int(70 + 60 * abs(math.sin(t * 5))))))
        return fr
    return fr
