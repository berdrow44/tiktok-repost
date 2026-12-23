"""fps3d : la première personne en VRAIE 3D (demande du créateur, 23 déc. 2026 : « plus immersif, plus nerveux, des vrais mouvements »).
Un couloir texturé en perspective (mètres ; toi à hauteur d'yeux y = 0), des créatures posées dedans, une caméra qui marche, court,
se retourne, tombe. Utilisation : image = vue(Cam(...), sprites=[(sprite, x, z, hauteur_m)], taches=[...])."""
import os, sys, math
from dataclasses import dataclass
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "dessins"))
from max2d import *
from langue import L as TL
import max2d as M
from max_scp049 import beton

LARG, SOL, PLAF = 1.7, -1.6, 1.5      # demi-largeur, sol, plafond
RW, RH = 720, 1280                    # calcul, puis agrandi en 1080 x 1920
BROUILLARD = np.array((9, 12, 13), np.float32)
_TX = {}
PPM = 256                             # pixels de texture par mètre


def textures():
    if _TX: return _TX
    r = np.random.default_rng(5)
    c = Cv(1024, 800); beton(c, 0, 0, 1024, 800, (112, 116, 106), 106, 256, 267)
    c.r((0, 560, 1024, 610), (150, 44, 34)); c.r((0, 700, 1024, 800), (52, 54, 50)); c.r((0, 90, 1024, 120), (96, 82, 66)); c.l([(0, 94), (1024, 94)], 4, (168, 150, 120))
    for x in range(100, 1024, 256): c.r((x, 80, x + 26, 132), (58, 52, 46))
    for _ in range(26): x, y = r.uniform(20, 1000), r.uniform(100, 500); c.l([(x, y), (x + r.uniform(-8, 8), y + r.uniform(50, 260))], r.uniform(3, 12), (70, 44, 30, int(r.uniform(40, 110))))
    c.rr((360, 250, 660, 370), 8, (220, 182, 44)); c.d.text((1020, 620), TL("SECTEUR 106"), font=police(66), fill=(30, 24, 18), anchor="mm"); c.noise(5, 7); _TX["mur"] = np.asarray(c.out())
    c = Cv(1024, 1024)
    for i in range(4):
        for j in range(4):
            k = jit((86, 82, 72), r, 12); c.r((i * 256, j * 256, i * 256 + 256, j * 256 + 256), (30, 28, 26)); c.r((i * 256 + 5, j * 256 + 5, i * 256 + 251, j * 256 + 251), k)
            for _ in range(70): x, y = r.uniform(10, 246), r.uniform(10, 246); q = r.uniform(1, 9); c.e((i * 256 + x - q, j * 256 + y - q, i * 256 + x + q, j * 256 + y + q), mix(k, (0, 0, 0), r.uniform(.1, .45)))
    c.noise(6, 8); _TX["sol"] = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (58, 62, 60))
    for x in range(0, 1024, 128): c.l([(x, 0), (x, 1024)], 6, (30, 32, 32))
    c.r((0, 380, 1024, 440), (86, 74, 60)); c.r((362, 720, 662, 900), (250, 248, 226)); c.noise(5, 9); _TX["plaf"] = np.asarray(c.out())
    c = Cv(870, 800); beton(c, 0, 0, 870, 800, (92, 94, 88), 12, 300, 300); c.rr((215, 90, 655, 800), 20, (96, 86, 72)); c.rr((240, 115, 630, 800), 12, (128, 112, 92))
    c.e((360, 330, 510, 480), None, (50, 44, 38), 18); c.l([(370, 405), (500, 405)], 14, (50, 44, 38)); c.l([(435, 340), (435, 470)], 14, (50, 44, 38)); c.r((300, 560, 570, 630), (220, 182, 44)); c.d.text((870, 1190), TL("SORTIE"), font=police(80), fill=(30, 20, 14), anchor="mm")
    c.noise(5, 3); _TX["fond"] = np.asarray(c.out())
    y, x = np.mgrid[0:256, 0:256]; g = np.random.default_rng(2)
    _TX["bruit"] = np.asarray(Image.fromarray(g.integers(0, 255, (16, 16), np.uint8)).resize((256, 256), Image.BICUBIC)).astype(np.float32) / 255 - .5
    return _TX


@dataclass
class Cam:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    lacet: float = 0.0      # radians, positif = à droite
    tangage: float = 0.0    # radians, positif = vers le haut
    roulis: float = 0.0     # degrés
    champ: float = 74.0     # champ horizontal en degrés (plus grand = sensation de vitesse)
    lampe: float = 1.0
    fond: float = 30.0      # distance du mur du fond


def marche(cam, t, v=1.0, peur=0.0):
    """balancement de la tête : v = 0 immobile, 1 marche, 2.2 course ; peur = tremblement"""
    f = 5.6 + 3.2 * v; k = min(v, 2.2)
    cam.y += .055 * k * (abs(math.sin(t * f)) - .5) + .008 * math.sin(t * 2.4)
    cam.x += .045 * k * math.sin(t * f * .5)
    cam.roulis += 1.5 * k * math.sin(t * f * .5) + peur * 1.2 * math.sin(t * 17.3)
    cam.tangage += .016 * k * math.sin(t * f * 2) + .008 * math.sin(t * 1.7) + peur * .010 * math.sin(t * 23.0)
    cam.lacet += .020 * math.sin(t * 1.3) + .012 * k * math.sin(t * 3.1) + peur * .012 * math.sin(t * 29.0)
    return cam


def _lampes(z, t):
    """néons tous les 4 m, certains clignotent"""
    i = np.floor((z + 2) / 4.0); d = z - i * 4.0
    on = np.where((i % 3 == 1) & (math.sin(t * 27) * math.sin(t * 5.3) > .2), .12, 1.0)
    return np.exp(-(d / 1.3) ** 2) * on


def _rend(c, t, taches, w, h):
    T = textures()
    f = (w / 2) / math.tan(math.radians(c.champ) / 2)
    xs = (np.arange(w, dtype=np.float32) + .5 - w / 2) / f
    ys = -(np.arange(h, dtype=np.float32) + .5 - h / 2) / f + math.tan(c.tangage)
    X, Y = np.meshgrid(xs, ys)
    ca, sa = math.cos(c.lacet), math.sin(c.lacet)
    dx, dz, dy = X * ca + sa, -X * sa + ca, Y
    with np.errstate(divide="ignore", invalid="ignore"):
        tm = np.full(X.shape, 1e9, np.float32); quoi = np.zeros(X.shape, np.int8)
        for n, dist in ((1, np.where(dx < 0, (-LARG - c.x) / dx, (LARG - c.x) / dx)), (2, np.where(dy < 0, (SOL - c.y) / dy, 1e9)),
                        (3, np.where(dy > 0, (PLAF - c.y) / dy, 1e9)), (4, np.where(dz > 0, (c.fond - c.z) / dz, 1e9)), (5, np.where(dz < 0, (-6 - c.z) / dz, 1e9))):
            ok = (dist > 0) & (dist < tm); tm = np.where(ok, dist, tm); quoi[ok] = n
    px, py, pz = c.x + dx * tm, c.y + dy * tm, c.z + dz * tm
    col = np.zeros(X.shape + (3,), np.float32)
    def pose(masque, nom, u, v):
        tx = T[nom]; th, tw = tx.shape[:2]
        col[masque] = tx[(v[masque] * PPM).astype(np.int64) % th, (u[masque] * PPM).astype(np.int64) % tw]
    pose(quoi == 1, "mur", np.where(px < 0, pz, -pz), PLAF - py)
    pose(quoi == 2, "sol", px + LARG, pz)
    pose(quoi == 3, "plaf", px + LARG, pz)
    pose((quoi == 4) | (quoi == 5), "fond", px + LARG, PLAF - py)
    for surf, a, b, ra, rb, force in taches:           # taches noires : surf "g" "d" "sol" "fond", (a, b) = centre, (ra, rb) = rayons en mètres
        if force <= 0 or ra <= .02: continue
        if surf in ("g", "d"): m, u, v = (quoi == 1) & ((px < 0) if surf == "g" else (px > 0)), pz, py
        elif surf == "sol": m, u, v = quoi == 2, px, pz
        else: m, u, v = quoi == 4, px, py
        q = np.sqrt(((u - a) / ra) ** 2 + ((v - b) / rb) ** 2)
        bord = q + .55 * T["bruit"][(v * 90 + t * 9).astype(np.int64) % 256, (u * 90).astype(np.int64) % 256]
        dedans = m & (bord < 1); liser = m & (bord >= 1) & (bord < 1.16)
        col[dedans] = (9, 5, 4); col[liser] *= (.45, .34, .26)
    prof = tm
    ang = np.sqrt((X - .02 * math.sin(t * 2.1)) ** 2 + (Y - math.tan(c.tangage) + .06) ** 2)
    torche = c.lampe * np.exp(-(ang / .34) ** 2) * np.exp(-prof / 9.0) * 1.35
    amb = .25 + .74 * _lampes(pz, t) * np.where(quoi == 2, .7, 1.0)
    l = (amb[..., None] * np.array((.86, .96, .94), np.float32) + torche[..., None] * np.array((1.0, .90, .70), np.float32))
    col *= l
    neon = (quoi == 3) & (np.abs(px) < .6) & (np.abs(((pz + 2) % 4.0) - 2.0) > 1.55)
    col[neon] = np.array((235, 244, 224), np.float32) * np.clip(_lampes(pz, t)[neon], .15, 1)[:, None] * 1.3
    br = np.exp(-prof / 15.0)[..., None]
    col = col * br + BROUILLARD * (1 - br)
    return np.clip(col, 0, 255).astype(np.uint8), f


def _colle(fr, c, f, t, sprites):
    w, h = fr.size; ca, sa = math.cos(c.lacet), math.sin(c.lacet)
    liste = []
    for sp, x, z, hm, *o in sprites:
        rx, rz = x - c.x, z - c.z
        zc = rx * sa + rz * ca; xc = rx * ca - rz * sa
        if zc > .12: liste.append((zc, xc, sp, x, z, hm, o[0] if o else {}))
    for zc, xc, sp, x, z, hm, o in sorted(liste, key=lambda s: -s[0]):
        pieds = o.get("sol", SOL) - c.y
        k = f * hm / zc / sp.info["hauteur"]
        sw, sh = max(1, int(sp.width * k)), max(1, int(sp.height * k))
        if sw > 5000 or sh > 7000: continue
        sx = w / 2 + f * xc / zc - sp.info["axe"] * k
        sy = h / 2 - f * (pieds / zc - math.tan(c.tangage)) - sp.info["pieds"] * k
        x0, y0 = max(0, int(-sx)), max(0, int(-sy)); x1, y1 = min(sw, int(w - sx) + 1), min(sh, int(h - sy) + 1)
        if x1 <= x0 or y1 <= y0: continue
        im = sp.resize((x1 - x0, y1 - y0), Image.BILINEAR, box=(x0 / k, y0 / k, x1 / k, y1 / k))
        a = np.asarray(im).astype(np.float32)
        ex = (sx + (x0 + x1) / 2 - w / 2) / f
        lum = .32 + .68 * float(_lampes(np.array(z), t)) + c.lampe * math.exp(-(ex / .40) ** 2) * math.exp(-zc / 9.0) * .9
        br = math.exp(-zc / 15.0)
        rgb = np.clip(a[..., :3] * min(1.25, lum) * br + BROUILLARD * (1 - br), 0, 255)
        out = Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA")
        if o.get("coupe") is not None:                  # la créature s'enfonce dans le sol : on cache ce qui est dessous
            yc = int(h / 2 - f * ((SOL - c.y) / zc - math.tan(c.tangage)) - (sy + y0))
            if yc < out.height: out.paste((0, 0, 0, 0), (0, max(0, yc), out.width, out.height))
        fr.paste(out, (int(sx + x0), int(sy + y0)), out)


def vue(c, t, sprites=(), taches=(), flou_lacet=0.0, flou_avant=0.0):
    """flou_lacet : radians balayés pendant l'image (coup de tête) ; flou_avant : mètres parcourus pendant l'image (sprint)"""
    def une(dl=0.0, dz=0.0, w=RW, h=RH):
        cc = Cam(**{**c.__dict__, "lacet": c.lacet + dl, "z": c.z + dz})
        a, f = _rend(cc, t, taches, w, h); fr = Image.fromarray(a); _colle(fr, cc, f, t, sprites); return fr
    if abs(flou_lacet) > .025:
        n = 4; acc = sum(np.asarray(une(flou_lacet * (i / (n - 1) - .5), 0, 432, 768), np.float32) for i in range(n)) / n
        fr = Image.fromarray(acc.astype(np.uint8))
    elif flou_avant > .05:
        acc = sum(np.asarray(une(0, -flou_avant * i / 2, 504, 896), np.float32) for i in range(3)) / 3
        fr = Image.fromarray(acc.astype(np.uint8))
    else:
        fr = une()
    fr = fr.resize((W, H), Image.BICUBIC)
    if c.roulis:
        k = 1 + abs(math.sin(math.radians(c.roulis))) * 1.85
        fr = fr.rotate(c.roulis, Image.BICUBIC)
        fr = fr.resize((W, H), Image.BICUBIC, box=(W / 2 - W / 2 / k, H / 2 - H / 2 / k, W / 2 + W / 2 / k, H / 2 + H / 2 / k))
    return fr


_SP = {}
def sprite(cle, dessin, hauteur_px=1400, pieds_y=1650):
    """détoure un personnage dessiné par dessin(img) (rendu sur noir puis sur blanc), mis en cache"""
    if cle not in _SP:
        g = dict(M.LIGHT); now = M.NOW
        lumiere(d=(-.3, -.8), rim=(214, 232, 226), sh=(10, 12, 18), ks=.70, kr=.46, cast=0, co=(10, 18))
        a = Image.new("RGB", (W, H), (0, 0, 0)); b = Image.new("RGB", (W, H), (255, 255, 255))
        dessin(a); dessin(b)
        M.LIGHT.clear(); M.LIGHT.update(g)
        a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
        al = np.clip(1 - (b - a).mean(2) / 255, 0, 1)
        rgb = np.clip(a / np.maximum(al, .02)[..., None], 0, 255)
        im = Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA")
        bb = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
        sp = im.crop(bb); sp.info.update(hauteur=hauteur_px, axe=540 - bb[0], pieds=pieds_y - bb[1]); _SP[cle] = sp
    return _SP[cle]
