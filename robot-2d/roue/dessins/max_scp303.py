# « Monstre 3D » : SCP-303, le Portier. Le gardien de nuit raconte, enfermé dans son poste.
# Chaque nuit, derrière la vitre de la porte, il est plus près. La 4e nuit, la vitre est embuée… de SON côté. Monstre 3D : fiche « pale », teinte brun-rouge (lore).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from max_nuits import *
from max_nuits import _M, _police, garde1
from PIL import ImageFont, ImageFilter, ImageDraw, Image
from langue import L as TL
import m3d as M3
MONSTRE = "pale"
ROUX = (.86, .56, .46)                                   # SCP-303 : peau brun-rouge
def tein(k): return tuple(a * k for a in ROUX)
def m3d(plan, i, h, col=None): return M3.image(MONSTRE, plan, i, h, col)
def fondu_bas(s, k=.28):     # le bas du rendu 3D s'efface doucement (pas de coupe nette)
    a = np.asarray(s).astype(np.float32).copy(); n = int(a.shape[0] * k); a[-n:, :, 3] *= np.linspace(1, 0, n)[:, None]; return Image.fromarray(a.astype(np.uint8), "RGBA")
DX0, DY0, DX1 = 170, 170, 910                            # la porte du poste de garde
FX0, FY0, FX1, FY1 = 290, 320, 790, 990                  # sa vitre (verre armé)
UNI, PEAU, CHEV, CASQ = (44, 60, 104), (204, 150, 116), (40, 28, 24), (30, 38, 70)
ACIER = (92, 112, 108)


# ================= le couloir, derrière la vitre =================
def _couloir():
    im = Image.new("RGB", (W, H), (30, 34, 36)); d = ImageDraw.Draw(im); vx, vy = 540, 610
    d.polygon([(0, 0), (W, 0), (640, 520), (440, 520)], fill=(46, 50, 50))                                       # plafond
    d.polygon([(0, 0), (440, 520), (440, 700), (0, H)], fill=(70, 78, 74)); d.polygon([(W, 0), (640, 520), (640, 700), (W, H)], fill=(62, 70, 66))   # murs
    d.polygon([(0, H), (440, 700), (640, 700), (W, H)], fill=(58, 60, 56))                                        # sol
    for k in range(1, 12):                                                                                         # dalles du sol
        v = (k / 12) ** 2; y = 700 + (H - 700) * v; d.line([(440 - 440 * v, y), (640 + 440 * v, y)], fill=(46, 48, 44), width=max(2, int(6 * v)))
    for a in (-2, -1, 0, 1, 2, 3): d.line([(540 + a * 34, 700), (540 + a * 300, H)], fill=(46, 48, 44), width=4)
    d.line([(0, 1290), (440, 655)], fill=(170, 150, 60), width=14); d.line([(W, 1290), (640, 655)], fill=(170, 150, 60), width=14)   # bande jaune
    for k in range(1, 7):                                                                                          # néons du plafond
        v = (k / 7) ** 1.6; y = 520 * (1 - v); w = 100 * (1 - v) + 14; d.rectangle([540 - w, y - 6 - 10 * (1 - v), 540 + w, y + 6], fill=(150, 160, 150) if k % 2 else (60, 66, 64))
    d.rectangle([440, 520, 640, 700], fill=(16, 18, 20)); d.rectangle([440, 520, 520, 700], fill=(54, 60, 58))      # au fond : un angle sombre
    for k in (.25, .55):                                                                                           # portes de côté
        x0 = 440 * (1 - k); y0 = 520 * (1 - k) + 130 * k; y1 = 700 + (H - 700) * k * .9; d.polygon([(x0 - 40 * k, y0 + 60 * k), (x0 + 30, y0 + 80 * k + 30), (x0 + 30, y1 - 90 * k), (x0 - 40 * k, y1)], fill=(44, 50, 52))
    d.rectangle([430, 372, 650, 418], fill=(36, 40, 40)); d.line([(470, 340), (470, 372)], fill=(36, 40, 40), width=4); d.line([(610, 340), (610, 372)], fill=(36, 40, 40), width=4); d.text((540, 395), TL("SECTEUR 303"), font=_police(30), fill=(214, 196, 96), anchor="mm")
    return im
def _alarme(img, t, a=.35):                     # lumière rouge qui tourne au fond du couloir
    k = .5 + .5 * math.sin(t * 6); lueur(img, 600, 480, 160, (255, 40, 30), a * k)
def _chariot(img):                              # un chariot de linge, au milieu du couloir
    d = ImageDraw.Draw(img); d.polygon([(470, 860), (720, 860), (700, 1010), (490, 1010)], fill=(120, 130, 140)); d.rectangle([470, 846, 720, 866], fill=(160, 170, 176)); [d.line([(x, 866), (x - 8 + (x - 595) * .05, 1010)], fill=(96, 104, 112), width=5) for x in range(490, 720, 34)]
    d.polygon([(480, 830), (560, 800), (640, 822), (710, 806), (712, 850), (478, 852)], fill=(200, 204, 210)); [d.ellipse([x - 16, 1006, x + 16, 1038], fill=(20, 20, 24)) for x in (500, 690)]
def buee(img, k, cx=540, cy=650, r=None, seed=1):
    """vitre embuée : k = 0 à 1 ; r = rayon d'une tache de buée (sinon toute la vitre)"""
    if k <= .01: return img
    box = (FX0, FY0, FX1, FY1); zone = img.crop(box).filter(ImageFilter.GaussianBlur(16)); voile = Image.blend(zone, Image.new("RGB", zone.size, (176, 186, 186)), .55)
    m = Image.new("L", zone.size, 0); q = ImageDraw.Draw(m)
    if r: q.ellipse([cx - FX0 - r, cy - FY0 - r * .8, cx - FX0 + r, cy - FY0 + r * .8], fill=int(255 * k)); m = m.filter(ImageFilter.GaussianBlur(r * .3))
    else: m = Image.new("L", zone.size, int(255 * min(1, k)))
    img.paste(voile, (FX0, FY0), m); d = ImageDraw.Draw(img, "RGBA"); rr = np.random.default_rng(seed)
    for _ in range(int(10 * k)): x = rr.uniform(FX0 + 20, FX1 - 20); y = rr.uniform(FY0 + 60, FY1 - 120); l = rr.uniform(40, 140); d.line([(x, y), (x + 2, y + l)], fill=(120, 130, 132, 120), width=5)      # gouttes qui coulent
    return img


# ================= le poste de garde : mur, porte, vitre, traits =================
def _mur(d):
    for y in range(0, H, 90):
        for x in range(-90 * ((y // 90) % 2), W, 180): d.rectangle([x + 4, y + 4, x + 176, y + 86], fill=(106, 112, 96))
def _porte():
    im = Image.new("RGB", (W, H), (96, 102, 88)); d = ImageDraw.Draw(im); _mur(d); ims, d, _ = calque(0, 0, W, H, 1.0, ACIER)
    d.rectangle([DX0 - 50, DY0 - 50, DX1 + 50, H], fill=(70, 74, 70)); d.rectangle([DX0, DY0, DX1, H], fill=ACIER)
    d.rectangle([FX0 - 34, FY0 - 34, FX1 + 34, FY1 + 34], fill=shade_of(ACIER, .25)); d.rectangle([DX0 + 60, 1240, DX1 - 60, 1880], outline=shade_of(ACIER, .2), width=12)
    d.rounded_rectangle([780, 1180, 830, 1290], 14, fill=(150, 150, 140)); d.rounded_rectangle([640, 1214, 820, 1256], 20, fill=(178, 176, 164))          # la poignée
    d.rectangle([360, 1700, 720, 1800], fill=(200, 190, 70)); d.text((540, 1750), TL("SORTIE"), font=_police(64), fill=(30, 30, 30), anchor="mm")
    lumiere(d=(-.25, -.9), rim=(200, 220, 200), sh=(14, 18, 20), ks=.7, kr=.45, cast=.5, co=(10, 18)); relief(im, ims, 0, 0, 1500, 1.0)
    m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).rectangle([FX0, FY0, FX1, FY1], fill=0); return im, m
def _grille(img):          # le treillis du verre armé + reflet
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(FX0, FX1 + 1, 50): d.line([(x, FY0), (x, FY1)], fill=(190, 200, 196, 46), width=2)
    for y in range(FY0, FY1 + 1, 50): d.line([(FX0, y), (FX1, y)], fill=(190, 200, 196, 46), width=2)
    d.polygon([(620, FY0), (700, FY0), (440, FY1), (360, FY1)], fill=(220, 236, 230, 16))
def traits(img, n, u):     # les traits au feutre rouge sur la porte, sous la vitre
    d = ImageDraw.Draw(img); r = np.random.default_rng(5); y0, y1 = FY1 + 70, FY1 + 160
    for i in range(n):
        k = 1 if i < n - 1 else E(min(1, u)); x = FX0 + 20 + i * 58; a, b = r.uniform(-6, 6, 2); p, q = (x + a, y0), (x + b, y1); q = lerp(p, q, k); d.line([(p[0] + 3, p[1] + 3), (q[0] + 3, q[1] + 3)], fill=(40, 20, 20), width=11); d.line([p, q], fill=(214, 40, 44), width=9)
def porte(t, nuit, un, qui=None, i=0, h=0, x=0, bas=0, teinte=None, fond=None, flou_=0.0):
    """nuit = nombre de traits ; un = temps depuis le début de la nuit ; monstre 3D dans le couloir"""
    img = une_fois("couloir", _couloir).copy(); _alarme(img, t)
    if fond: fond(img)
    if qui:
        s = m3d(qui, i, h, teinte)
        if qui == "debout": ombre_sol(img, x, bas - h * .03, h * .2, h * .035, .55)
        img.paste(s, (int(x - s.width / 2), int(bas - s.height)), s)
    return img
def finir(img, t, nuit, un, voile=0.0, tache=None):
    if tache: img = buee(img, tache[0], tache[1], tache[2], tache[3])
    img = buee(img, voile); _grille(img); p, m = garde1("porte", _porte); img.paste(p, (0, 0), m); traits(img, nuit, un / .12)
    if un < .16: img = Image.blend(img, Image.new("RGB", (W, H), (210, 214, 200)), .85 * (1 - un / .16))     # une nuit passe
    return img


# ================= le gardien, à plat =================
def gardien(img, x, y, k, peur, t, bouche=None):     # de face : uniforme bleu, casquette, talkie sur la poitrine
    y += 4 * S(t * 2.2) * k + 4 * peur * S(t * 31) * k; x += 3 * peur * S(t * 27) * k; ims, d, _ = calque(0, 0, W, H, 1.0, PEAU); q = lambda a, b: (x + a * k, y + b * k)
    d.rounded_rectangle([*q(-300, 190), *q(300, 1100)], int(130 * k), fill=UNI); d.polygon([q(-110, 180), q(0, 300), q(110, 180)], fill=(196, 206, 220)); d.polygon([q(-30, 200), q(30, 200), q(14, 420), q(-14, 420)], fill=(26, 30, 50))
    d.rounded_rectangle([*q(120, 280), *q(230, 340)], int(10 * k), fill=(214, 186, 90)); d.rounded_rectangle([*q(-240, 270), *q(-140, 450)], int(18 * k), fill=(30, 30, 34)); d.line([q(-160, 270), q(-160, 200)], fill=(30, 30, 34), width=max(3, int(14 * k)))
    d.rectangle([*q(-62, 100), *q(62, 200)], fill=shade_of(PEAU, .2)); [d.ellipse([*q(s * 150 - 30, -30), *q(s * 150 + 30, 50)], fill=shade_of(PEAU, .1)) for s in (-1, 1)]; d.ellipse([*q(-148, -170), *q(148, 160)], fill=PEAU)
    d.chord([*q(-160, -250), *q(160, -40)], 180, 360, fill=CASQ); d.polygon([q(-160, -150), q(170, -150), q(240, -110), q(-150, -110)], fill=shade_of(CASQ, .3)); d.ellipse([*q(-30, -230), *q(30, -170)], fill=(214, 186, 90))
    for s in (-1, 1):
        ex, ey = x + s * 62 * k, y - 22 * k; h = (20 + 22 * peur) * k; d.ellipse([ex - 32 * k, ey - h, ex + 32 * k, ey + h], fill=(248, 244, 236)); r = (14 - 5 * peur) * k; py = ey + 10 * k * (1 - peur); d.ellipse([ex - r, py - r, ex + r, py + r], fill=(30, 20, 18))
        d.line([(ex - 40 * k, ey - (58 + 18 * peur) * k - s * 14 * peur * k), (ex + 40 * k, ey - (58 + 18 * peur) * k + s * 14 * peur * k)], fill=CHEV, width=max(3, int(14 * k)))
    d.polygon([q(-12, -6), q(14, -6), q(22, 40), q(-18, 40)], fill=shade_of(PEAU, .16)); [d.line([q(s * 120, 40 + j * 20), q(s * 60, 70 + j * 24)], fill=shade_of(PEAU, .3), width=max(2, int(5 * k))) for s in (-1, 1) for j in range(2)]   # barbe de 4 jours
    m = (6 + 28 * peur if bouche is None else bouche) * k; d.ellipse([x - 32 * k, y + 105 * k - m, x + 32 * k, y + 105 * k + m], fill=(70, 22, 26))
    if peur < .3 and bouche is None: d.arc([*q(-50, 76), *q(50, 126)], 20, 160, fill=(70, 22, 26), width=max(3, int(9 * k)))
    lumiere(d=(-.35, -.75), rim=(200, 220, 210), sh=(14, 16, 24), ks=.8, kr=.8, cast=.4, co=(14, 20)); relief(img, ims, 0, 0, 900 * k, 1.0)
def gardien_dos(img, x, y, k, t, main=0.0, tire=0.0):    # de dos, devant la porte ; main = il tend le bras vers la poignée
    ims, d, _ = calque(0, 0, W, H, 1.0, UNI); q = lambda a, b: (x + a * k, y + b * k + 3 * S(t * 2) * k)
    if main > 0: hx, hy = lerp((x + 200 * k, y + 500 * k), (730, 1236), main); hx += tire * 10 * S(t * 40); d.line([q(170, 220), ((x + 170 * k + hx) / 2 + 40 * k, (y + 220 * k + hy) / 2 + 30 * k), (hx, hy)], fill=UNI, width=int(86 * k), joint="curve"); d.ellipse([hx - 46 * k, hy - 40 * k, hx + 46 * k, hy + 44 * k], fill=PEAU)
    d.rounded_rectangle([*q(-200, 110), *q(200, 900)], int(110 * k), fill=UNI); [d.line([q(a, 150), q(a, 900)], fill=shade_of(UNI, .3), width=max(3, int(11 * k))) for a in (-120, 120)]; d.rectangle([*q(-50, 50), *q(50, 150)], fill=PEAU); [d.ellipse([*q(e * 138 - 26, -36), *q(e * 138 + 26, 38)], fill=PEAU) for e in (-1, 1)]
    d.ellipse([*q(-140, -165), *q(140, 100)], fill=CHEV); d.chord([*q(-152, -230), *q(152, -40)], 180, 360, fill=CASQ); d.rectangle([*q(-152, -136), *q(152, -110)], fill=shade_of(CASQ, .3))
    d.text(q(0, 400), TL("SÉCURITÉ"), font=_police(int(60 * k)), fill=(220, 214, 160), anchor="mm")
    lumiere(d=(0, -.95), rim=(200, 220, 210), sh=(12, 14, 26), ks=.8, kr=.8, cast=.4, co=(0, 18)); relief(img, ims, 0, 0, 900 * k, 1.0)


# ================= la porte, nuit après nuit =================
def _resp(t): return 6 - abs(int(t * 8) % 12 - 6)
def _angle(img):            # le mur du fond repasse devant lui : on n'en voit qu'un bout (il ne se montre jamais en entier)
    d = ImageDraw.Draw(img); d.rectangle([440, 500, 590, 700], fill=(54, 60, 58)); d.line([(590, 500), (590, 700)], fill=(90, 98, 94), width=4)
def v_n1(t, e, u):          # 1re nuit : au bout du couloir, à moitié caché par l'angle
    img = porte(t, 1, e, "debout", _resp(t), 230, 620, 712, tein(.42)); _angle(img); img = finir(img, t, 1, e); gardien_dos(img, 540, 1560, .92, t); return zoomer(img, 1 + .10 * u, 700)
def v_n2(t, e, u):          # 2e nuit : au milieu, derrière le chariot
    img = porte(t, 2, e, "debout", _resp(t), 560, 620, 1000, tein(.62)); _chariot(img); img = finir(img, t, 2, e); gardien_dos(img, 470, 1580, .92, t, vite(u, .45, .8), vite(u, .7, 1)); return zoomer(img, 1 + .08 * u, 800)
def v_n3(t, e, u):          # 3e nuit : collé à la vitre, sa main à plat, la buée autour
    img = porte(t, 3, e, "vitre", e * 13, 1150, 560, 1180, tein(.86)); img = finir(img, t, 3, e, 0, (.55 + .3 * u, 520, 760, 260)); gardien(img, 540, 1420, .9, .95, t); return secoue(zoomer(img, 1 + .14 * u, 820), t, 4 * u)
def v_n4(t, e, u):          # 4e nuit : la vitre toute blanche ; plus un bruit ; il sourit
    img = porte(t, 4, e); img = finir(img, t, 4, e, .92); gardien(img, 540, 1440, .9, .15 * (1 - u), t); return zoomer(img, 1 + .10 * E(u), 900)
def v_poignee(t, e, u):     # 1er plan : il tire la poignée… derrière la vitre embuée, une forme rouge qui respire
    img = porte(t, 0, 1, "vitre", 4 + e * 6, 1150, 560, 1180, tein(.70)); f = .55 + .25 * S(t * 3); img = finir(img, t, 0, 1, f); gardien_dos(img, 400, 1500, 1.0, t, E(min(1, u * 3)), 1.0)
    return secoue(zoomer(img, 1.04 + .12 * E(u), 900), t, 7 + 9 * pic(u, .5, .2))


# ================= dans le poste : bureau, écrans morts, casier =================
def _poste(ouvert=0.0):
    im = Image.new("RGB", (W, H), (90, 96, 82)); d = ImageDraw.Draw(im); _mur(d); ims, d, _ = calque(0, 0, W, H, 1.0, (110, 120, 120))
    c = (96, 110, 120); d.rectangle([330, 380, 750, 1460], fill=(70, 80, 86)); w = 420 * (1 - .55 * ouvert); d.rectangle([330, 380, 750, 1460], fill=(8, 8, 10))
    d.polygon([(330, 380), (330 + w, 380 - 30 * ouvert), (330 + w, 1460 + 30 * ouvert), (330, 1460)], fill=c); [d.line([(360, 440 + j * 22), (330 + w * .8, 440 + j * 22)], fill=shade_of(c, .4), width=8) for j in range(5)]; d.rounded_rectangle([330 + w * .86, 860, 330 + w * .92, 980], 6, fill=(190, 190, 180))
    d.text((330 + w * .45, 640), "303", font=_police(70), fill=(230, 230, 220), anchor="mm")
    d.rectangle([0, 1440, W, H], fill=(70, 66, 58)); d.rectangle([-20, 1330, 400, 1400], fill=(110, 80, 56)); d.rectangle([20, 1400, 70, 1700], fill=(90, 64, 46))
    for x0, y0 in ((40, 1100), (210, 1130)): d.rectangle([x0, y0, x0 + 150, y0 + 120], fill=(30, 32, 34)); d.rectangle([x0 + 12, y0 + 12, x0 + 138, y0 + 108], fill=(16, 22, 20)); d.rectangle([x0 + 60, y0 + 120, x0 + 90, 1330], fill=(30, 32, 34))
    lumiere(d=(-.3, -.85), rim=(210, 226, 210), sh=(12, 14, 18), ks=.7, kr=.45, cast=.5, co=(12, 18)); relief(im, ims, 0, 0, 1500, 1.0); return im
def v_casier(ouv):          # le casier derrière lui grince… il ne se retourne pas
    def f(t, e, u):
        o = ouv + .05 * E(u); img = garde1(("poste", round(o, 2)), lambda: _poste(o)).copy(); lueur(img, 140, 1180, 260, (90, 140, 110), .15); d = ImageDraw.Draw(img); [d.line([(55, 1125 + j * 18), (185, 1125 + j * 18)], fill=(40, 70, 60), width=3) for j in range(int(t * 40) % 5)]
        gardien(img, 760, 1460, .78, .1 + .2 * u, t); return zoomer(img, 1.02 + .10 * E(u), 1000)
    return f
def v_derriere(t, e, u):    # il souffle, soulagé… dans le casier ouvert derrière lui, le Portier sort du noir
    img = garde1("poste1", lambda: assombrir(_poste(1.0), .25)).copy(); k = E(min(1, u / .35)); s = m3d("derriere", e * 12, 1650); a = np.asarray(s).astype(np.float32).copy(); a[..., :3] *= np.array(tein(.10 + .95 * k)); s = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"); img.paste(s, (int(540 - s.width / 2), 0), s)
    gardien(img, 540, 1400, 1.0, .15 + .8 * vite(u, .55, .8), t); lueur(img, 1000, 1500, 500, (200, 230, 210), .18); img = zoomer(img, 1.0 + .14 * E(u), 820); return secoue(img, t, 14 * pic(u, .74, .14))
def v_gros(t, e, u):        # son visage au-dessus de mon épaule, la bouche s'ouvre trop grand
    img = garde1("poste1", lambda: assombrir(_poste(1.0), .25)).copy(); img = assombrir(flou(img, 6), .3); s = fondu_bas(m3d("gros", e * 10, 1280, tein(1.0))); img.paste(s, (int(620 - s.width / 2), 60), s); gardien(img, 420, 1440, .95, 1.0, t); return secoue(zoomer(img, 1.0 + .08 * E(u), 1000), t, 4 + 10 * pic(u, .5, .2))


# ================= les petits plans de la version longue =================
def _main(d, x, y, k=1.0, doigt=False):          # sa main et sa manche bleue, qui montent du bas
    d.line([(x + 40 * k, y + 60 * k), (x + 300 * k, y + 560 * k), (x + 380 * k, H + 200)], fill=UNI, width=int(200 * k), joint="curve"); d.ellipse([x - 20 * k, y - 10 * k, x + 190 * k, y + 200 * k], fill=PEAU)
    if doigt: d.rounded_rectangle([x - 20 * k, y - 170 * k, x + 30 * k, y + 40 * k], int(24 * k), fill=PEAU)
    else: [d.rounded_rectangle([x - 10 + j * 44 * k, y - 60 * k + j * 8, x + 32 * k + j * 44 * k, y + 80 * k + j * 12], int(20 * k), fill=PEAU) for j in range(4)]
def _gros_porte():
    im = Image.new("RGB", (W, H), ACIER); ims, d, _ = calque(0, 0, W, H, 1.0, ACIER); d.rectangle([0, 0, W, 420], fill=shade_of(ACIER, .25)); d.rectangle([0, 0, W, 380], fill=(160, 172, 170)); lumiere(d=(-.3, -.8), rim=(200, 220, 210), sh=(14, 16, 20), ks=.7, kr=.5, cast=.5, co=(12, 18)); relief(im, ims, 0, 0, 1500, 1.0)
    im.paste(Image.new("RGB", (W, 380), (150, 160, 158)).filter(ImageFilter.GaussianBlur(4)), (0, 0)); return im
def traits_gros(n):         # gros plan : le feutre rouge trace le trait de la nuit
    def f(t, e, u):
        img = une_fois("grosporte", _gros_porte).copy(); d = ImageDraw.Draw(img); r = np.random.default_rng(5)
        for i in range(n):
            k = 1 if i < n - 1 else E(min(1, u / .45)); x = 230 + i * 170; a, b = r.uniform(-16, 16, 2); p, q = (x + a, 640), (x + b, 1200); q = lerp(p, q, k); d.line([p, q], fill=(214, 40, 44), width=34)
        q = (230 + (n - 1) * 170, 640 + 560 * E(min(1, u / .45))); ims, d, _ = calque(0, 0, W, H, 1.0, PEAU)
        d.line([(q[0] + 60, q[1] + 60), (q[0] + 330, q[1] + 520), (q[0] + 420, H + 100)], fill=UNI, width=200, joint="curve"); d.polygon([(q[0] - 10, q[1]), (q[0] + 20, q[1] - 14), (q[0] + 90, q[1] + 110), (q[0] + 50, q[1] + 130)], fill=(200, 40, 40)); d.ellipse([q[0] + 10, q[1] + 40, q[0] + 210, q[1] + 240], fill=PEAU); [d.rounded_rectangle([q[0] + 30 + j * 40, q[1] + 10 + j * 10, q[0] + 70 + j * 40, q[1] + 130 + j * 20], 18, fill=PEAU) for j in range(4)]
        lumiere(d=(-.3, -.8), rim=(200, 220, 210), sh=(14, 16, 24), ks=.8, kr=.8, cast=.5, co=(14, 22)); relief(img, ims, 0, 0, 900, 1.0)
        d = ImageDraw.Draw(img); d.text((540, 1480), TL(f"NUIT {n}"), font=_police(120), fill=(214, 40, 44), anchor="mm"); return zoomer(img, 1.02 + .06 * u, 900)
    return f
def v_main(t, e, u):        # gros plan : sa main sur la poignée, figée, elle tremble ; elle n'appuie pas
    img = une_fois("grosporte", _gros_porte).copy(); ims, d, _ = calque(0, 0, W, H, 1.0, (170, 170, 160)); d.rounded_rectangle([780, 700, 900, 1060], 30, fill=(150, 150, 140)); d.rounded_rectangle([200, 800, 880, 920], 56, fill=(184, 182, 170)); lumiere(d=(-.3, -.8), rim=(220, 230, 220), sh=(14, 16, 24), ks=.9, kr=.8, cast=.5, co=(14, 22)); relief(img, ims, 0, 0, 900, 1.0)
    ims, d, _ = calque(0, 0, W, H, 1.0, PEAU); j = 8 * S(t * 47) * (.4 + u); x0 = 360 + j - 180 * vite(u, .05, .3) * 0 + 40 * (1 - E(min(1, u * 4)))
    d.line([(x0 + 60, 940), (x0 + 120, 1400), (x0 + 60, H + 200)], fill=UNI, width=230, joint="curve"); d.rounded_rectangle([x0 - 60, 760, x0 + 220, 1000], 90, fill=PEAU); [d.rounded_rectangle([x0 + 200 + j, 770 + i * 56, x0 + 330 + j, 820 + i * 56], 24, fill=PEAU) for i in range(4)]
    lumiere(d=(-.3, -.8), rim=(220, 230, 220), sh=(14, 16, 24), ks=.8, kr=.8, cast=.5, co=(14, 22)); relief(img, ims, 0, 0, 900, 1.0)
    d = ImageDraw.Draw(img); [d.arc([x0 + 380 + 40 * i - 60, 760 - 40 * i, x0 + 380 + 40 * i + 60, 1000 + 40 * i], -40, 40, fill=(240, 240, 230), width=8) for i in range(3) if int(t * 12 + i) % 3]
    return secoue(zoomer(img, 1.02 + .10 * E(u), 900), t, 2 + 3 * u)
def _radio_fond(): return assombrir(flou(_poste(0.0), 10), .45)
def v_radio(t, e, u):       # le talkie-walkie : écran mort, plus de signal
    img = une_fois("radiofond", _radio_fond).copy(); ims, d, _ = calque(0, 0, W, H, 1.0, (40, 40, 44)); x, y = 540 + 6 * S(t * 3), 900
    d.rounded_rectangle([x - 34, y - 620, x + 10, y - 250], 18, fill=(26, 26, 28)); d.rounded_rectangle([x - 200, y - 300, x + 200, y + 560], 60, fill=(40, 40, 44)); [d.line([(x - 140, y + 260 + j * 40), (x + 140, y + 260 + j * 40)], fill=(20, 20, 22), width=14) for j in range(6)]; d.rounded_rectangle([x - 150, y - 220, x + 150, y + 60], 20, fill=(20, 30, 26)); d.ellipse([x + 120, y - 290, x + 170, y - 240], fill=(60, 20, 20))
    _main(d, x - 260, y + 120, 1.0); lumiere(d=(-.3, -.8), rim=(200, 230, 210), sh=(12, 14, 20), ks=.8, kr=.7, cast=.5, co=(14, 22)); relief(img, ims, 0, 0, 900, 1.0); d = ImageDraw.Draw(img)
    rr = np.random.default_rng(int(t * 20)); [d.line([(x - 140, yy), (x + 140, yy)], fill=(60, 90, 80), width=2) for yy in rr.uniform(y - 210, y + 50, 14)]
    d.text((x, y - 80), TL("PAS DE"), font=_police(64), fill=(220, 70, 60), anchor="mm"); d.text((x, y - 10), TL("SIGNAL"), font=_police(64), fill=(220, 70, 60), anchor="mm"); return secoue(zoomer(img, 1.02 + .10 * E(u), 850), t, 3 * pic(u, .4, .2))
def _dossier():
    im = Image.new("RGB", (W, H), (70, 52, 40)); d = ImageDraw.Draw(im); [d.line([(0, y), (W, y + 30)], fill=(60, 44, 34), width=6) for y in range(0, H, 46)]; ims, d, _ = calque(0, 0, W, H, 1.0, (232, 226, 206))
    d.polygon([(130, 300), (960, 270), (990, 1640), (110, 1660)], fill=(232, 226, 206)); lumiere(d=(-.3, -.8), rim=(255, 240, 210), sh=(30, 20, 16), ks=.6, kr=.4, cast=.5, co=(14, 22)); relief(im, ims, 0, 0, 1500, 1.0); d = ImageDraw.Draw(im)
    d.text((540, 420), TL("FONDATION SCP"), font=_police(60), fill=(40, 40, 40), anchor="mm"); d.text((540, 600), "SCP-303", font=_police(150), fill=(20, 20, 20), anchor="mm"); d.text((540, 760), TL("« LE PORTIER »"), font=_police(84), fill=(150, 30, 30), anchor="mm"); d.text((540, 880), "EUCLID", font=_police(70), fill=(60, 60, 60), anchor="mm")
    for y in range(980, 1180, 50): d.line([(220, y), (860, y)], fill=(160, 156, 140), width=12)
    d.rectangle([180, 1260, 900, 1520], outline=(170, 30, 30), width=12); d.text((540, 1340), TL("N'OUVREZ PAS"), font=_police(84), fill=(170, 30, 30), anchor="mm"); d.text((540, 1440), TL("LA PORTE"), font=_police(84), fill=(170, 30, 30), anchor="mm"); return im
def v_dossier(t, e, u):     # le dossier glisse sur le bureau
    img = une_fois("dossier", _dossier).copy(); k = E(min(1, u / .35)); img = img.rotate(-6 * (1 - k), resample=Image.BICUBIC, center=(540, 960), fillcolor=(70, 52, 40)); img = img.transform((W, H), Image.AFFINE, (1, 0, -260 * (1 - k), 0, 1, 0), fillcolor=(70, 52, 40))
    lueur(img, 540, 400, 500, (255, 230, 180), .2); return zoomer(img, 1.0 + .16 * E(u), 1350 - 500 * E(u))
def v_buee(t, e, u):        # gros plan : son doigt essuie la buée… et la buée part : elle est de son côté
    img = une_fois("couloir", _couloir).copy(); _alarme(img, t); img = img.resize((int(W * 1.7), int(H * 1.7))).crop((int(W * .35), int(H * .2), int(W * .35) + W, int(H * .2) + H))
    voile = Image.blend(img.filter(ImageFilter.GaussianBlur(26)), Image.new("RGB", (W, H), (182, 192, 192)), .62); k = E(min(1, u / .7)); m = Image.new("L", (W, H), 255); q = ImageDraw.Draw(m); x0, y = 220, 860; x1 = x0 + 640 * k
    q.rounded_rectangle([x0 - 70, y - 70, max(x0 + 70, x1 + 70), y + 70], 70, fill=0); m = m.filter(ImageFilter.GaussianBlur(10)); img.paste(voile, (0, 0), m)
    d = ImageDraw.Draw(img, "RGBA"); [d.line([(x, y + 70), (x + 3, y + 70 + 60 + (x * 7) % 90)], fill=(140, 150, 150, 150), width=7) for x in range(int(x0), int(x1), 90)]
    for xx in range(0, W + 1, 140): d.line([(xx, 0), (xx, H)], fill=(200, 210, 206, 40), width=4)
    for yy in range(0, H + 1, 140): d.line([(0, yy), (W, yy)], fill=(200, 210, 206, 40), width=4)
    ims, d, _ = calque(0, 0, W, H, 1.0, PEAU); _main(d, x1 + 20, y + 40, 1.1, True); lumiere(d=(-.3, -.8), rim=(200, 230, 220), sh=(12, 14, 20), ks=.8, kr=.7, cast=.5, co=(14, 22)); relief(img, ims, 0, 0, 900, 1.0)
    return zoomer(img, 1.02 + .06 * u, 900)


def choix_(t, e, u): return zoomer(v_gros(t, 9.0, .7), 1.03 + .04 * E(u), 780)
PLANS = [v_poignee, v_n1, v_n2, v_n3, v_n4, v_derriere, v_gros, choix_, choix_,
         v_radio, traits_gros(1), v_main, v_dossier, v_casier(.12), v_buee, traits_gros(2), traits_gros(3), traits_gros(4), v_casier(.4)]
SHOTS = {i: [(0, f)] for i, f in enumerate(PLANS)}
PLAN_CHOIX, CHOIX_ANIME, PARLANTS, CAMERA, DEC = 7, True, (), {}, {}
ICONES = {"A": (0, .6), "B": (5, .7)}
def plan(i, e, u, t):
    _M.horloge(t); f, el, ul = _M.segment(SHOTS, i, e, u); return (f or choix_)(t, el, ul).convert("RGB").point(LUTD)
