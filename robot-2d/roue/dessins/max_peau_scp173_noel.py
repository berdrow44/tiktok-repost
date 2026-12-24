# « Et si tu te réveillais dans la peau de… » SCP-173, le soir de Noël. 100 % première personne : la statue, c'est toi.
# Une seule idée : tu ne bouges que quand personne ne te regarde. Démembrements de poupée (boîtier en plastique, ressort),
# encre noire à peine, jamais d'organe ni de liquide rouge. Porte blindée en vrais morceaux 3D.
import importlib.util, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from fps_outils import *
import fps_foret as FF
from langue import L as TL
Cam, marche = F.Cam, F.marche

BETON = (190, 176, 150)
ENCRE = (20, 16, 30)
GH = 1000


# ================= le couloir de la Fondation, décoré pour Noël =================
def _couloir():
    s = importlib.util.spec_from_file_location("fps3d_noel", os.path.join(os.path.dirname(ICI), "fps3d.py")); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; s.loader.exec_module(m)
    r = np.random.default_rng(7)
    c = Cv(1024, 800); c.r((0, 0, 1024, 800), (150, 166, 160))
    for x in range(0, 1024, 256):
        for y in range(0, 800, 267): c.r((x + 4, y + 4, x + 252, y + 263), jit((170, 184, 176), r, 9))
    c.r((0, 540, 1024, 600), (44, 122, 80)); c.r((0, 720, 1024, 800), (62, 68, 68))
    g = [(x, 110 + 62 * abs(math.sin(x / 1024 * math.pi * 4))) for x in range(0, 1025, 16)]
    c.l(g, 44, (30, 84, 48)); c.l(g, 20, (52, 124, 66))
    for i, x in enumerate(range(24, 1024, 85)):
        y = 122 + 62 * abs(math.sin(x / 1024 * math.pi * 4)); k = ((255, 206, 70), (230, 70, 60), (80, 190, 255), (120, 230, 120))[i % 4]
        c.e((x - 30, y - 12, x + 30, y + 64), (*k, 60)); c.e((x - 13, y + 4, x + 13, y + 40), k); c.e((x - 7, y + 9, x + 1, y + 20), (255, 252, 230))
    c.rr((380, 290, 660, 400), 10, (232, 196, 60)); c.d.text((1040, 690), "SCP-173", font=police(72), fill=(30, 26, 20), anchor="mm"); c.noise(5, 7); m._TX["mur"] = np.asarray(c.out())
    c = Cv(1024, 1024)
    for i in range(4):
        for j in range(4):
            k = jit((104, 100, 94), r, 10); c.r((i * 256, j * 256, i * 256 + 256, j * 256 + 256), (44, 42, 40)); c.r((i * 256 + 5, j * 256 + 5, i * 256 + 251, j * 256 + 251), k)
    c.noise(6, 8); m._TX["sol"] = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (76, 82, 82))
    for x in range(0, 1024, 128): c.l([(x, 0), (x, 1024)], 6, (44, 48, 48))
    c.r((362, 720, 662, 900), (250, 248, 226)); c.noise(5, 9); m._TX["plaf"] = np.asarray(c.out())
    c = Cv(870, 800); c.r((0, 0, 870, 800), (120, 132, 130)); c.rr((215, 90, 655, 800), 20, (96, 100, 104)); c.rr((240, 115, 630, 800), 12, (130, 138, 144))
    c.r((340, 250, 530, 380), (20, 30, 40)); c.noise(5, 3); m._TX["fond"] = np.asarray(c.out())
    g = np.random.default_rng(2)
    m._TX["bruit"] = np.asarray(Image.fromarray(g.integers(0, 255, (16, 16), np.uint8)).resize((256, 256), Image.BICUBIC)).astype(np.float32) / 255 - .5
    m.BROUILLARD = np.array((26, 34, 36), np.float32)
    return m
_MOD = {}
def couloir(c, t, sp=(), **o):
    if "c" not in _MOD: _MOD["c"] = _couloir()
    return _MOD["c"].vue(c, t, list(sp), **o)
def fond_couloir(t, z=2.0, flou_=0.0, champ=78, fond=18, tangage=-.04, v=.3, y=.3):
    c = marche(Cam(z=z, y=y, champ=champ, tangage=tangage, lampe=.8, fond=fond), t, v, .8)
    img = couloir(c, t)
    return flou(img, flou_) if flou_ else img


# ================= les gardes (bonnet de Noël sur le casque) =================
def bonnet(img, hx, hy, r, t=0.0, penche=1):
    x0, y0, x1, y1 = int(hx - 2.4 * r), int(hy - 3.0 * r), int(hx + 2.4 * r), int(hy + .4 * r)
    f = 2 if r < 220 else 1
    ims, d, P = calque(x0, y0, x1, y1, f, (190, 30, 40)); b = .08 * S(t * 7) * r
    d.polygon([P(hx - .98 * r, hy - .80 * r), P(hx - .4 * r, hy - 1.72 * r), P(hx + .5 * r * penche, hy - 2.05 * r), P(hx + 1.6 * r * penche + b, hy - 1.45 * r), P(hx + .9 * r * penche, hy - 1.40 * r), P(hx + .98 * r, hy - .80 * r)], fill=(204, 34, 44))
    d.rounded_rectangle([*P(hx - 1.12 * r, hy - .98 * r), *P(hx + 1.12 * r, hy - .66 * r)], int(.16 * r * f), fill=(246, 244, 238))
    q = P(hx + 1.68 * r * penche + b, hy - 1.38 * r); R = .28 * r * f; d.ellipse([q[0] - R, q[1] - R, q[0] + R, q[1] + R], fill=(250, 248, 242))
    relief(img, ims, x0, y0, r * 5, f)
AL = {"peur": ((58, 150), (58, 150)), "vise": ((42, 118), (42, 118)), "prie": ((22, 158), (22, 158)), "bas": ((14, 6), (14, 6)), "leve": ((128, 160), (128, 160)),
      "croix": ((88, 92), (88, 92)), "vole": ((120, 150), (130, 160))}
def garde(img, x, y, h, pose="peur", expr="peur", t=0.0, chapeau=True, eyek=1.3, **k):
    aL, aR = AL[pose]
    o = perso(img, x, y, h, "garde", expr=expr, eyek=eyek, aL=aL, aR=aR, **k)
    hx, hy, r = o["tete"]
    if chapeau: bonnet(img, hx, hy, r, t)
    if pose == "vise":
        d = ImageDraw.Draw(img); u = h / 1200
        d.rounded_rectangle([x - 46 * u, y - 665 * u, x + 46 * u, y - 545 * u], 14 * u, fill=(26, 28, 32)); d.ellipse([x - 26 * u, y - 650 * u, x + 26 * u, y - 598 * u], fill=(6, 6, 8))
    return o
def bouclier(img, x, y, w, h, fele=0.0):
    ims, d, P = calque(int(x - w), int(y - h), int(x + w), int(y + h), 1, (90, 104, 120))
    d.rounded_rectangle([*P(x - w / 2, y - h / 2), *P(x + w / 2, y + h / 2)], int(w * .14), fill=(70, 84, 100, 255))
    d.rounded_rectangle([*P(x - w / 2 + 16, y - h / 2 + 16), *P(x + w / 2 - 16, y + h / 2 - 16)], int(w * .11), fill=(116, 140, 162, 236))
    d.rounded_rectangle([*P(x - w * .34, y - h * .37), *P(x + w * .34, y - h * .22)], 10, fill=(14, 20, 28, 255))
    d.text(P(x, y + h * .10), "SCP", font=police(int(w * .24)), fill=(240, 240, 234), anchor="mm")
    d.line([P(x - w * .30, y - h * .10), P(x - w * .42, y + h * .30)], fill=(214, 232, 244, 150), width=int(w * .05))
    if fele > 0:
        r = np.random.default_rng(3)
        for a in np.arange(0, 6.28, .7):
            L = [(x, y)]; [L.append((L[-1][0] + math.cos(a + r.uniform(-.4, .4)) * w * .16 * fele, L[-1][1] + S(a + r.uniform(-.4, .4)) * h * .13 * fele)) for _ in range(3)]; d.line([P(*q) for q in L], fill=(236, 246, 252), width=6)
    relief(img, ims, int(x - w), int(y - h), h, 1)
def sp_garde(t, pose="peur", i=0, bcl=False):
    n = int(t * 9 + i) % 4
    def f(im):
        M.horloge(n * .3)
        garde(im, 540, 1650, 1200, pose, "peur", n * .3)
        if bcl: bouclier(im, 540, 1220, 540, 720)
    now = M.NOW; sp = F.sprite(("g173", pose, n, bcl), f, 1200); M.horloge(now); return sp


# ================= poupée démontable : on coupe le garde en pièces nettes =================
CX, CY, CW, CH = 890, 1500, W + 700, 1800
def _rendu_garde(expr):
    def dessin(bg):
        im = Image.new("RGB", (CW, CH), bg); lumiere(d=(-.3, -.8), rim=(214, 232, 240), sh=(10, 12, 24), ks=.6, kr=.46, cast=0); vie, M.VIE = M.VIE, False; now = M.NOW; M.horloge(.37)
        try: garde(im, CX, CY, GH, "croix", expr, .37, chapeau=True, eyek=1.45)
        finally: M.VIE = vie; M.horloge(now)
        return np.asarray(im, np.float32)
    n, b = dessin((0, 0, 0)), dessin((255, 255, 255)); al = np.clip(1 - (b - n).mean(2) / 255, 0, 1); rgb = np.clip(n / np.maximum(al, .02)[..., None], 0, 255)
    return rgb.astype(np.float32), al.astype(np.float32)
_G = {}
def _zones():
    if "z" not in _G:
        yy_, xx_ = np.mgrid[0:CH, 0:CW]; u = (xx_ - CX) / GH; v = (CY - yy_) / GH
        bras_ = (np.abs(u) > .142) & (v < .735) & (v > .50)
        Z_ = {"brasG": bras_ & (u < -.0), "brasD": bras_ & (u > 0), "mainD": bras_ & (u > .385), "tete": (v >= .722) & ~bras_,
              "jambeG": (v < .385) & (u < 0), "jambeD": (v < .385) & (u >= 0)}
        Z_["haut"] = v >= .52; Z_["bas"] = v < .52
        _G["z"] = Z_
    return _G["z"]
# joint de chaque pièce : (u, v, demi-largeur, demi-hauteur) du boîtier de poupée
JOINTS = {"brasG": (-.150, .650, .030, .048), "brasD": (.150, .650, .030, .048), "mainD": (.392, .650, .024, .038), "tete": (0, .722, .058, .024),
          "jambeG": (-.062, .385, .046, .024), "jambeD": (.062, .385, .046, .024), "haut": (0, .52, .128, .034), "bas": (0, .52, .128, .034)}
def _boitier(d, x, y, w, h):
    d.ellipse([x - w - 7, y - h - 7, x + w + 7, y + h + 7], fill=(16, 14, 22, 255)); d.ellipse([x - w, y - h, x + w, y + h], fill=(206, 196, 178, 255))
    d.ellipse([x - w * .62, y - h * .62, x + w * .62, y + h * .62], fill=(150, 138, 122, 255)); d.ellipse([x - w * .30, y - h * .34, x + w * .30, y + h * .34], fill=(48, 42, 52, 255))
    d.ellipse([x - w * .66, y - h * .72, x - w * .22, y - h * .34], fill=(244, 238, 224, 255))
def pantin(sans=(), seul=None, expr="peur"):
    """sans = pièces retirées (le reste du garde) ; seul = une pièce détachée. Renvoie (image, origine_x, origine_y)"""
    cle = (tuple(sorted(sans)), seul, expr)
    if cle not in _G:
        if ("r", expr) not in _G: _G[("r", expr)] = _rendu_garde(expr)
        rgb, al = _G[("r", expr)]; Z_ = _zones()
        if seul: m = Z_[seul].copy()
        else:
            m = np.ones((CH, CW), bool)
            for n in sans: m &= ~Z_[n]
        im = Image.fromarray(np.dstack([rgb, al * m * 255]).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(im)
        for n in ([seul] if seul else sans):
            u, v, w, h = JOINTS[n]; _boitier(d, CX + u * GH, CY - v * GH, w * GH, h * GH)
        bb = im.getchannel("A").point(lambda q: 255 if q > 20 else 0).getbbox()
        _G[cle] = (im.crop(bb), bb[0], bb[1])
    return _G[cle]
def poser(img, p, uv, xy, k=1.0, a=0.0, kx=1.0, ky=1.0, ombre=True):
    """le point (u, v) du garde arrive en xy ; a = rotation en degrés autour de ce point"""
    sp, ox, oy = p
    px, py = (CX + uv[0] * GH - ox) * k * kx, (CY - uv[1] * GH - oy) * k * ky
    w, h = max(2, int(sp.width * k * kx)), max(2, int(sp.height * k * ky))
    q = sp.resize((w, h), Image.BILINEAR)
    cx, cy = w / 2, h / 2; dx, dy = px - cx, py - cy
    if a:
        q = q.rotate(a, Image.BICUBIC, expand=True); r = math.radians(-a)
        dx, dy = dx * math.cos(r) - dy * S(r), dx * S(r) + dy * math.cos(r)
    x0, y0 = int(xy[0] - dx - q.width / 2), int(xy[1] - dy - q.height / 2); m = q.getchannel("A")
    if ombre: img.paste((6, 6, 10), (x0 + 20, y0 + 26), m.point(lambda v: int(v * .34)))
    img.paste(q.convert("RGB"), (x0, y0), m)


# ================= tes mains à toi : du béton =================
def main_(img, main, coude, gros=150, ferme=0.0, pouce=1):
    """main de béton : main = centre de la paume, coude = hors de l'image ; ferme 0 ouverte, 1 serrée"""
    ims, d, P = calque(-200, -200, W + 200, H + 400, 1, BETON); dk, md, lt = shade_of(BETON, .5), shade_of(BETON, .25), light_of(BETON, .3)
    a = math.atan2(main[1] - coude[1], main[0] - coude[0]); ux, uy = math.cos(a), S(a); nx, ny = -uy, ux
    at = lambda i, v: (main[0] + ux * i * gros + nx * v * gros, main[1] + uy * i * gros + ny * v * gros)
    w0 = at(-.45, 0)
    d.polygon([P(coude[0] + nx * gros * .95, coude[1] + ny * gros * .95), P(w0[0] + nx * gros * .50, w0[1] + ny * gros * .50), P(w0[0] - nx * gros * .50, w0[1] - ny * gros * .50), P(coude[0] - nx * gros * .95, coude[1] - ny * gros * .95)], fill=BETON)
    d.line([P(*lerp(coude, w0, .1)), P(*lerp(coude, w0, .5)), P(*lerp((coude[0] + nx * 40, coude[1] + ny * 40), w0, .72)), P(*at(-.4, .18))], fill=dk, width=max(5, int(gros * .045)), joint="curve")
    d.line([P(*lerp((coude[0] - nx * gros * .5, coude[1] - ny * gros * .5), w0, .2)), P(*lerp((coude[0] - nx * gros * .3, coude[1] - ny * gros * .3), w0, .55))], fill=(96, 138, 84), width=max(9, int(gros * .13)))
    for i, v in enumerate((-.46, 0.0, .46)):
        l = (1.0, 1.14, .96)[i]; p0 = at(.20, v); p1 = at(.20 + .56 * l * (1 - .55 * ferme), v * (1.22 - .2 * ferme)); p2 = at(.20 + .98 * l - 1.0 * ferme * l, v * (1.34 - .5 * ferme))
        for x, y, e in ((p0, p1, .44), (p1, p2, .37)):
            limb(d, [P(*x), P(*y)], gros * e * 1.18, dk); limb(d, [P(*x), P(*y)], gros * e, BETON)
    t0, t1, t2 = at(-.20, .50 * pouce), at(.20, (.98 - .2 * ferme) * pouce), at(.58, (.92 - .66 * ferme) * pouce)
    for x, y, e in ((t0, t1, .46), (t1, t2, .38)): limb(d, [P(*x), P(*y)], gros * e * 1.18, dk); limb(d, [P(*x), P(*y)], gros * e, BETON)
    q = P(*at(-.08, 0)); R = gros * .60; d.ellipse([q[0] - R, q[1] - R, q[0] + R, q[1] + R], fill=BETON)
    d.line([P(*at(-.45, -.20)), P(*at(-.1, .02)), P(*at(.02, -.22)), P(*at(.3, -.10))], fill=dk, width=max(4, int(gros * .035)))
    r = np.random.default_rng(int(gros))
    for _ in range(150):
        k = r.uniform(); c0 = lerp(coude, at(.1, 0), k); o = r.uniform(-.55, .55) * gros; q = P(c0[0] + nx * o, c0[1] + ny * o); R = r.uniform(3, 10)
        d.ellipse([q[0] - R, q[1] - R, q[0] + R, q[1] + R], fill=md if r.random() < .7 else lt)
    lumiere(d=(-.4, -.8), rim=(255, 232, 190), sh=(22, 24, 34), ks=.7, kr=.45, cast=.4, co=(16, 20)); relief(img, ims, -200, -200, 900, 1)
def mains_bas(img, t, k=0.0, ferme=.2, haut=1500, gros=150):
    for s in (-1, 1): main_(img, (540 + s * (370 - 90 * k) + 6 * S(t * 9 + s), haut + 14 * S(t * 7 + s)), (540 + s * 700, 2450), gros, ferme, -s)


# ================= effets =================
def bulle(img, x, y, txt, t, e=1.0, k=1.0, queue=1):
    if e <= 0: return
    q = min(1.0, e / .18); q = (1 + .30 * S(q * math.pi)) * q; txt = TL(txt); px = int(78 * k * q)
    if px < 10: return
    f = police(px); d = ImageDraw.Draw(img); bb = d.textbbox((0, 0), txt, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
    if w > 760: px = int(px * 760 / w); f = police(px); bb = d.textbbox((0, 0), txt, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
    x = min(max(x + 5 * S(t * 47), w / 2 + 130), W - w / 2 - 130); y += 4 * S(t * 39)
    d.polygon([(x - 30, y + h * .6), (x + 44, y + h * .6), (x + 70 * queue, y + h * .6 + 120 * q)], fill=(252, 252, 248), outline=(14, 12, 18))
    d.rounded_rectangle([x - w / 2 - 44, y - h / 2 - 36, x + w / 2 + 44, y + h / 2 + 42], 56, fill=(252, 252, 248), outline=(14, 12, 18), width=9)
    d.text((x, y), txt, font=f, fill=(14, 12, 18), anchor="mm")
def oeil_hud(img, ouvert, t):
    """en haut : on te regarde (œil ouvert, tu es figé) ou personne (œil fermé, tu bouges)"""
    d = ImageDraw.Draw(img, "RGBA"); x, y = 540, 300
    txt = TL("ON TE REGARDE" if ouvert else "PERSONNE NE REGARDE"); f = police(50); w = max(380, d.textlength(txt, font=f) + 70)
    d.rounded_rectangle([x - w / 2, y - 100, x + w / 2, y + 105], 40, fill=(10, 10, 16, 190), outline=(255, 214, 60) if ouvert else (110, 255, 150), width=7)
    c = (255, 214, 60) if ouvert else (110, 255, 150)
    if ouvert:
        d.polygon([(x - 90, y - 32), (x - 45, y - 72), (x + 45, y - 72), (x + 90, y - 32), (x + 45, y + 8), (x - 45, y + 8)], fill=(250, 250, 244))
        d.ellipse([x - 34, y - 66, x + 34, y + 2], fill=c); d.ellipse([x - 15, y - 47, x + 15, y - 17], fill=(10, 10, 14))
    else:
        d.arc([x - 90, y - 100, x + 90, y - 10], 30, 150, fill=c, width=13)
        for a in (-60, -20, 20, 60): d.line([(x + a, y - 14 - abs(a) * .2), (x + a * 1.25, y + 10 - abs(a) * .25)], fill=c, width=9)
    d.text((x, y + 55), txt, font=f, fill=c, anchor="mm")
def pop(img, x, y, e, r=230):
    """éclat blanc de séparation, façon dessin animé"""
    if e <= 0 or e > .28: return
    d = ImageDraw.Draw(img); q = 1 - math.exp(-14 * e); k = 1 - e / .28
    pts = [(x + math.cos(i * math.pi / 9) * r * q * (1.0 if i % 2 == 0 else .48), y + S(i * math.pi / 9) * r * q * (1.0 if i % 2 == 0 else .48)) for i in range(18)]
    d.polygon(pts, outline=(255, 220, 90), width=int(18 * k) + 3)
    for i in range(12):
        a = i * .524 + .2; d.line([(x + math.cos(a) * r * (.9 + q * .5), y + S(a) * r * (.9 + q * .5)), (x + math.cos(a) * r * (1.15 + q * .8), y + S(a) * r * (1.15 + q * .8))], fill=(255, 255, 240), width=int(16 * k) + 2)
def gouttes(img, x, y, e, n=7, seed=3):
    """quelques petites gouttes d'encre noire, pas plus"""
    if e <= 0 or e > .7: return
    d = ImageDraw.Draw(img); r = np.random.default_rng(seed)
    for a, v, z in zip(r.uniform(-3.0, -.1, n), r.uniform(300, 800, n), r.uniform(8, 17, n)):
        X, Y = x + math.cos(a) * v * e, y + S(a) * v * e + 1600 * e * e; d.ellipse([X - z, Y - z * 1.15, X + z, Y + z * 1.15], fill=ENCRE)
def ressort(img, a, b, n=9, l=40):
    d = ImageDraw.Draw(img); ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy) + 1; nx, ny = -uy / L, ux / L
    pts = [a] + [(a[0] + ux * (i + .5) / n + nx * l * (-1) ** i, a[1] + uy * (i + .5) / n + ny * l * (-1) ** i) for i in range(n)] + [b]
    d.line(pts, fill=(40, 40, 48), width=20, joint="curve"); d.line(pts, fill=(196, 204, 214), width=9, joint="curve")
def etoiles(img, x, y, t, r=190):
    d = ImageDraw.Draw(img)
    for i in range(4):
        a = t * 5 + i * 1.57; X, Y = x + math.cos(a) * r, y + S(a) * r * .32
        d.polygon([(X + (40 if j % 2 == 0 else 16) * S(j * math.pi / 5), Y - (40 if j % 2 == 0 else 16) * math.cos(j * math.pi / 5)) for j in range(10)], fill=(255, 222, 80), outline=(60, 40, 10))
def lignes(img, t, k):
    o = Image.new("L", (W, H), 0); d = ImageDraw.Draw(o); r = np.random.default_rng(int(t * 24))
    for a, q in zip(r.uniform(0, 6.28, 44), r.uniform(520, 900, 44)): d.line([(540 + q * math.cos(a), 900 + q * 1.35 * S(a)), (540 + 1600 * math.cos(a), 900 + 2000 * S(a))], fill=int(130 * k), width=int(r.uniform(2, 9)))
    img.paste((255, 255, 255), (0, 0), o.filter(ImageFilter.GaussianBlur(2))); return img
def eclair_blanc(img, k):
    return Image.blend(img, Image.new("RGB", (W, H), (255, 248, 230)), cl(k)) if k > .02 else img
def sec(e, u, a):                                        # secondes écoulées depuis l'instant a du plan
    D = e / u if u > .02 else 2.0
    return (u - a) * D


# ================= la porte blindée et ses morceaux en VRAIE 3D =================
def _coul_porte(x, y):
    if 1180 < y < 1330: return (232, 186, 40) if int((x + y) // 90) % 2 else (34, 32, 36)
    if abs(x - 540) < 13: return (60, 66, 74)
    return (132, 142, 154) if int(y // 220) % 2 else (146, 156, 168)
def porte(img, hublot=True, oeil_=0.0, bosse=0.0, t=0.0, gauche=90, droite=990, qui="face"):
    d = ImageDraw.Draw(img)
    d.rectangle([gauche - 46, 254, droite + 46, 1700], fill=(58, 62, 66))
    for y in range(300, 1660, 20):
        d.rectangle([gauche, y, droite, y + 20], fill=_coul_porte(300, y + 10))
    for x in range(gauche, droite, 40):
        d.polygon([(x, 1180), (min(droite, x + 40), 1180), (min(droite, x + 40), 1330), (x, 1330)], fill=_coul_porte(x + 20, 1255))
    d.line([(540, 300), (540, 1660)], fill=(60, 66, 74), width=22)
    for x in (140, 940):
        for y in range(350, 1660, 160): d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(70, 76, 84)); d.ellipse([x - 9, y - 12, x + 3, y], fill=(200, 206, 214))
    if hublot:
        d.rounded_rectangle([290, 440, 790, 930], 60, fill=(40, 44, 50))
        vit = Image.new("RGB", (440, 430), (196, 216, 208))
        if qui == "face": garde(vit, 220, 760, 900, "bas", "peur", t, eyek=1.5 + .3 * oeil_)
        else: garde(vit, 220, 760, 900, "peur", "neutre", t, back=True)
        v = ImageDraw.Draw(vit, "RGBA"); [v.polygon([(x, 0), (x + 60, 0), (x - 170, 430), (x - 230, 430)], fill=(255, 255, 255, 44)) for x in (260, 390)]
        m = Image.new("L", (440, 430), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 439, 429], 44, fill=255); img.paste(vit, (320, 470), m)
    if bosse > 0:
        r = np.random.default_rng(5); d = ImageDraw.Draw(img)
        for a in np.arange(0, 6.28, .48):
            L = [(540, 1020)]; [L.append((L[-1][0] + math.cos(a + r.uniform(-.3, .3)) * 140 * bosse, L[-1][1] + S(a + r.uniform(-.3, .3)) * 180 * bosse)) for _ in range(4)]; d.line(L, fill=(20, 20, 26), width=13)
    return img
def _eclats():
    if "e" not in _G:
        r = np.random.default_rng(11); nx, ny = 6, 8
        V = [[(90 + 900 * i / nx + (r.uniform(-50, 50) if 0 < i < nx else 0), 300 + 1360 * j / ny + (r.uniform(-60, 60) if 0 < j < ny else 0)) for i in range(nx + 1)] for j in range(ny + 1)]
        L = []
        for j in range(ny):
            for i in range(nx):
                q = [V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]]
                for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if (i + j) % 2 else ((q[0], q[1], q[3]), (q[1], q[2], q[3])):
                    cx = sum(p[0] for p in tri) / 3; cy = sum(p[1] for p in tri) / 3
                    ax = r.normal(0, 1, 3); ax /= np.linalg.norm(ax)
                    d0 = math.hypot(cx - 540, cy - 1000) / 800
                    L.append((np.array([[p[0] - cx, p[1] - cy, 0] for p in tri], float), np.array([cx, cy, 1.0]),
                              np.array([(cx - 540) * r.uniform(.5, 1.4), (cy - 1000) * r.uniform(.4, 1.1) - r.uniform(50, 500), -r.uniform(.25, 1.25) * (1.25 - d0 * .5)]),
                              ax, r.uniform(2, 11) * r.choice([-1, 1]), _coul_porte(cx, cy)))
        _G["e"] = L
    return _G["e"]
def eclats3d(img, e):
    """les morceaux de la porte : épaisseur, rotation, perspective, lumière ; ils volent vers toi"""
    d = ImageDraw.Draw(img); lum = np.array([-.45, -.65, -.62]); lum /= np.linalg.norm(lum); faces = []
    for loc, c, v, ax, w, col in _eclats():
        pos = c + v * e * np.array([1.0, 1.0, 1.0]); pos[1] += 900 * e * e
        a = w * e; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); R = np.eye(3) + S(a) * K + (1 - math.cos(a)) * K @ K
        ep = np.array([0, 0, 46.0])
        P3 = [R @ (p - ep / 2) for p in loc] + [R @ (p + ep / 2) for p in loc]
        def proj_(p):
            z = pos[2] + p[2] / 1000
            return None if z < .13 else (540 + (pos[0] - 540 + p[0]) / z, 960 + (pos[1] - 960 + p[1]) / z, z)
        Q = [proj_(p) for p in P3]
        if any(q is None for q in Q): continue
        cen = sum(P3) / 6
        for idx, mat in (([0, 1, 2], col), ([5, 4, 3], shade_of(col, .25)), ([0, 1, 4, 3], (96, 104, 116)), ([1, 2, 5, 4], (96, 104, 116)), ([2, 0, 3, 5], (96, 104, 116))):
            a_, b_, c_ = P3[idx[0]], P3[idx[1]], P3[idx[2]]; n = np.cross(b_ - a_, c_ - a_); n /= (np.linalg.norm(n) + 1e-9)
            fc = sum(P3[i] for i in idx) / len(idx)
            if np.dot(n, fc - cen) < 0: n = -n
            if n[2] > .15: continue                           # face tournée de l'autre côté
            l = .42 + .78 * max(0, float(np.dot(n, lum)))
            faces.append((sum(Q[i][2] for i in idx) / len(idx), [Q[i][:2] for i in idx], tuple(int(min(255, q * l + 60 * max(0, l - .95))) for q in mat)))
    for z, pts, col in sorted(faces, key=lambda f: -f[0]):
        d.polygon(pts, fill=col, outline=shade_of(col, .45))


# ================= visages en gros plan =================
def visage(img, cx, cy, k, ferme=0.0, t=0.0, larme=False, doigts=False, rougi=0.0):
    """ton point de vue : le visage d'un garde, casque et bonnet. ferme 0 = yeux grands ouverts, 1 = fermés"""
    ims, d, P = calque(0, 0, W, H, 1, (240, 240, 234)); p = lambda u, v: (cx + u * k, cy + v * k); el = lambda u, v, a, b, c: d.ellipse([*p(u - a, v - b), *p(u + a, v + b)], fill=c)
    el(0, 0, 400, 440, (240, 236, 228))
    d.chord([*p(-452, -540), *p(452, 120)], 180, 360, fill=(52, 60, 68)); d.rounded_rectangle([*p(-470, -230), *p(470, -172)], int(20 * k), fill=(32, 36, 42))
    for s in (-1, 1):
        u = s * 172
        el(u, -20, 138, 124, (206, 198, 196)); el(u, -20, 122, 110, (255, 255, 252) if not rougi else (255, 238, 232))
        lx = 26 * S(t * 3.1)
        el(u + lx, -10, 62, 62, (66, 108, 160)); el(u + lx, -10, 34, 34, (8, 8, 12)); el(u + lx - 20, -34, 17, 17, (255, 255, 255))
        if ferme > 0:
            yl = -144 + 250 * ferme                          # la paupière descend, coupée par le rond de l'œil
            d.polygon([p(u + 130 * math.cos(q), min(-20 + 118 * S(q), yl)) for q in np.arange(0, 6.29, .12)], fill=(218, 200, 192))
            if yl < 96:
                lx_ = 130 * math.sqrt(max(0, 1 - ((yl + 20) / 118) ** 2)); d.line([p(u - lx_, yl), p(u + lx_, yl)], fill=(30, 24, 30), width=int(20 * k))
            else: d.arc([*p(u - 110, -40), *p(u + 110, 50)], 20, 160, fill=(30, 24, 30), width=int(20 * k))
        d.line([p(u - 110, -168 - s * -26), p(u + 110, -168 + s * -26)], fill=(62, 46, 36), width=int(30 * k))
    d.line([p(0, 20), p(34, 130), p(-14, 140)], fill=(180, 160, 150), width=int(15 * k))
    o = 60 + 16 * S(t * 19); el(0, 260, 96, o, (60, 20, 26)); d.chord([*p(-70, 260 - o + 4), *p(70, 260 - o + 56)], 180, 360, fill=(250, 248, 240))
    for s, v in ((-1, 0.0), (1, .45)):
        q = (t * .8 + v) % 1; X, Y = p(s * 340, -120 + 300 * q); r = 26 * k
        d.polygon([(X, Y - r * 2.2), (X - r, Y), (X + r, Y)], fill=(150, 210, 250)); d.ellipse([X - r, Y - r, X + r, Y + r], fill=(150, 210, 250))
    if larme:
        for s in (-1, 1):
            d.line([p(s * 170, 90), p(s * (178 + 4 * S(t * 30)), 330)], fill=(130, 200, 250), width=int(46 * k)); el(s * 178, 340, 36, 40, (130, 200, 250))
    lumiere(d=(-.4, -.8), rim=(255, 224, 180), sh=(30, 24, 44), ks=.55, kr=.4, cast=.35, co=(16, 20)); relief(img, ims, 0, 0, 900 * k, 1)
    bonnet(img, cx, cy - 190 * k, 390 * k, t)
    if doigts:
        d = ImageDraw.Draw(img)
        for s in (-1, 1):
            for haut in (True, False):
                v = -170 if haut else 132
                a = p(s * 430, v + (-170 if haut else 220)); b = p(s * 172, v)
                limb(d, [a, b], 82 * k, (30, 36, 42)); limb(d, [lerp(a, b, .08), b], 62 * k, (246, 244, 238))


# ================= le sapin, la ville, la neige =================
def sapin(img, x, y, h, t, allume=True):
    d = ImageDraw.Draw(img)
    d.rectangle([x - h * .05, y - h * .08, x + h * .05, y], fill=(92, 60, 36))
    for i in range(4):
        top = y - h + i * h * .19; w = h * (.17 + .085 * i)
        d.polygon([(x, top), (x - w, top + h * .34), (x + w, top + h * .34)], fill=(30, 104 - 6 * i, 62) if allume else (10, 26, 22))
    if allume:
        r = np.random.default_rng(4)
        for i in range(34):
            v = (i + 1) / 36; X = x + r.uniform(-.8, .8) * h * .36 * v; Y = y - h + h * .88 * v + h * .05
            c = ((255, 214, 80), (255, 90, 80), (90, 200, 255), (130, 255, 140))[i % 4]; z = h * .014
            if (int(t * 6) + i) % 3: lueur(img, X, Y, z * 4.5, c, .7)
            ImageDraw.Draw(img).ellipse([X - z, Y - z, X + z, Y + z], fill=c)
        d = ImageDraw.Draw(img)
        d.polygon([(x + (h * .08 if j % 2 == 0 else h * .035) * S(j * math.pi / 5), y - h - (h * .08 if j % 2 == 0 else h * .035) * math.cos(j * math.pi / 5)) for j in range(10)], fill=(255, 226, 90))
        lueur(img, x, y - h, h * .2, (255, 220, 100), .8)
def neige2d(img, t, n=130):
    d = ImageDraw.Draw(img); r = np.random.default_rng(9)
    for x, y, v, z in zip(r.uniform(0, W, n), r.uniform(0, H, n), r.uniform(80, 260, n), r.uniform(3, 10, n)):
        X = (x + 40 * S(t * 1.3 + y)) % W; Y = (y + t * v) % H; d.ellipse([X - z, Y - z, X + z, Y + z], fill=(232, 240, 252))
def _nuit():
    c = Image.new("RGB", (W, H), (16, 24, 56)); d = ImageDraw.Draw(c)
    for y in range(0, 1300, 8): d.rectangle([0, y, W, y + 8], fill=mix((12, 18, 46), (60, 70, 120), y / 1300))
    d.ellipse([760, 420, 930, 590], fill=(246, 240, 210))
    r = np.random.default_rng(5)
    x = -40
    while x < W:
        w, h = r.uniform(110, 230), r.uniform(220, 560); d.rectangle([x, 1150 - h, x + w, 1150], fill=(26, 30, 52)); d.rectangle([x - 8, 1140 - h, x + w + 8, 1162 - h], fill=(232, 240, 252))
        for yy in np.arange(1150 - h + 40, 1110, 76):
            for xx in np.arange(x + 22, x + w - 40, 56):
                if r.random() < .55: d.rectangle([xx, yy, xx + 28, yy + 42], fill=(255, 214, 110))
        x += w + 16
    d.rectangle([0, 1140, W, H], fill=(214, 224, 244))
    for i in range(30): X, Y, q = r.uniform(0, W), r.uniform(1180, 1920), r.uniform(30, 110); d.ellipse([X - q, Y - q * .25, X + q, Y + q * .25], fill=(192, 204, 232))
    return c
def nuit(): return une_fois("nuit173", _nuit)


# ================= plans =================
def v_bras(t, e, u):                       # image 1 : tes deux mains, un garde, son bras se décroche
    T = .50; o = sec(e, u, T); tire = vite(u, .02, T)
    img = fond_couloir(t, 2.0 + .3 * u, 2.5)
    img = F.vue(marche(Cam(z=2), t, 0, 0), t) if False else img
    for s, x in ((-1, 150), (1, 930)): garde(img, x, 1330 + 6 * S(t * 20), 620, "peur", "peur", t)
    bx, by = 500 + (9 + 12 * tire) * S(t * 47) * (o < 0), 1010; k = 1.16
    if o < 0:
        poser(img, pantin(), (0, .62), (bx, by), k, 3 * S(t * 31), kx=1.0 + .07 * tire)
        jx, jy = bx + .34 * GH * k * (1.0 + .07 * tire), by - .03 * GH * k
    else:
        q = 1 - math.exp(-6 * o)
        poser(img, pantin(("brasD",)), (0, .62), (bx - 120 * q, by + 50 * q), k, 15 * q + 3 * S(t * 31))
        jx, jy = bx + .34 * GH * k + 34 + 90 * q, by - 40 - 200 * q
        poser(img, pantin(seul="brasD"), (.34, .650), (jx, jy), k, 48 * q + 4 * S(t * 23))
    main_(img, (bx - 150 - (120 * (1 - math.exp(-6 * o)) if o > 0 else 0), by + 190), (-60, 2250), 150, vite(u, 0, .1), 1)
    main_(img, (jx + 8, jy + 18), (1180, 2150), 148, vite(u, 0, .12), -1)
    if o > 0:
        pop(img, bx + 160, by - 20, o); gouttes(img, bx + 160, by - 10, o)
        bulle(img, 330, 420, "À L'AIDE !", t, o, 1.2)
    else: bulle(img, 700, 420, "NON NON NON !", t, e, .8, -1)
    img = eclair_blanc(img, .55 * (1 - o / .08) if 0 <= o < .08 else 0)
    return secoue(img, t, 8 + (34 * math.exp(-o * 8) if o > 0 else 10 * tire))
def v_brandi(t, e, u):                     # tu brandis son bras ; lui, il regarde sa manche vide
    img = fond_couloir(t, 3.2 + .5 * u, 2.0)
    for s, x in ((-1, 170), (1, 940)): garde(img, x, 1260, 560, "peur", "peur", t)
    poser(img, pantin(("brasD",)), (0, .62), (330 - 60 * u, 1150 + 10 * S(t * 30)), .86, 9 + 5 * S(t * 11))
    bx, by = 740 + 30 * S(t * 9), 920 - 100 * E(u)
    poser(img, pantin(seul="brasD"), (.34, .650), (bx, by), 1.25, 82 + 10 * S(t * 12))
    main_(img, (bx + 6, by + 30), (1150, 2150), 160, 1.0, -1)
    bulle(img, 340, 470, "MON BRAS !", t, e, 1.05)
    return secoue(img, t, 7)
def v_fige(t, e, u):                       # on te regarde : impossible de bouger
    c = Cam(z=2.0 + .25 * u, y=.3, champ=72, lampe=.9, fond=12); img = couloir(c, t)
    img = flou(img, 1.5)
    garde(img, 180, 1500, 980, "vise", "peur", t, eyek=1.6)
    garde(img, 900, 1500, 980, "vise", "peur", t, eyek=1.6)
    garde(img, 540, 1560, 1160, "peur", "peur", t, eyek=1.7)
    for s in (-1, 1): main_(img, (540 + s * 370, 1420), (540 + s * 700, 2450), 140, .15, -s)
    d = ImageDraw.Draw(img)
    for x, y in ((180, 800), (900, 800), (540, 760)):
        for i in range(5): v = ((t * 2.2 + i / 5) % 1); d.ellipse([x + (540 - x) * v - 7 - 8 * v, y + (1500 - y) * v - 7 - 8 * v, x + (540 - x) * v + 7 + 8 * v, y + (1500 - y) * v + 7 + 8 * v], fill=(255, 224, 110))
    oeil_hud(img, True, t)
    return cam(img, t, 1.02 + .04 * u, (540, 800), 1.5)
def v_yeux(t, e, u):                       # leurs yeux : grands ouverts, ils transpirent
    img = fond_couloir(t, 3.0, 9)
    visage(img, 540, 940 + 8 * S(t * 8), .98 + .1 * u, .0, t, rougi=.4)
    bulle(img, 540, 1400, "NE CLIGNE PAS !", t, e, .9)
    oeil_hud(img, True, t)
    return secoue(img, t, 4)
def v_cligne(t, e, u):                     # il cligne
    img = fond_couloir(t, 3.0, 9)
    k = vite(u, .15, .65); visage(img, 540, 940, 1.04, k, t, rougi=1.0)
    oeil_hud(img, k < .6, t)
    return secoue(img, t, 3)
def v_tete(t, e, u):                       # sa tête saute comme un bouchon
    T = .42; o = sec(e, u, T); tire = vite(u, .04, T)
    img = fond_couloir(t, 2.6 + .3 * u, 2.5, tangage=.02)
    garde(img, 930, 1300, 560, "vise", "peur", t)
    k = 1.2; bx, by = 540 + 8 * S(t * 51) * (o < 0), 1180
    ny = by - (.722 - .60) * GH * k
    if o < 0:
        ang = 13 * S(t * 26) * tire; hx, hy = bx, ny - 46 * tire
        poser(img, pantin(), (0, .60), (bx, by), k, 2 * S(t * 33), ky=1.0 + .05 * tire)
    else:
        q = 1 - math.exp(-5 * o); hx, hy = bx + 130 * q, ny - 46 - 250 * q - 30 * S(min(3.14, o * 4)); ang = -300 * q
        poser(img, pantin(("tete",)), (0, .60), (bx - 30 * q, by + 60 * q), k, -8 * q)
        fin = (bx + 26 * S(o * 34) * math.exp(-o * 2), ny - 190 + 24 * S(o * 29) * math.exp(-o * 2))
        ressort(img, (bx - 30 * q, ny + 30 * q), fin, 9, 46)
        poser(img, pantin(seul="tete"), (0, .80), (hx, hy), k, ang)
    if o < 0:
        for s in (-1, 1): main_(img, (bx + s * 215, hy - 120), (540 + s * 680, 2150), 140, vite(u, 0, .12), -s)
    else:
        main_(img, (hx + 100, hy + 40), (1190, 1900), 140, .9, -1)
        main_(img, (bx - 250, by + 40), (-80, 2250), 150, .9, 1)
        pop(img, bx, ny, o, 260); gouttes(img, bx, ny, o, 6, 8)
        bulle(img, 310, 540, "NON NON NON !", t, o - .08, .85)
    if o < 0: oeil_hud(img, False, t)
    img = eclair_blanc(img, .55 * (1 - o / .08) if 0 <= o < .08 else 0)
    return secoue(img, t, 6 + (36 * math.exp(-o * 8) if o > 0 else 11 * tire))
XG = (-1.05, .05, 1.12)
def v_tirs(t, e, u):                       # les autres tirent, les yeux grands ouverts : les balles rebondissent sur toi
    c = marche(Cam(z=2.2, y=.45, champ=82, lampe=.6, fond=14), t, .2, 1.6)
    img = couloir(c, t, [(sp_garde(t, "vise", i), x, 5.6 + .6 * (i % 2), 1.9) for i, x in enumerate(XG)])
    d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 30))
    for i, x in enumerate((300, 560, 800)):
        y = 1050 + 30 * (i % 2)
        if (int(t * 24) + i) % 3 == 0: lueur(img, x, y, 130, (255, 214, 120), 1.0); d.polygon([(x + (90 if j % 2 else 30) * math.cos(j * .628), y + (90 if j % 2 else 30) * S(j * .628)) for j in range(10)], fill=(255, 236, 160))
    for s in (-1, 1): main_(img, (540 + s * 235 + 10 * S(t * 37 + s), 1330 + 12 * S(t * 43)), (540 + s * 700, 2450), 175, .1, -s)
    for _ in range(3):
        x = 540 + r.choice([-1, 1]) * r.uniform(150, 330); y = r.uniform(1180, 1470); lueur(img, x, y, 90, (255, 200, 110), .9)
        for a in r.uniform(0, 6.28, 6): d.line([(x, y), (x + 110 * math.cos(a), y + 110 * S(a))], fill=(255, 240, 180), width=7)
    oeil_hud(img, True, t)
    return secoue(img, t, 13)
def v_tirs_gros(t, e, u):                  # un tireur en gros plan, qui n'ose pas fermer les yeux
    img = fond_couloir(t, 3.6, 6)
    garde(img, 560, 2150, 1800, "vise", "peur", t, eyek=1.7)
    if (int(t * 24)) % 2: lueur(img, 560, 1215, 300, (255, 214, 120), 1.0)
    bulle(img, 340, 480, "RESTE LÀ !", t, e, 1.0)
    oeil_hud(img, True, t)
    return secoue(img, t, 16)
def v_boucliers(t, e, u):                  # un mur de boucliers, et ils supplient
    c = marche(Cam(z=2.0 + .9 * u, y=.45, champ=80, lampe=.6, fond=13), t, .15, 1.2)
    img = couloir(c, t, [(sp_garde(t, "leve", i, True), x, 5.5 + .25 * (i % 2), 1.95) for i, x in enumerate((-.95, 0, .95))])
    bulle(img, 320, 520, "PITIÉ !", t, e, 1.25)
    bulle(img, 780, 700, "PAS MOI !", t, e - .5, .8, -1)
    oeil_hud(img, True, t)
    return secoue(img, t, 5)
def v_bouclier(t, e, u):                   # tu arraches le bouclier : ses deux bras restent dessus
    T = .48; o = sec(e, u, T); tire = vite(u, .04, T)
    img = fond_couloir(t, 3.0, 3)
    k = .98; bx, by = 540 + 9 * S(t * 45) * (o < 0), 1050; q = 1 - math.exp(-6 * o) if o > 0 else 0
    poser(img, pantin(("brasG", "brasD")) if o > 0 else pantin(), (0, .60), (bx, by - 60 * q), k * (1 - .14 * q), 5 * S(t * 29) * (1 + q))
    sc = 1 + .30 * q + .05 * tire; bcy = by + 30 + 80 * tire * (o < 0) + 330 * q
    for s, n, uu in ((-1, "brasG", -.150), (1, "brasD", .150)):
        a0 = (bx + uu * GH * k, by - .05 * GH * k)
        a1 = (a0[0] + s * 40 * q, bcy - 70 * sc)
        if o > 0: poser(img, pantin(seul=n), (uu, .650), a1, k, s * -8 * q)
    bouclier(img, bx, bcy, 420 * sc, 560 * sc)
    for s in (-1, 1): main_(img, (bx + s * 235 * sc, bcy + 60), (540 + s * 720, 2400), 150, vite(u, 0, .12), -s)
    if o > 0:
        for s in (-1, 1): pop(img, bx + s * 150 * k, by - 100, o, 170); gouttes(img, bx + s * 150, by - 90, o, 4, 5 + s)
        bulle(img, 540, 500, "REVENEZ !", t, o - .05, 1.0)
    else: oeil_hud(img, False, t)
    return secoue(img, t, 6 + (30 * math.exp(-o * 8) if o > 0 else 10 * tire))
def v_porte_ferme(t, e, u):                # il claque la porte blindée devant toi
    img = fond_couloir(t, 2.5, 1.5)
    k = vite(u, .05, .55) ** 2
    d = ImageDraw.Draw(img)
    garde(img, 540, 1500, 820, "leve", "peur", t)
    x = int(-460 + 1000 * k)
    for s, x0, x1 in ((-1, 0, x), (1, 1080 - x, 1080)):
        if x1 > x0:
            for y in range(300, 1660, 20): d.rectangle([x0, y, x1, y + 20], fill=_coul_porte(300, y + 10))
            for xx in range(x0, x1, 40): d.rectangle([xx, 1180, min(x1, xx + 40), 1330], fill=_coul_porte(xx + 20, 1255))
            d.line([(x1 if s < 0 else x0, 300), (x1 if s < 0 else x0, 1660)], fill=(60, 66, 74), width=26)
    for s in (-1, 1): main_(img, (540 + s * 350, 1500 - 220 * u), (540 + s * 700, 2450), 150, .1, -s)
    bulle(img, 540, 500, "FERMEZ TOUT !", t, e, .95)
    return secoue(img, t, 4 + 40 * pic(u, .58, .10))
def v_hublot(t, e, u):                     # il te surveille par le hublot : tu es coincé
    img = porte(Image.new("RGB", (W, H), (44, 50, 52)), t=t, oeil_=u)
    for s in (-1, 1): main_(img, (540 + s * 330, 1420), (540 + s * 700, 2450), 160, .1, -s)
    oeil_hud(img, True, t)
    return cam(img, t, 1.02 + .14 * E(u), (540, 700), 2)
def v_dos(t, e, u):                        # il se retourne pour appeler à l'aide
    img = porte(Image.new("RGB", (W, H), (44, 50, 52)), t=t, qui="dos")
    bulle(img, 540, 380, "DU RENFORT !", t, e, .9)
    k = vite(u, .35, .9)
    for s in (-1, 1): main_(img, (540 + s * (330 - 80 * k), 1420 - 260 * k), (540 + s * 700, 2450), 160 + 30 * k, k, -s)
    d = ImageDraw.Draw(img, "RGBA"); d.rounded_rectangle([250, 1010, 830, 1110], 30, fill=(10, 10, 16, 200), outline=(110, 255, 150), width=6)
    d.text((540, 1060), TL("PERSONNE NE REGARDE"), font=police(40), fill=(110, 255, 150), anchor="mm")
    return secoue(img, t, 3 + 10 * k)
def v_poings(t, e, u):                     # tes deux poings cabossent la porte
    k = vite(u, .1, .9); img = porte(Image.new("RGB", (W, H), (44, 50, 52)), t=t, bosse=.35 + .65 * k)
    a = abs(S(u * math.pi * 3))
    for s in (-1, 1):
        b = a if s < 0 else 1 - a; main_(img, (540 + s * (250 - 110 * b), 1350 - 270 * b), (540 + s * 650, 2450), 190, 1.0, -s)
    bulle(img, 540, 380, "OH NON...", t, e, .8)
    return secoue(img, t, 14 + 30 * pic(a, 1, .25))
def v_explose(t, e, u):                    # la porte explose en morceaux 3D vers toi
    img = fond_couloir(t, 3.0 + 2.5 * u, champ=82)
    garde(img, 540, 1260 - 30 * u, 560 + 90 * u, "leve", "peur", t)
    d = ImageDraw.Draw(img); d.rectangle([44, 254, 90, 1700], fill=(58, 62, 66)); d.rectangle([990, 254, 1036, 1700], fill=(58, 62, 66)); d.rectangle([44, 254, 1036, 300], fill=(58, 62, 66))
    eclats3d(img, .05 + e * .72)
    bulle(img, 540, 420, "AAAH !", t, e - .25, 1.1)
    img = eclair_blanc(img, .85 * (1 - e / .12))
    return secoue(img, t, 6 + 40 * math.exp(-e * 4))
def v_fuite(t, e, u):                      # il s'enfuit, les bras en l'air
    c = marche(Cam(z=2.0 + 4.6 * u, y=.45, champ=90, lampe=.6, fond=20), t, 2.2)
    img = couloir(c, t, [(sp_garde(t * 2.4, "vole"), .25 * S(t * 7), 6.6 + 2.6 * u, 1.9)], flou_avant=.4)
    for s in (-1, 1): a = S(t * 13) * s; main_(img, (540 + s * (350 - 60 * a), 1430 - 250 * a), (540 + s * 700, 2450), 165, .1, -s)
    bulle(img, 560, 520, "AU SECOURS !", t, e, .95)
    oeil_hud(img, False, t)
    return secoue(lignes(img, t, .8), t, 14)
def v_crepe(t, e, u):                      # aplati comme une crêpe
    img = fond_couloir(t, 4.0, champ=80, tangage=-.34, v=0)
    T = .34; o = sec(e, u, T); q = vite(u, 0, T) ** 2
    if o < 0:
        ombre_sol(img, 540, 1330, 300, 80)
        poser(img, pantin(), (0, 0), (540, 1350), .82, 3 * S(t * 40))
    else:
        w = 1.65 + .12 * S(o * 30) * math.exp(-o * 4)
        poser(img, pantin(), (0, 0), (540, 1380), .86, 0, w, .25)
        etoiles(img, 540, 1060, t, 260)
        d = ImageDraw.Draw(img)
        for a in np.arange(-2.9, -.2, .34):
            R = 300 + 260 * (1 - math.exp(-8 * o))
            if o < .35: d.line([(540 + math.cos(a) * R, 1330 + S(a) * R * .55), (540 + math.cos(a) * (R + 90), 1330 + S(a) * (R + 90) * .55)], fill=(255, 250, 220), width=14)
    y = -200 + 1450 * q if o < 0 else 1250 - 1050 * vite(o, .05, .28)
    main_(img, (540, y), (560, y - 1300), 250, .05, 1)
    if o >= 0: bulle(img, 800, 800, "OUILLE !", t, o - .12, .9, -1)
    return secoue(img, t, 4 + (44 * math.exp(-o * 6) if o > 0 else 0))
def noir_lampe(img, x, y, r, k=.88):
    m = Image.new("L", (W // 4, H // 4), int(255 * k)); ImageDraw.Draw(m).ellipse([(x - r) / 4, (y - r * 1.15) / 4, (x + r) / 4, (y + r * 1.15) / 4], fill=0)
    img.paste((4, 5, 10), (0, 0), m.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)); return img
def lampe_torche(img, x, y, t, k=1.0):
    d = ImageDraw.Draw(img); d.rounded_rectangle([x - 70 * k, y - 60 * k, x + 70 * k, y + 60 * k], 20 * k, fill=(46, 48, 56), outline=(10, 10, 14), width=8)
    lueur(img, x, y, 260 * k, (255, 240, 180), 1.0); ImageDraw.Draw(img).ellipse([x - 44 * k, y - 38 * k, x + 44 * k, y + 38 * k], fill=(255, 250, 220))
def v_torche(t, e, u):                     # il coupe le courant de ta peur : sa lampe te garde figé
    img = fond_couloir(t, 2.2 + .5 * u, 1.0)
    garde(img, 560, 1560, 1080, "vise", "peur", t, eyek=1.7)
    x, y = 540 + 40 * S(t * 3), 1000 + 30 * S(t * 4)
    noir_lampe(img, 560, 800, 420, .82)
    lampe_torche(img, x + 20, 965, t, 1.2)
    for s in (-1, 1): main_(img, (540 + s * 370, 1450), (540 + s * 700, 2450), 140, .15, -s)
    bulle(img, 700, 1270, "JE TE VOIS !", t, e, .8, -1)
    oeil_hud(img, True, t)
    return secoue(img, t, 4)
def v_main(t, e, u):                       # une pichenette : sa main part avec la lampe
    T = .42; o = sec(e, u, T); tire = vite(u, .05, T)
    img = fond_couloir(t, 3.0, 2)
    k = 1.04; bx, by = 340, 1120; wx, wy = bx + .392 * GH * k, by - .05 * GH * k
    if o < 0:
        poser(img, pantin(), (0, .60), (bx, by), k, 0)
        lampe_torche(img, wx + 130, wy, t, .9)
        main_(img, (wx + 60, wy + 260 - 200 * vite(u, .2, T)), (1180, 2100), 170, 1 - vite(u, .32, T), -1)
    else:
        q = 1 - math.exp(-4 * o); hx, hy = wx + 20 + 60 * q, wy - 560 * q + 900 * max(0, o - .25) ** 2
        poser(img, pantin(("mainD",)), (0, .60), (bx - 50 * q, by), k, 7 * q + 3 * S(t * 33))
        ressort(img, (wx - 50 * q, wy + 10), (wx - 10 + 30 * S(o * 30), wy - 40), 5, 24)
        poser(img, pantin(seul="mainD"), (.45, .650), (hx - 30, hy), k, 540 * q)
        lampe_torche(img, hx + 90 * math.cos(o * 12), hy + 90 * S(o * 12), t, .9)
        main_(img, (wx + 120, wy + 60), (1180, 2100), 170, .0, -1)
        pop(img, wx, wy, o, 190); gouttes(img, wx, wy, o, 5, 12)
        bulle(img, 500, 520, "MA LAMPE !", t, o - .05, 1.0)
        noir_lampe(img, hx, hy + 300, 700, .5 * vite(o, .15, .6))
    img = eclair_blanc(img, .5 * (1 - o / .08) if 0 <= o < .08 else 0)
    return secoue(img, t, 6 + (30 * math.exp(-o * 8) if o > 0 else 8 * tire))
def v_accroche(t, e, u):                   # un garde s'accroche à ta jambe de béton
    img = fond_couloir(t, 2.6, champ=82, tangage=-.55, v=.5)
    tr = 14 * S(t * 33)
    garde(img, 640 + tr, 1640, 880, "bas", "peur", t, eyek=1.6)
    ims, d, P = calque(0, 0, W, H, 1, BETON)
    d.polygon([P(250, 1960), P(330, 760), P(560, 760), P(560, 1500), P(540, 1650), P(600, 1960)], fill=BETON)
    d.ellipse([*P(280, 1560), *P(640, 1760)], fill=BETON)
    d.line([P(440, 800), P(480, 1050), P(410, 1220), P(470, 1480)], fill=shade_of(BETON, .5), width=13); d.line([P(360, 900), P(330, 1350)], fill=(96, 138, 84), width=36)
    r = np.random.default_rng(8)
    for x, y, q in zip(r.uniform(350, 540, 90), r.uniform(800, 1700, 90), r.uniform(4, 11, 90)): d.ellipse([*P(x - q, y - q), *P(x + q, y + q)], fill=shade_of(BETON, .25))
    lumiere(d=(-.4, -.8), rim=(255, 232, 190), sh=(22, 24, 34), ks=.7, kr=.45, cast=.4, co=(16, 20)); relief(img, ims, 0, 0, 900, 1)
    d = ImageDraw.Draw(img)
    for y, x1 in ((1240, 330), (1390, 300)):              # ses deux bras enroulés autour de ta jambe
        limb(d, [(700 + tr, y - 40), (540 + tr, y), (x1 + tr, y - 16)], 92, (20, 24, 30)); limb(d, [(700 + tr, y - 40), (540 + tr, y), (x1 + tr, y - 16)], 74, (52, 62, 72))
        d.ellipse([x1 - 62 + tr, y - 70, x1 + 40 + tr, y + 36], fill=(240, 240, 236), outline=(20, 24, 30), width=8)
    bulle(img, 540, 500, "PITIÉ, NON !", t, e, 1.0)
    main_(img, (880, 1030 + 130 * vite(u, .2, 1)), (1180, 300), 150, .1, -1)
    return secoue(img, t, 9)
def v_jambe(t, e, u):                      # tu tires sur sa botte : sa jambe se décroche
    T = .46; o = sec(e, u, T); tire = vite(u, .04, T)
    img = fond_couloir(t, 3.0, 3, tangage=-.2)
    k = 1.05; bx, by = 540 + 9 * S(t * 45) * (o < 0), 1020; q = 1 - math.exp(-6 * o) if o > 0 else 0
    hx, hy = bx - .062 * GH * k, by
    if o < 0:
        poser(img, pantin(), (-.062, .385), (hx, hy), k, 5 * S(t * 9), ky=1.0 + .05 * tire)
        jx, jy = hx, hy
    else:
        poser(img, pantin(("jambeG",)), (-.062, .385), (hx + 70 * q, hy - 150 * q), k, -14 * q + 4 * S(t * 27))
        jx, jy = hx - 90 * q, hy + 190 * q
        ressort(img, (hx + 70 * q, hy - 150 * q), (hx + 40 + 34 * S(o * 30), hy + 30), 6, 30)
        poser(img, pantin(seul="jambeG"), (-.062, .385), (jx, jy), k, -24 * q)
    main_(img, (jx - 30 - 40 * q, jy + .30 * GH * k), (-80, 2300), 150, vite(u, 0, .12), 1)
    main_(img, (bx + 190 + 70 * q, by - .23 * GH * k - 150 * q), (1200, 1700), 140, 1.0, -1)
    if o > 0:
        pop(img, hx, hy, o, 230); gouttes(img, hx, hy, o, 6, 15)
        bulle(img, 540, 430, "MA JAMBE !", t, o - .05, .95)
    else: oeil_hud(img, False, t)
    img = eclair_blanc(img, .5 * (1 - o / .08) if 0 <= o < .08 else 0)
    return secoue(img, t, 6 + (32 * math.exp(-o * 8) if o > 0 else 10 * tire))
def v_chef(t, e, u):                       # le chef tient ses paupières avec ses doigts
    img = fond_couloir(t, 3.4, 8)
    visage(img, 540, 920 + 7 * S(t * 37), .9 + .12 * u, 0, t, doigts=True, rougi=1.0)
    bulle(img, 540, 1420, "JE CLIGNE PAS !", t, e, .9)
    oeil_hud(img, True, t)
    return secoue(img, t, 6)
def v_larme(t, e, u):                      # ses yeux piquent… il pleure, il cligne
    img = fond_couloir(t, 3.4, 8)
    k = vite(u, .42, .7); visage(img, 540, 920, 1.05, k, t, larme=True, rougi=1.0)
    bulle(img, 540, 1430, "PITIÉ...", t, e, .9)
    oeil_hud(img, k < .6, t)
    return secoue(img, t, 3 + 5 * k)
def v_moitie(t, e, u):                     # tu le sépares en deux, comme une poupée
    T = .44; o = sec(e, u, T); tire = vite(u, .04, T)
    img = fond_couloir(t, 3.4, 2.5)
    k = 1.0; bx, by = 540 + 10 * S(t * 49) * (o < 0), 1010; q = 1 - math.exp(-5 * o) if o > 0 else 0
    hy, by2 = by - 50 * tire - 250 * q, by + 50 * tire + 230 * q
    if o > 0:
        ressort(img, (bx + 70 * q, hy), (bx + 40 + 30 * S(o * 30), hy + 190), 6, 40)
        ressort(img, (bx - 70 * q, by2), (bx - 40 + 30 * S(o * 26), by2 - 190), 6, 40)
    if o < 0: poser(img, pantin(), (0, .52), (bx, by), k, 3 * S(t * 31), ky=1.0 + .12 * tire)
    else:
        poser(img, pantin(("bas",)), (0, .52), (bx + 80 * q, hy), k, -14 * q + 3 * S(t * 31))
        poser(img, pantin(("haut",)), (0, .52), (bx - 80 * q, by2), k, 12 * q)
    main_(img, (bx + 80 * q + 190, hy - 130), (1220, 1500), 160, vite(u, 0, .12), -1)
    main_(img, (bx - 80 * q - 130, by2 + 110), (-140, 2250), 165, vite(u, 0, .12), 1)
    if o > 0:
        pop(img, bx, by, o, 300); gouttes(img, bx, by, o, 8, 21)
        bulle(img, 330, 520, "HÉ, MES JAMBES !", t, o - .05, .8)
    else: oeil_hud(img, False, t)
    img = eclair_blanc(img, .6 * (1 - o / .08) if 0 <= o < .08 else 0)
    return secoue(img, t, 6 + (38 * math.exp(-o * 8) if o > 0 else 11 * tire))
def v_sapin(t, e, u):                      # il ne reste que le sapin : et le dernier garde qui s'y accroche
    img = fond_couloir(t, 3.0 + 1.2 * u, 1.0, champ=80)
    img = assombrir(img, .45)
    sapin(img, 540, 1500, 920, t)
    garde(img, 830 + 8 * S(t * 30), 1530, 640, "prie", "peur", t, eyek=1.7)
    for s in (-1, 1): main_(img, (540 + s * 390, 1460), (540 + s * 700, 2450), 140, .2, -s)
    bulle(img, 650, 640, "C'EST NOËL !", t, e, .8)
    oeil_hud(img, True, t)
    return cam(img, t, 1.02 + .08 * u, (540, 900), 2)
def v_prise(t, e, u):                      # tu arraches la guirlande : noir total
    T = .40; o = sec(e, u, T)
    img = fond_couloir(t, 4.2, 1.0, champ=80)
    img = assombrir(img, .5)
    sapin(img, 540, 1500, 920, t, o < 0)
    d = ImageDraw.Draw(img); k = vite(u, .06, T); hx, hy = 250 - 120 * k, 1240 + 140 * k
    d.line([(540, 1470), (430, 1560), (hx + 60, hy + 40), (hx, hy)], fill=(20, 90, 50), width=20, joint="curve")
    if o >= 0:
        lueur(img, 430, 1540, 240, (255, 230, 140), max(0, 1 - o * 3))
        img = assombrir(img, .90 * vite(o, 0, .18), (3, 4, 12))
    main_(img, (hx, hy), (-120, 2350), 165, vite(u, 0, .12), 1)
    d = ImageDraw.Draw(img)
    if o > .15:                                           # dans le noir : deux yeux qui cherchent
        for s in (-1, 1):
            X, Y = 800 + s * 62 + 30 * S(t * 9), 1000
            if int(t * 4) % 5: d.ellipse([X - 40, Y - 48, X + 40, Y + 48], fill=(246, 250, 255)); d.ellipse([X - 14 + 14 * S(t * 7), Y - 14, X + 14 + 14 * S(t * 7), Y + 14], fill=(10, 10, 16))
        bulle(img, 660, 720, "OÙ IL EST ?!", t, o - .2, .85)
        oeil_hud(img, False, t)
    return secoue(img, t, 5 + 24 * pic(u, T + .05, .1))
def v_dehors(t, e, u):                     # dehors, il neige : plus personne ne te voit
    img = nuit()
    for s in (-1, 1): a = S(t * 4.5) * s; main_(img, (540 + s * (370 - 20 * a), 1470 - 90 * a), (540 + s * 700, 2450), 165, .15, -s)
    neige2d(img, t)
    oeil_hud(img, False, t)
    return cam(img, t, 1.03 + .12 * E(u), (540, 800), 2)
def v_ville(t, e, u):                      # option A : la ville, ses fenêtres allumées
    img = nuit()
    garde(img, 540, 1560, 620, "peur", "peur", t)
    main_(img, (300 + 120 * u, 1390), (-80, 2350), 165, .3, 1)
    neige2d(img, t)
    return cam(img, t, 1.04 + .2 * E(u), (540, 1150), 2)
def v_096(t, e, u):                        # option B : la cellule de SCP-096
    img = porte(Image.new("RGB", (W, H), (30, 36, 40)), hublot=False, bosse=.25 + .3 * pic(S(t * 9), 1, .3), t=t)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([250, 790, 830, 1000], 24, fill=(232, 226, 210), outline=(20, 20, 24), width=10); d.text((540, 862), "SCP-096", font=police(108), fill=(20, 20, 24), anchor="mm")
    d.text((540, 958), TL("NE PAS REGARDER"), font=police(40), fill=(150, 30, 30), anchor="mm")
    d.rounded_rectangle([360, 1060, 720, 1150], 20, fill=(8, 10, 14))
    for x in (470, 610): lueur(img, x, 1105, 60, (235, 245, 255), .9); ImageDraw.Draw(img).ellipse([x - 16, 1092, x + 16, 1118], fill=(250, 252, 255))
    main_(img, (850 - 120 * vite(u, 0, .6), 1330), (1180, 2350), 165, .15, -1)
    return secoue(img, t, 5 + 12 * pic(S(t * 9), 1, .3))
def v_choix(t, e, u):                      # pendant le décompte : devant toi, les deux chemins
    g = une_fois("chg", lambda: nuit()); dr = v_096(t, e, .8)
    img = g.copy(); d2 = Image.new("RGB", (W, H), (30, 36, 40)); d2.paste(dr.resize((int(W * .72), int(H * .72)), Image.LANCZOS), (420, 270)); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(600, 0), (W, 0), (W, H), (480, H)], fill=255); img.paste(d2, (0, 0), m)
    ImageDraw.Draw(img).line([(600, 0), (480, H)], fill=(255, 214, 60), width=18)
    neige2d(img, t, 60)
    return secoue(img, t, 4)
def v_cta1(t, e, u):
    img = v_dehors(t, e, .3 + .5 * u); return img
def v_cta2(t, e, u): return v_096(t, e, .9)

LUT = [min(255, int(255 * (v / 255) ** .80)) for v in range(256)] * 3
PLAN_CHOIX = 19
SHOTS = {0: [(0, v_bras), (.62, v_brandi)], 1: [(0, v_fige), (.52, v_yeux)], 2: [(0, v_cligne), (.30, v_tete)],
         3: [(0, v_tirs), (.55, v_tirs_gros)], 4: [(0, v_boucliers)], 5: [(0, v_bouclier)], 6: [(0, v_porte_ferme), (.36, v_hublot), (.66, v_dos)],
         7: [(0, v_dos)], 8: [(0, v_poings), (.34, v_explose)], 9: [(0, v_fuite), (.45, v_crepe)], 10: [(0, v_torche)], 11: [(0, v_main)],
         12: [(0, v_accroche)], 13: [(0, v_accroche), (.36, v_jambe)], 14: [(0, v_chef), (.55, v_larme)], 15: [(0, v_moitie)], 16: [(0, v_sapin)],
         17: [(0, v_sapin), (.45, v_prise)], 18: [(0, v_dehors)],
         19: [(0, v_ville), (.30, v_096), (.60, v_choix)], 20: [(0, v_cta1), (.55, v_cta2)]}
DEC, PARLANTS, CHOIX_ANIME = {}, (), True
ICONES = {"A": (19, .12), "B": (19, .45)}
CAMERA = {f.__name__: [(0, 1.03, 540, 960, "c")] for f in (v_fige,)}
CAMERA.update({n: [(0, 1.03, 540, 960, "c")] for n in range(22)})
def fond(n): return Image.new("RGB", (W, H))
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u); im = (f or v_cta1)(t, el, ul).convert("RGB"); return im.point(LUT)
