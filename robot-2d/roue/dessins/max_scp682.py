# SCP-682 en 2D + 3D, 100 % PREMIÈRE PERSONNE : la salle de sa cuve d'acide, une nuit, au Site-19.
# Pouvoir : il guérit de tout et s'habitue à tout ce qui le blesse. Règle : l'acide doit toujours le recouvrir.
# But : garder l'acide au-dessus de la ligne rouge jusqu'au matin. Piège : plus tu verses d'acide, plus il s'y habitue.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fps_outils import *
from langue import L as TL
from horreur_peau import horreur
from max_scp049 import beton

F.BROUILLARD = np.array((8, 13, 11), np.float32)
ECAILLE = (92, 100, 58)
ACIDE = (60, 168, 52)
X0, Y0, X1, Y1 = 90, 330, 990, 1500          # la vitre de la cuve (plans 2D)
Y_ROUGE = 760                                # la ligne rouge peinte sur la vitre


# ================= SCP-682 (une seule fonction pour toute la vidéo) =================
def reptile(img, x, y, h, jaw=.4, tete=0.0, yeux=1.0, brule=0.0, paup=1.0):
    """le reptile indestructible, de face, pieds en y, hauteur h : dos à pointes, pattes griffues, gueule énorme.
    brule = plaques de peau brûlée (0 à 1) ; paup = ouverture des yeux (0 fermés, 1 ouverts)"""
    f = 1.4 if h < 1500 else 1.0
    x0, y0, x1, y1 = int(max(x - .66 * h, -200)), int(max(y - 1.12 * h, -200)), int(min(x + .66 * h, W + 200)), int(min(y + .06 * h, H + 200))
    if x1 <= x0 + 10 or y1 <= y0 + 10: return
    ims, d, Pt = calque(x0, y0, x1, y1, f, ECAILLE)
    N = M.NOW; r = np.random.default_rng(682); c = ECAILLE; dk = shade_of(c, .38); lt = light_of(c, .16)
    br = .008 * S(N * 2.6)
    q = lambda u, v: Pt(x + u * h, y - v * h)
    poly = lambda pts, col: d.polygon([q(*p) for p in pts], fill=col)
    def ell(u, v, a, b, col): d.ellipse([*q(u - a, v + b), *q(u + a, v - b)], fill=col)
    def membre(pts, w, col): limb(d, [q(*p) for p in pts], w * h * f, col)
    membre([(.20, .34), (.46, .24 + .02 * S(N * 1.7)), (.56, .10), (.40, .03)], .11, dk)            # queue
    for s in (-1, 1):                                    # pattes arrière
        membre([(s * .24, .48), (s * .46, .34), (s * .38, .05)], .12, dk)
        for k in range(3): poly([(s * (.33 + k * .055), .06), (s * (.37 + k * .055), .06), (s * (.37 + k * .065), -.005)], (206, 194, 150))
    ell(0, .56 + br, .36, .30, shade_of(c, .12))         # bosse du dos
    for k in range(11):                                  # pointes d'os
        a = math.pi * (k + .5) / 11; ux, vy = -math.cos(a) * .35, .56 + br + math.sin(a) * .29
        poly([(ux - .025, vy - .02), (ux - math.cos(a) * .11, vy + math.sin(a) * .11), (ux + .025, vy - .02)], (186, 174, 130))
    for _ in range(170):                                 # écailles
        u, v = r.uniform(-.33, .33), r.uniform(.32, .82)
        if (u / .34) ** 2 + ((v - .56) / .29) ** 2 < 1:
            k = r.uniform(.012, .034); ell(u, v + br, k, k * .7, jit(c, r, 20)); d.arc([*q(u - k, v + br + k * .7), *q(u + k, v + br - k * .7)], 20, 160, fill=dk, width=max(1, int(h * f * .004)))
    for s in (-1, 1):                                    # pattes avant
        membre([(s * .24, .56), (s * .40, .30), (s * .27, .05)], .135, c)
        ell(s * .27, .05, .085, .048, c)
        for k in range(4):
            u = s * .27 + (k - 1.5) * .046; poly([(u - .016, .05), (u + .016, .05), (u + (k - 1.5) * .008, -.02)], (222, 212, 170))
    for u, v, a, b in ((-.20, .66, .07, .09), (.23, .47, .06, .08)):   # chair à vif, côtes
        ell(u, v, a, b, (120, 44, 38))
        for k in range(3): d.line([q(u - a * .7, v + b * .5 - k * b * .5), q(u + a * .7, v + b * .3 - k * b * .5)], fill=(200, 188, 150), width=max(2, int(h * f * .009)))
    hx, hv = .03 * S(tete) + .006 * S(N * 2), .60 + br * 1.6
    o = .02 + .20 * jaw                                  # ouverture de la gueule
    poly([(hx - .17, hv - .04), (hx + .17, hv - .04), (hx + .13, hv - .13 - o), (hx + .05, hv - .18 - o), (hx - .05, hv - .18 - o), (hx - .13, hv - .13 - o)], shade_of(c, .2))   # mâchoire du bas
    poly([(hx - .15, hv - .04), (hx + .15, hv - .04), (hx + .10, hv - .11 - o), (hx - .10, hv - .11 - o)], (44, 6, 8))
    if o > .07: ell(hx, hv - .10 - o * .72, .065, o * .2, (142, 46, 52))
    poly([(hx - .19, hv + .20), (hx - .08, hv + .25), (hx + .08, hv + .25), (hx + .19, hv + .20), (hx + .21, hv + .06), (hx + .13, hv + .02), (hx + .17, hv - .06), (hx - .17, hv - .06), (hx - .13, hv + .02), (hx - .21, hv + .06)], c)   # crâne et museau
    for _ in range(60):
        u, v = r.uniform(-.17, .17), r.uniform(.03, .22); k = r.uniform(.008, .02); ell(hx + u, hv + v, k, k * .7, jit(c, r, 18))
    poly([(hx - .035, hv + .23), (hx + .035, hv + .23), (hx + .06, hv - .02), (hx - .06, hv - .02)], lt)
    for s in (-1, 1):
        poly([(hx + s * .035, hv + .15), (hx + s * .20, hv + .235), (hx + s * .19, hv + .17), (hx + s * .05, hv + .11)], dk)   # arcade
        ell(hx + s * .12, hv + .12, .055, .042, (16, 8, 6))
        if paup > .05:
            ell(hx + s * .115, hv + .118, .038, .027 * paup, (255, 186, 30)); ell(hx + s * .115, hv + .118, .007, .027 * paup, (10, 4, 2))
        else: d.line([q(hx + s * .075, hv + .118), q(hx + s * .155, hv + .118)], fill=(30, 20, 10), width=max(2, int(h * f * .006)))
        ell(hx + s * .045, hv - .015, .018, .014, (16, 8, 6))
        for k in range(2): poly([(hx + s * (.13 + k * .05), hv + .21), (hx + s * (.20 + k * .07), hv + .34 - k * .04), (hx + s * (.18 + k * .04), hv + .19)], (188, 176, 130))
    for k in range(10):                                  # crocs
        u = hx - .15 + k * .0333; lg = r.uniform(.04, .085) * (1.25 if k in (1, 8) else 1)
        poly([(u - .014, hv - .045), (u + .014, hv - .045), (u + r.uniform(-.01, .01), hv - .045 - lg)], jit((222, 214, 176), r, 16))
    for k in range(7):
        u = hx - .09 + k * .03; lg = r.uniform(.035, .065)
        poly([(u - .012, hv - .115 - o), (u + .012, hv - .115 - o), (u + r.uniform(-.008, .008), hv - .115 - o + lg)], jit((212, 202, 160), r, 16))
    if brule > 0:                                        # plaques brûlées par l'acide, qui rétrécissent quand il guérit
        rr = np.random.default_rng(83)
        for i in range(28):
            u, v = rr.uniform(-.30, .30), rr.uniform(.30, .86); k = rr.uniform(.04, .10) * brule
            if abs(u - hx) < .17 and abs(v - hv - .11) < .06: continue        # les yeux restent visibles
            poly([(u + math.cos(a) * k * rr.uniform(.6, 1.4), v + math.sin(a) * k * rr.uniform(.5, 1.2)) for a in np.linspace(0, 6.28, 12)], (34, 22, 14))
            poly([(u + math.cos(a) * k * .55, v + math.sin(a) * k * .5) for a in np.linspace(0, 6.28, 10)], (120, 60, 40))
    relief(img, horreur(ims, 23, .8, .9), x0, y0, min(h, 1500), f)
    if yeux > 0 and paup > .05:
        for s in (-1, 1): lueur(img, x + (hx + s * .115) * h, y - (hv + .118) * h, max(8, .06 * h), (255, 176, 30), .75 * yeux)
    return (x + hx * h, y - (hv + .118) * h)              # entre les deux yeux


# ================= la cuve (plans 2D) =================
def d_interieur():
    c = Cv(X1 - X0, Y1 - Y0); r = np.random.default_rng(6); c.grad((0, 0, X1 - X0, Y1 - Y0), (22, 40, 34), (8, 16, 14))
    for i in range(0, X1 - X0, 110):
        for j in range(0, Y1 - Y0, 110): k = jit((30, 48, 40), r, 6); c.r((i + 3, j + 3, i + 107, j + 107), k)
    for _ in range(18): x = r.uniform(0, X1 - X0); c.l([(x, r.uniform(0, 500)), (x + r.uniform(-8, 8), r.uniform(600, 1170))], r.uniform(4, 16), (12, 30, 18, 90))
    c.light([(450, 300, 520, 500, (.7, 1.2, .8), .8)], (.6, .7, .65)); c.noise(5, 4); return c
def d_cuve():
    c = Cv(); beton(c, 0, 0, W, H, (86, 92, 88), 682, 330, 300)
    c.rr((X0 - 70, Y0 - 80, X1 + 70, Y1 + 80), 30, (58, 62, 60)); c.rr((X0 - 50, Y0 - 60, X1 + 50, Y1 + 60), 22, (84, 90, 88))
    for x in range(X0 - 30, X1 + 40, 92): c.e((x - 9, Y0 - 44, x + 9, Y0 - 26), (150, 146, 130)); c.e((x - 9, Y1 + 26, x + 9, Y1 + 44), (150, 146, 130))
    for y in range(Y0, Y1, 110): c.e((X0 - 44, y - 9, X0 - 26, y + 9), (150, 146, 130)); c.e((X1 + 26, y - 9, X1 + 44, y + 9), (150, 146, 130))
    c.rr((330, 150, 750, 236), 10, (220, 182, 44)); c.d.text((1080, 386), TL("CUVE 682"), font=police(124), fill=(30, 20, 14), anchor="mm")
    for i in range(-2, 24): c.p([(i * 50, Y1 + 90), (i * 50 + 25, Y1 + 90), (i * 50 + 5, Y1 + 130), (i * 50 - 20, Y1 + 130)], (220, 182, 44) if i % 2 else (24, 22, 20))
    c.r((0, Y1 + 160, W, H), (40, 42, 40))
    for x in range(0, W, 60): c.l([(x, Y1 + 160), (x - 40, H)], 4, (26, 28, 26))
    for y in range(Y1 + 180, H, 40): c.l([(0, y), (W, y)], 3, (56, 58, 54))
    c.light([(540, 900, 640, 760, (.66, 1.1, .7), .8), (540, 190, 460, 200, (1.1, .95, .7), .5)], (.32, .36, .35)); c.noise(5, 6)
    return c
DEC = {"cuve": d_cuve, "interieur": d_interieur}
def fond(n): return decor("682_" + n, DEC[n])

def bulles(d, t, x0, x1, ya, yb, n=18, a=1.0, seed=0):
    for i in range(n):
        bx = x0 + ((i * 137 + seed * 71) % 997) / 997 * (x1 - x0) + 8 * S(t * 3 + i); by = yb - (yb - ya) * ((t * (.22 + (i % 5) * .07) + i * .19) % 1); q = 5 + i % 4 * 4
        if by > ya + 4: d.ellipse([bx - q, by - q, bx + q, by + q], outline=(200, 255, 170, int(200 * a)), width=3)
def fumee(img, t, x, y, k, larg=300):
    """vapeur blanche de l'acide qui ronge sa peau"""
    if k <= .02: return
    m = Image.new("L", (W // 4, H // 4), 0); dm = ImageDraw.Draw(m)
    for i in range(14):
        q = (t * .7 + i / 14) % 1; xx = (x + larg * .5 * S(i * 2.3) + 60 * S(t + i)) / 4; yy = (y - 520 * q) / 4; rr = (40 + 110 * q) * (.6 + .4 * k) / 4
        dm.ellipse([xx - rr, yy - rr * .8, xx + rr, yy + rr * .8], fill=int(255 * k * (1 - q) ** .8))
    img.paste((214, 230, 214), (0, 0), m.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BICUBIC).point(lambda v: int(v * .75)))
def acide_sur(im, t, ya, box, a=150, vague=14):
    """recouvre d'acide vert tout ce qui est sous la surface ya (coordonnées de l'image im)"""
    w, h = im.size; m = Image.new("L", (w, h), 0); dm = ImageDraw.Draw(m)
    pts = [(x, ya + vague * S(t * 5 + x / 90) + vague * .5 * S(t * 3.1 - x / 47)) for x in range(0, w + 40, 40)]
    dm.polygon(pts + [(w, h), (0, h)], fill=a); im = Image.composite(Image.new("RGB", (w, h), ACIDE), im, m.filter(ImageFilter.GaussianBlur(2)))
    d = ImageDraw.Draw(im, "RGBA"); d.line(pts, fill=(190, 255, 160, 200), width=5); d.line([(x, y + 12) for x, y in pts], fill=(30, 90, 30, 120), width=6)
    return im, d
def cuve2d(t, niv=1.0, lift=0.0, h=980, jaw=.15, yeux=0.0, paup=0.0, brule=0.0, fume=0.0, fissure=0.0, cascade=0.0, alerte=0.0, corps=True):
    """la vitre de la cuve : acide jusqu'à niv (1 = plein), le reptile dedans"""
    img = fond("cuve"); z = img.copy(); z.paste(fond("interieur"), (X0, Y0))
    yo = None
    if corps: froid(1.0, (0, -1)); yo = reptile(z, 540, 1660 - lift, h, jaw=jaw, yeux=yeux, paup=paup, brule=brule, tete=.6 * S(t * .7))
    ins = z.crop((X0, Y0, X1, Y1)); ya = (Y1 - Y0) * (1 - niv * .97)
    if niv > 0:
        ins, d = acide_sur(ins, t, ya, None); bulles(d, t, 20, X1 - X0 - 20, ya, Y1 - Y0, 20)
    if cascade > 0:                                       # la réserve se vide dans la cuve
        d = ImageDraw.Draw(ins, "RGBA"); r = np.random.default_rng(int(t * 12))
        d.rectangle([300, 0, 600, ya + 20], fill=(90, 210, 80, int(150 * cascade)))
        for i in range(40): xx = 290 + r.uniform(0, 320); d.line([(xx, 0), (xx + r.uniform(-14, 14), ya + 30)], fill=(170, 250, 140, int(170 * cascade)), width=int(r.uniform(6, 26)))
        for i in range(30): a = r.uniform(3.4, 6.0); L = r.uniform(60, 260); d.line([(450, ya), (450 + math.cos(a) * L, ya + math.sin(a) * L * .6)], fill=(200, 255, 170, int(200 * cascade)), width=6)
    img.paste(ins, (X0, Y0)); d = ImageDraw.Draw(img, "RGBA")
    if cascade > 0: d.rectangle([370, Y0 - 70, 710, Y0 + 6], fill=(50, 54, 52)); d.rectangle([390, Y0 - 10, 690, Y0 + 6], fill=(20, 24, 22)); lueur(img, 540, Y0 + 300, 360, (120, 255, 120), .35 * cascade)
    rouge_on = alerte > 0 and int(t * 6) % 2 == 0          # ligne rouge peinte sur la vitre
    for x in range(X0 + 10, X1 - 10, 60): d.line([(x, Y_ROUGE), (x + 36, Y_ROUGE)], fill=(255, 60, 40, 255) if rouge_on else (220, 40, 30, 230), width=10)
    d.rectangle([X0 + 80, Y_ROUGE - 64, X0 + 316, Y_ROUGE - 14], fill=(200, 34, 26, 235)); d.text((X0 + 198, Y_ROUGE - 39), TL("MINIMUM"), font=police(36), fill=(255, 240, 230), anchor="mm")
    if yo and fume > 0: fumee(img, t, yo[0], Y0 + ya + 10, fume)
    for a, b in ((0, 140), (210, 270)): d.line([(X0 + 60 + a, Y0 + 40), (X0 + 60 + a + b, Y0 + 40 + b * 1.6)], fill=(230, 255, 240, 40), width=14)
    if fissure > 0: fissures(d, 540, 820, fissure)
    if alerte > 0: lueur(img, 540, 120, 520, (255, 40, 30), alerte * (.25 + .25 * max(0, S(t * 12))))
    return img, yo
def fissures(d, cx, cy, k, seed=9, n=13, L=120):
    r = np.random.default_rng(seed)
    for i in range(n):
        a = i / n * 6.28 + r.uniform(-.2, .2); p = [(cx, cy)]
        for j in range(1, 7):
            if j / 6 > k: break
            a += r.uniform(-.35, .35); p.append((p[-1][0] + math.cos(a) * L * r.uniform(.6, 1.2), p[-1][1] + math.sin(a) * L * r.uniform(.6, 1.2)))
        if len(p) > 1: d.line(p, fill=(235, 250, 240, 230), width=5); d.line([(x + 3, y + 3) for x, y in p], fill=(20, 30, 24, 140), width=3)
    if k > .3: d.ellipse([cx - 30 * k, cy - 30 * k, cx + 30 * k, cy + 30 * k], outline=(235, 250, 240, 200), width=4)

def gros_plan(t, hy=900, h=2600, ya=1250, jaw=.15, yeux=1.0, paup=1.0, brule=0.0, fume=0.0, fissure=0.0, tint=None, x=540):
    """la tête de près, derrière la vitre : surface de l'acide à ya (None = tout est sous l'acide)"""
    img = fond("interieur").resize((W, H), Image.BICUBIC); froid(1.1, (0, -1))
    yo = reptile(img, x, hy + (.60 + .118) * h, h, jaw=jaw, yeux=yeux, paup=paup, brule=brule, tete=.5 * S(t * .8))
    if ya is not None:
        img, d = acide_sur(img, t, ya, None, 150, 22); bulles(d, t, 0, W, ya, H, 22)
        fumee(img, t, yo[0], ya, fume, 700)
    else:
        img = Image.blend(img, Image.new("RGB", (W, H), ACIDE), .32); d = ImageDraw.Draw(img, "RGBA"); bulles(d, t, 0, W, 0, H, 26)
    d = ImageDraw.Draw(img, "RGBA"); d.line([(120, 200), (520, 840)], fill=(230, 255, 240, 34), width=40)
    if fissure > 0: fissures(d, 540, 760, fissure, 4, 15, 190)
    return img, yo


# ================= la salle de la cuve en 3D =================
def _tex():
    T = F._TX
    if "mur" in T: return
    r = np.random.default_rng(68)
    c = Cv(1024, 800); beton(c, 0, 0, 1024, 800, (100, 106, 98), 68, 256, 267)
    for y, e_ in ((150, 46), (230, 30)):
        c.r((0, y - e_ // 2, 1024, y + e_ // 2), (70, 82, 74)); c.r((0, y - e_ // 2 + 4, 1024, y - e_ // 2 + 12), (130, 146, 132))
        for x in range(60, 1024, 256): c.r((x, y - e_ // 2 - 8, x + 26, y + e_ // 2 + 8), (54, 60, 56))
    c.e((470, 120, 560, 210), (176, 30, 26)); c.e((500, 150, 530, 180), (90, 14, 12))
    for i in range(-2, 22): c.p([(i * 50, 640), (i * 50 + 25, 640), (i * 50 + 5, 680), (i * 50 - 20, 680)], (220, 182, 44) if i % 2 else (24, 22, 20))
    c.rr((700, 330, 960, 450), 8, (220, 182, 44)); c.d.text((1660, 780), TL("DANGER : ACIDE"), font=police(52), fill=(30, 20, 14), anchor="mm")
    for _ in range(20): x, y = r.uniform(20, 1000), r.uniform(260, 600); c.l([(x, y), (x + r.uniform(-6, 6), y + r.uniform(60, 200))], r.uniform(3, 10), (60, 90, 50, int(r.uniform(40, 100))))
    c.r((0, 700, 1024, 800), (46, 48, 44)); c.noise(5, 7); T["mur"] = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (34, 36, 34))
    for i in range(0, 1024, 32): c.l([(i, 0), (i, 1024)], 5, (66, 70, 66)); c.l([(0, i), (1024, i)], 5, (58, 62, 58))
    c.noise(6, 8); T["sol"] = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (46, 50, 48))
    for y in range(0, 1024, 256): c.l([(0, y), (1024, y)], 6, (26, 28, 28))
    for x in (90, 150, 880): c.r((x, 0, x + 40, 1024), (80, 90, 82)); c.r((x + 6, 0, x + 12, 1024), (140, 150, 136))
    c.noise(5, 9); T["plaf"] = np.asarray(c.out())
    c = Cv(870, 800); beton(c, 0, 0, 870, 800, (92, 96, 90), 71, 300, 300); c.rr((235, 120, 635, 800), 16, (70, 76, 82)); c.rr((255, 140, 615, 800), 10, (104, 112, 118))
    c.r((420, 420, 450, 520), (40, 42, 44)); c.rr((300, 30, 570, 100), 8, (30, 150, 80)); c.d.text((870, 130), TL("SORTIE"), font=police(80), fill=(236, 250, 236), anchor="mm"); c.noise(5, 3)
    T["porte"] = np.asarray(c.out())
    g = np.random.default_rng(2); T["bruit"] = np.asarray(Image.fromarray(g.integers(0, 255, (16, 16), np.uint8)).resize((256, 256), Image.BICUBIC)).astype(np.float32) / 255 - .5
    T["fond"] = fond_tex("plein")
_FT = {}
ETATS = {"plein": dict(niv=1.0), "bas": dict(niv=.36, yeux=.0, paup=0.0, brule=.5, fume=1.0), "calme": dict(niv=.92, lift=230, yeux=1.0, paup=1.0),
         "fissure": dict(niv=1.0, lift=320, h=1060, yeux=1.0, paup=1.0, fissure=.8), "debout": dict(niv=1.0, lift=470, h=1150, yeux=1.0, paup=1.0, jaw=.5, fissure=1.0)}
def fond_tex(etat):
    """le mur du fond de la salle 3D = la vitre de la cuve, dans l'état demandé (mis en cache)"""
    if etat not in _FT:
        M.horloge(1.0); im, _ = cuve2d(1.0, **ETATS[etat]); c = Cv(870, 800); beton(c, 0, 0, 870, 800, (86, 92, 88), 73, 300, 300); b = c.out()
        v = im.crop((X0 - 70, Y0 - 230, X1 + 70, Y1 + 140)).resize((700, 790), Image.LANCZOS); b.paste(v, (85, 8)); _FT[etat] = np.asarray(b)
    return _FT[etat]
ZC = 8.5                                    # la vitre est à 8,5 m
class Cam(F.Cam):
    def __init__(s, **k): k.setdefault('fond', ZC); k.setdefault('lampe', 0.0); super().__init__(**k)
def salle(c, t, etat="plein", lueur_k=1.0, **k):
    _tex(); T = F._TX; dos = abs(((c.lacet + math.pi) % (2 * math.pi)) - math.pi) > math.pi / 2
    T["fond"] = T["porte"] if dos else fond_tex(etat); img = F.vue(c, t, (), **k)
    if not dos and lueur_k: d = ZC - c.z; lueur(img, 540 - 900 * c.lacet, 900, min(900, 2600 / max(1, d)), (110, 255, 120), .22 * lueur_k)
    return img
def flou_salle(): return une_fois("fs", lambda: assombrir(flou(salle(Cam(z=3.0, tangage=-.05), 1.0), 10), .3))


# ================= objets 2D tenus ou touchés =================
def page(img, t, y, contenu, inc=0.0):
    """ton dossier de la Fondation, tenu à deux mains"""
    chaud(); ims, d, P = calque(60, 100, 1020, 1900, 1.0); q = lambda pts, c: d.polygon([P(a, b + y) for a, b in pts], fill=c)
    q([(160, 420), (920, 400), (942, 1500), (180, 1530)], (196, 158, 96)); q([(206, 470), (880, 454), (896, 1460), (222, 1480)], (236, 230, 212))
    contenu(d, P, y); relief(img, ims, 60, 100, 900, 1.0)
    for s in (-1, 1): bras(img, (540 + s * 440, 1500 + y + 6 * S(t * 23 + s)), (540 + s * 640, 2400), 150)
    return img
def tx(d, P, x, y, s, z, c=(40, 34, 32)): d.text(P(x, y), s, font=police(z), fill=c, anchor="mm")
_PORT = []
def portrait():
    if not _PORT:
        z = Image.new("RGB", (W, H), (40, 48, 42)); M.horloge(0); froid(); reptile(z, 540, 2400, 2200, jaw=.5, paup=1.0); _PORT.append(ImageOps.colorize(z.crop((120, 520, 960, 1360)).convert("L"), (10, 14, 10), (226, 236, 214)).resize((440, 440), Image.LANCZOS))
    return _PORT[0]
def main_vitre(img, t, x, y, k=1.0):           # ta main posée à plat sur la vitre
    chaud(); bras(img, (x, y), (x + 260, 2400), 190, 1.0)


def camc(img, t, z, c):
    """cadrage sur la cuve : le panneau du haut est soit entier, soit hors de l'image (jamais coupé)"""
    x, y = c; h = H / 2 / z; y0 = y - h
    if 0 < y0 < 290: y0 = 0 if y0 < 40 else 290
    return cam(img, t, z, (x, y0 + h))
# ================= plans =================
def v_griffure(t, e, u):                     # 0. ta main égratignée
    img = flou_salle(); chaud(); y = 1150 + 500 * (1 - vite(u, 0, .3)); x = 540 + 30 * S(t * 2)
    bras(img, (x, y), (x - 120, 2500), 330, 1.0); k = 1 - vite(u, .35, .95); d = ImageDraw.Draw(img, "RGBA")
    a, b = (x - 130, y - 90), (x + 110, y - 250); m = lerp(a, b, .5); p0, p1 = lerp(m, a, k), lerp(m, b, k)
    if k > .02: d.line([p0, p1], fill=(196, 60, 60, 230), width=int(4 + 12 * k)); d.line([lerp(p0, p1, .1), lerp(p0, p1, .9)], fill=(240, 150, 140, 200), width=int(2 + 4 * k))
    return img
def v_peau_main(t, e, u):                    # 0b. la peau se referme toute seule (macro)
    c = Cv(); r = np.random.default_rng(3); c.grad((0, 0, W, H), (226, 182, 156), (196, 150, 126))
    for _ in range(900): x, y = r.uniform(0, W), r.uniform(0, H); q = r.uniform(1.5, 4); c.e((x - q, y - q, x + q, y + q), (176, 126, 104, 120))
    for i in range(14): y = 100 + i * 130; c.l([(0, y + 30 * S(i)), (W, y - 40 + 30 * S(i + 2))], 3, (184, 136, 112, 90))
    img = c.out(); d = ImageDraw.Draw(img, "RGBA"); k = 1 - vite(u, .1, .9); a, b = (180, 1500), (900, 420); m = lerp(a, b, .5)
    if k > .01:
        p0, p1 = lerp(m, a, k), lerp(m, b, k); d.line([p0, p1], fill=(170, 40, 40, 240), width=int(14 + 40 * k)); d.line([lerp(p0, p1, .05), lerp(p0, p1, .95)], fill=(250, 140, 130, 220), width=int(4 + 12 * k))
    for i in range(8):                       # la peau neuve, plus rose, là où la plaie s'est fermée
        v = .5 + (i - 3.5) / 8 * (1 - k); pp = lerp(a, b, v); d.ellipse([pp[0] - 30, pp[1] - 18, pp[0] + 30, pp[1] + 18], fill=(236, 170, 160, int(90 * (1 - k))))
    lumiere(); chaud(); return img
def v_silhouette(t, e, u):                   # 1. tu marches vers la cuve : une forme dort dans l'acide
    c = F.marche(Cam(z=1.0 + 2.2 * E(u), champ=74 - 20 * vite(u, .4, 1), lacet=.04 * S(e)), t, .8, .3); return salle(c, t, "plein")
def v_ecailles(t, e, u):                     # 1b. ses écailles brûlées repoussent (macro)
    img = Image.new("RGB", (W, H), (30, 40, 26)); d = ImageDraw.Draw(img); r = np.random.default_rng(12); k = vite(u, .1, .85)
    for j in range(-1, 22):
        for i in range(-1, 12):
            x, y = i * 100 + (50 if j % 2 else 0), j * 90; dd = math.hypot(x - 540, y - 960) / 520; ok = dd > (1 - k) * 1.0
            col = jit(ECAILLE, r, 18) if ok else (34, 22, 14); sz = 1.0 if ok else .7 + .3 * cl((dd - (1 - k)) * 4 + 1)
            d.ellipse([x - 58 * sz, y - 46 * sz, x + 58 * sz, y + 46 * sz], fill=shade_of(col, .3)); d.ellipse([x - 52 * sz, y - 42 * sz, x + 52 * sz, y + 36 * sz], fill=col); d.arc([x - 40, y - 34, x + 40, y + 20], 200, 330, fill=light_of(col, .3), width=5)
            if not ok: d.ellipse([x - 30, y - 22, x + 30, y + 22], fill=(110, 50, 34))
    img = img.filter(ImageFilter.GaussianBlur(1.2)); lueur(img, 540, 960, 700, (120, 230, 110), .2); fumee(img, t, 540, 1300, .6 * (1 - k), 600); return img
def dos_titre(d, P, y):
    tx(d, P, 545, 540 + y, TL("FONDATION SCP"), 40); tx(d, P, 545, 650 + y, "SCP-682", 110, (150, 30, 26)); tx(d, P, 545, 760 + y, TL("REPTILE"), 50)
    tx(d, P, 545, 1350 + y, TL("INDESTRUCTIBLE"), 54, (150, 30, 26))
def v_dossier(t, e, u):                      # 2. le dossier : SCP-682, indestructible
    img = flou_salle(); y = 900 * (1 - vite(e, 0, .35)) + 8 * S(t * 3)
    img = page(img, t, y, dos_titre); ph = portrait(); img.paste(ph, (325, int(820 + y))); return cam(img, t, 1.0 + .18 * vite(u, .5, .7), (545, 1100 + y))
ESSAIS = ("BALLES", "FEU", "BOMBE", "POISON")
def v_essais(t, e, u):                       # 3. tout ce qu'on a essayé : barré, l'un après l'autre
    img = flou_salle(); y = 10 * S(t * 3)
    def ct(d, P, y):
        tx(d, P, 545, 540 + y, "SCP-682", 70, (150, 30, 26)); tx(d, P, 545, 630 + y, TL("ESSAIS"), 44)
        for i, s in enumerate(ESSAIS):
            yy = 760 + i * 140 + y; tx(d, P, 470, yy, TL(s), 64); k = vite(u, .12 + i * .17, .22 + i * .17)
            if k > 0: d.line([P(300, yy + 10), P(300 + 340 * k, yy - 6)], fill=(200, 30, 26), width=14)
            if k > .9: d.line([P(700, yy - 34), P(770, yy + 34)], fill=(200, 30, 26), width=14); d.line([P(770, yy - 34), P(700, yy + 34)], fill=(200, 30, 26), width=14)
        if u > .8: tx(d, P, 545, 1380 + y, TL("IL S'ADAPTE"), 58, (150, 30, 26))
    img = page(img, t, y, ct); return secoue(img, t, 12 * max(pic(u, .23, .04), pic(u, .40, .04), pic(u, .57, .04), pic(u, .74, .04)))
def v_regle(t, e, u):                        # 4. la règle, sur une carte rouge
    img = flou_salle(); y = 700 * (1 - vite(e, 0, .3)) + 8 * S(t * 3)
    def ct(d, P, y):
        tx(d, P, 545, 540 + y, "SCP-682", 60, (150, 30, 26)); d.rounded_rectangle([*P(260, 640 + y), *P(830, 1360 + y)], 30, fill=(150, 26, 30)); d.rounded_rectangle([*P(276, 656 + y), *P(814, 1344 + y)], 24, outline=(255, 214, 60), width=6)
        tx(d, P, 545, 750 + y, TL("RÈGLE N°1"), 62, (255, 214, 60)); tx(d, P, 545, 920 + y, TL("L'ACIDE"), 80, (255, 255, 255)); tx(d, P, 545, 1040 + y, TL("DOIT TOUJOURS"), 48, (255, 255, 255)); tx(d, P, 545, 1180 + y, TL("LE COUVRIR"), 70, (255, 214, 60))
    img = page(img, t, y, ct); return cam(img, t, 1.0 + .25 * vite(u, .3, .6), (545, 1000 + y))
def v_couvert(t, e, u):                      # 4b. il dort sous l'acide
    img, _ = cuve2d(t, 1.0, jaw=.1); return camc(img, t, 1.25 - .15 * E(u), (540, 950))
def v_entree(t, e, u):                       # 5. la porte claque derrière toi ; tu te retournes vers la cuve
    k = vite(u, .25, .6); c = F.marche(Cam(z=.8 + .8 * vite(u, .6, 1), lacet=math.pi * (1 - k), champ=74), t, .5, .4)
    return secoue(salle(c, t, "plein", flou_lacet=1.2 * pic(u, .42, .14)), t, 22 * pic(u, .05, .08))
def v_ligne(t, e, u):                        # 6. ta main sur la vitre, juste au-dessus de la ligne rouge
    img, _ = cuve2d(t, .92, jaw=.1); main_vitre(img, t, 760 - 60 * E(u), 960 - 150 * E(u) + 6 * S(t * 4)); return camc(img, t, 1.25, (580, 860))
def horloge_img(t, a_h, a_m):
    img = fond("cuve").crop((0, 0, W, 900)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)); img = assombrir(img, .35); chaud()
    ims, d, P = calque(0, 0, W, H, 1.0, (30, 30, 30)); cx, cy, R = 540, 900, 380
    d.ellipse([cx - R - 40, cy - R - 40, cx + R + 40, cy + R + 40], fill=(40, 42, 44)); d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(232, 230, 218))
    for i in range(12): a = i / 12 * 6.28; d.line([(cx + math.sin(a) * R * .82, cy - math.cos(a) * R * .82), (cx + math.sin(a) * R * .94, cy - math.cos(a) * R * .94)], fill=(30, 30, 30), width=18 if i % 3 == 0 else 8)
    for a, L, w_ in ((a_h, .5, 26), (a_m, .78, 14)): d.line([(cx, cy), (cx + math.sin(a) * R * L, cy - math.cos(a) * R * L)], fill=(24, 24, 26), width=w_)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(180, 30, 26)); relief(img, ims, 0, 0, 900, 1.0); lueur(img, 200, 1400, 500, (110, 255, 120), .25); return img
def v_horloge(t, e, u):                      # 7. l'horloge : la nuit commence
    hh = 23 + 4 * E(u); return cam(horloge_img(t, hh / 12 * 6.28, hh * 6.28), t, 1.05 + .1 * u, (540, 900))
def pompe_img(t, ang, vert, fume=0.0):
    img = fond("cuve").crop((0, 900, W, H)).resize((W, H), Image.BICUBIC); img = assombrir(img.filter(ImageFilter.GaussianBlur(2)), .3); chaud()
    ims, d, P = calque(0, 0, W, H, 1.0, (60, 70, 64))
    d.rounded_rectangle([140, 640, 940, 1500], 40, fill=(66, 92, 78)); d.rounded_rectangle([170, 670, 910, 1470], 30, fill=(84, 112, 96))
    for y in range(720, 1440, 60): d.line([(200, y), (420, y)], fill=(50, 70, 60), width=14)
    d.rounded_rectangle([600, 1500, 760, 1900], 20, fill=(70, 80, 74)); d.rounded_rectangle([320, 450, 760, 580], 12, fill=(220, 182, 44)); d.text((540, 515), TL("POMPE"), font=police(84), fill=(30, 20, 14), anchor="mm")
    cx, cy, R = 660, 1070, 230; d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(40, 44, 42)); d.ellipse([cx - R + 22, cy - R + 22, cx + R - 22, cy + R - 22], fill=(70, 76, 72))
    for i in range(6): a = ang + i / 6 * 6.28; d.line([(cx, cy), (cx + math.cos(a) * (R - 30), cy + math.sin(a) * (R - 30))], fill=(150, 156, 150), width=26)
    d.ellipse([cx - 50, cy - 50, cx + 50, cy + 50], fill=(170, 30, 26))
    relief(img, ims, 0, 0, 900, 1.0); d = ImageDraw.Draw(img)
    for i, (col, on) in enumerate((((60, 240, 90), vert), ((255, 50, 36), not vert and int(t * 6) % 2 == 0))):
        x = 270; y = 1300 + i * 110; d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=col if on else (40, 40, 40))
        if on: lueur(img, x, y, 130, col, .6)
    fumee(img, t, 560, 700, fume, 300); return img
def v_pompe(t, e, u):                        # 8. la pompe tousse, ralentit, s'arrête
    v = 1 - vite(u, .30, .72); ang = e * 9 * (1 - .5 * vite(u, .3, .7)) - (0 if u < .3 else (e - .3 * e / max(u, .01)) * 4.5 * vite(u, .3, .72))
    hoq = .25 < u < .6 and int(t * 9) % 3 == 0
    return secoue(pompe_img(t, ang, v > .5, .9 * pic(u, .5, .25)), t, 12 if hoq else 18 * pic(u, .74, .06))
def v_baisse(t, e, u):                       # 9. l'acide baisse, la ligne rouge clignote
    n = .95 - .55 * vite(u, 0, 1); img, _ = cuve2d(t, n, jaw=.1, alerte=1.0 if n < .62 else 0); return camc(img, t, 1.12, (540, 900))
def v_jauge(t, e, u):                        # 9b. l'aiguille tombe dans le rouge
    img = horloge_bg(); chaud(); ims, d, P = calque(0, 0, W, H, 1.0, (30, 30, 30)); cx, cy, R = 540, 1000, 400
    d.ellipse([cx - R - 40, cy - R - 40, cx + R + 40, cy + R + 40], fill=(50, 52, 54)); d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(236, 232, 220))
    d.pieslice([cx - R + 30, cy - R + 30, cx + R - 30, cy + R - 30], 135, 190, fill=(210, 40, 30)); d.ellipse([cx - R + 90, cy - R + 90, cx + R - 90, cy + R - 90], fill=(236, 232, 220))
    for i in range(11): a = math.radians(135 + i * 27); d.line([(cx + math.cos(a) * R * .74, cy + math.sin(a) * R * .74), (cx + math.cos(a) * R * .9, cy + math.sin(a) * R * .9)], fill=(30, 30, 30), width=10)
    d.text((cx, cy + 190), TL("ACIDE"), font=police(64), fill=(40, 34, 32), anchor="mm")
    a = math.radians(330 - 180 * vite(u, 0, .8) + 3 * S(t * 30)); d.line([(cx, cy), (cx + math.cos(a) * R * .8, cy + math.sin(a) * R * .8)], fill=(20, 20, 22), width=18); d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(30, 30, 30))
    relief(img, ims, 0, 0, 900, 1.0)
    if u > .7: lueur(img, 540, 400, 600, (255, 40, 30), .3 * max(0, S(t * 12)))
    return img
def horloge_bg(): return une_fois("hbg", lambda: assombrir(fond("cuve").crop((0, 300, W, H)).resize((W, H)).filter(ImageFilter.GaussianBlur(8)), .4))
def mur_flou(): return une_fois("mfl", lambda: assombrir(fond("cuve").crop((0, 300, W, H)).resize((W, H)).filter(ImageFilter.GaussianBlur(6)), .35))
def v_tete(t, e, u):                         # 10. sa tête sort du liquide vert
    hy = 1500 - 640 * vite(u, .05, .8); img, _ = gros_plan(t, hy, 2600, 1180, jaw=.1, yeux=0, paup=0, brule=.8, fume=.5 + .5 * vite(u, .3, .8)); return img
def v_repousse(t, e, u):                     # 11. sous tes yeux, sa peau brûlée repousse
    img, _ = gros_plan(t, 800, 3000, 1500, jaw=.1, yeux=0, paup=0, brule=.9 * (1 - vite(u, .05, .85)) + .02, fume=.6 * (1 - u)); return cam(img, t, 1.0 + .1 * u, (540, 900))
def oeil_img(t, ouvre, pupille=.5):
    c = Cv(); r = np.random.default_rng(9); c.r((0, 0, W, H), (40, 46, 28))
    for j in range(-1, 24):
        for i in range(-1, 13):
            x, y = i * 92 + (46 if j % 2 else 0), j * 84; col = jit(ECAILLE, r, 18); c.e((x - 54, y - 42, x + 54, y + 42), shade_of(col, .35)); c.e((x - 48, y - 40, x + 48, y + 32), col)
    cx, cy, a, b = 540, 960, 420, 250
    c.e((cx - a - 60, cy - b - 60, cx + a + 60, cy + b + 60), (30, 24, 14)); bo = b * max(.02, ouvre)
    c.soft(lambda d: d.ellipse([(cx - a) * 2, (cy - bo) * 2, (cx + a) * 2, (cy + bo) * 2], fill=255), 2, (0, 0, 0), 0)
    oeil = Cv(); oeil.r((0, 0, W, H), (0, 0, 0))
    for k in range(30): q = 1 - k / 30; oeil.e((cx - 300 * q, cy - 300 * q, cx + 300 * q, cy + 300 * q), mix((150, 70, 6), (255, 214, 60), k / 30))
    for k in range(40): an = k / 40 * 6.28; oeil.l([(cx + math.cos(an) * 80, cy + math.sin(an) * 80), (cx + math.cos(an) * 290, cy + math.sin(an) * 290)], 3, (130, 60, 0, 120))
    pw = 26 + 60 * pupille; oeil.p([(cx, cy - 270), (cx + pw, cy), (cx, cy + 270), (cx - pw, cy)], (8, 4, 2)); oeil.e((cx - 190, cy - 170, cx - 110, cy - 110), (255, 255, 240, 200))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([cx - a, cy - bo, cx + a, cy + bo], fill=255); img = c.out(); img.paste(oeil.out(), (0, 0), m.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(img); d.arc([cx - a, cy - bo, cx + a, cy + bo], 180, 360, fill=(20, 14, 8), width=24); lueur(img, cx, cy, 520, (255, 176, 30), .35 * ouvre); return img
def v_oeil(t, e, u):                         # 12. un œil jaune s'ouvre et te fixe
    img = oeil_img(t, vite(u, .1, .55), .8 - .6 * vite(u, .55, .8)); img, d = acide_sur(img, t, 1560, None, 120, 18); return secoue(cam(img, t, 1.05 + .12 * vite(u, .55, .9), (540, 960)), t, 14 * pic(u, .58, .08))
def volant(img, t, ang, vite_=1.0):
    """la grande vanne rouge de secours, tes deux mains dessus"""
    chaud(); ims, d, P = calque(0, 0, W, H, 1.0, (120, 30, 26)); cx, cy, R = 540, 900, 400
    d.rectangle([cx - 70, cy, cx + 70, H], fill=(70, 80, 74)); d.rounded_rectangle([cx - 110, 1300, cx + 110, 1360], 10, fill=(56, 62, 58))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(176, 30, 26), width=64); d.ellipse([cx - R + 20, cy - R + 20, cx + R - 20, cy + R - 20], outline=(214, 60, 50), width=8)
    for i in range(5): a = ang + i / 5 * 6.28; d.line([(cx, cy), (cx + math.cos(a) * R, cy + math.sin(a) * R)], fill=(160, 26, 22), width=40)
    d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], fill=(130, 20, 18)); d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(200, 196, 180))
    relief(img, ims, 0, 0, 900, 1.0); d = ImageDraw.Draw(img); d.rounded_rectangle([300, 300, 780, 420], 12, fill=(220, 182, 44)); d.text((540, 362), TL("SECOURS"), font=police(76), fill=(30, 20, 14), anchor="mm")
    for s, a0 in ((-1, math.pi * .92), (1, math.pi * .08)):
        a = a0 + ang * .0; p = (cx + math.cos(a + .35 * S(ang * 2)) * R, cy + math.sin(a + .35 * S(ang * 2)) * R + 40); bras(img, p, (540 + s * 520, 2400), 170, .9)
    return img
def v_manivelle(t, e, u):                    # 13. tu tournes la vanne de secours, de toutes tes forces
    bg = mur_flou(); return secoue(volant(bg, t, -e * 2.2), t, 6 + 4 * abs(S(t * 9)))
def v_replonge(t, e, u):                     # 14. l'acide remonte, sa peau fume, il replonge
    ya = 1250 - 700 * vite(u, .0, .55); hy = 860 + 700 * vite(u, .35, .95); img, _ = gros_plan(t, hy, 2600, ya, jaw=.6 * pic(u, .4, .3), yeux=1.0, paup=1.0, brule=.5, fume=1.0); return secoue(img, t, 10 * pic(u, .4, .2))
def v_fumee(t, e, u):                        # 15. mais la fumée diminue
    img, _ = gros_plan(t, 760, 2800, 1180, jaw=.1, yeux=1.0, paup=1.0, brule=.25 * (1 - u), fume=1.0 - .9 * vite(u, .1, .9)); return cam(img, t, 1.08 + .1 * u, (540, 900))
def v_calme(t, e, u):                        # 16. il se repose dans l'acide, sans brûler ; tu recules
    c = F.marche(Cam(z=4.2 - 1.6 * E(u), champ=58), t, .4, 1.0); return salle(c, t, "calme")
def v_vanne_vite(t, e, u):                   # 17. tu tournes encore, plus vite
    bg = mur_flou(); return secoue(volant(bg, t, -e * 4.5), t, 10 + 6 * abs(S(t * 13)))
def v_habitue(t, e, u):                      # 17b. l'acide monte jusqu'à son menton : il ne fume plus, il te regarde
    img, _ = gros_plan(t, 760, 2800, 1300 - 280 * E(u), jaw=.25 * vite(u, .5, 1), yeux=1.0, paup=1.0, fume=0.0); return cam(img, t, 1.05 + .15 * E(u), (540, 860))
def v_griffe(t, e, u):                       # 18. sa griffe gratte la vitre, de l'intérieur
    img = Image.blend(fond("interieur").resize((W, H), Image.BICUBIC), Image.new("RGB", (W, H), ACIDE), .3); froid(1.2, (0, -1))
    z = img.copy(); reptile(z, 540, 2800, 2500, jaw=.3, paup=1.0); img = Image.blend(img, z.filter(ImageFilter.GaussianBlur(10)), .7)
    dy = 650 * E(u); ims, d, P = calque(0, 0, W, H, 1.0, ECAILLE); pts = []; pc = (540, 1180 + dy)
    limb(d, [(560, H + 300), pc], 470, ECAILLE); d.ellipse([pc[0] - 280, pc[1] - 200, pc[0] + 280, pc[1] + 200], fill=ECAILLE)
    for i, a in enumerate((-2.35, -1.85, -1.3, -.8)):
        k1 = (pc[0] + math.cos(a) * 240, pc[1] + math.sin(a) * 210); k2 = (k1[0] + math.cos(a + .25) * 150, k1[1] + math.sin(a + .25) * 170 - 60)
        limb(d, [pc, k1, k2], 120, shade_of(ECAILLE, .08 * i)); d.ellipse([k1[0] - 60, k1[1] - 50, k1[0] + 60, k1[1] + 50], fill=light_of(ECAILLE, .08))
        tip = (k2[0] + 30 * math.cos(a), k2[1] - 230); d.polygon([(k2[0] - 50, k2[1] + 10), (k2[0] + 50, k2[1] + 10), (tip[0] + 30, tip[1] + 90), tip, (tip[0] - 10, tip[1] + 120)], fill=(226, 216, 176))
        d.line([(k2[0] - 30, k2[1]), (tip[0] - 5, tip[1] + 60)], fill=(255, 250, 230), width=6); pts.append(tip)
    for _ in range(140):
        r_ = np.random.default_rng(len(pts) + _); x_, y_ = pc[0] + r_.uniform(-300, 300), pc[1] + r_.uniform(-150, 700); q_ = r_.uniform(14, 34); d.ellipse([x_ - q_, y_ - q_ * .7, x_ + q_, y_ + q_ * .7], fill=jit(ECAILLE, r_, 18))
    relief(img, horreur(ims, 5, .6, .8), 0, 0, 900, 1.0); d = ImageDraw.Draw(img, "RGBA")
    for x, y in pts: d.line([(x, 300), (x, y)], fill=(240, 255, 240, 220), width=8); d.line([(x + 6, 440), (x + 6, y)], fill=(20, 30, 20, 120), width=4)
    d.line([(120, 200), (520, 840)], fill=(230, 255, 240, 34), width=40); return secoue(img, t, 5 + 4 * abs(S(t * 20)))
def v_fissure(t, e, u):                      # 19. une fissure traverse le verre
    img, _ = cuve2d(t, 1.0, lift=320, h=1060, jaw=.2, yeux=1.0, paup=1.0, fissure=vite(u, .1, .8)); return secoue(camc(img, t, 1.3 - .2 * E(u), (540, 860)), t, 16 * pic(u, .15, .08) + 8 * pic(u, .5, .08))
def v_recule(t, e, u):                       # 19b. tu recules dans la salle
    c = F.marche(Cam(z=3.6 - 2.2 * E(u), champ=70), t, 1.2, 1.4); return salle(c, t, "fissure")
def v_parle(t, e, u):                        # 20. il te parle
    img, _ = gros_plan(t, 780, 2700, None, jaw=.15 + .55 * M.PARLE, yeux=1.0 + M.PARLE, paup=1.0, fissure=.8); return secoue(cam(img, t, 1.05 + .2 * E(u), (540, 900)), t, 10 * M.PARLE)
def bouton(img, t, k, presse):
    chaud(); ims, d, P = calque(0, 0, W, H, 1.0, (60, 60, 60)); d.rounded_rectangle([200, 560, 880, 1500], 40, fill=(56, 60, 58)); d.rounded_rectangle([230, 590, 850, 1470], 30, fill=(74, 80, 76))
    d.rounded_rectangle([300, 660, 780, 860], 14, fill=(220, 182, 44)); d.text((540, 715), TL("RÉSERVE"), font=police(70), fill=(30, 20, 14), anchor="mm"); d.text((540, 805), TL("D'ACIDE"), font=police(70), fill=(30, 20, 14), anchor="mm")
    cy = 1150 + 40 * presse; d.ellipse([340, 960, 740, 1360], fill=(30, 30, 30)); d.ellipse([370, cy - 170, 710, cy + 170], fill=(150, 20, 16)); d.ellipse([400, cy - 160, 680, cy + 120], fill=(210, 36, 30)); d.ellipse([440, cy - 130, 540, cy - 60], fill=(250, 120, 110))
    relief(img, ims, 0, 0, 900, 1.0)
    bras(img, (760 - 160 * k, 1900 - 720 * k), (1100, 2600), 220, 1.0); return img
def v_bouton(t, e, u):                       # 21. tu écrases le bouton de la réserve
    k = vite(u, 0, .5); pr = 1.0 if u > .5 else 0.0; img = bouton(mur_flou(), t, k, pr)
    if u > .5: lueur(img, 540, 1150, 500, (255, 60, 40), .4 * (1 - vite(u, .5, 1)))
    return secoue(img, t, 30 * pic(u, .52, .1))
def v_cascade(t, e, u):                      # 21b. tout l'acide se déverse sur lui
    img, _ = cuve2d(t, .85 + .15 * E(u), lift=200, jaw=.2, yeux=1.0, paup=1.0, cascade=1.0, fissure=.8); return secoue(camc(img, t, 1.15, (540, 820)), t, 7)
def v_leve(t, e, u):                         # 22. il ne fume plus : il se lève
    k = E(u); img, _ = cuve2d(t, 1.0, lift=200 + 220 * k, h=1000 + 120 * k, jaw=.15 + .3 * k, yeux=1.0, paup=1.0, fissure=.8 + .2 * k); return secoue(camc(img, t, 1.2 - .1 * k, (540, 800 - 150 * k)), t, 6 + 10 * pic(u, .5, .2))
def v_sourire(t, e, u):                      # 23. couvert d'acide… il te sourit, la vitre éclate
    k = E(u); img, _ = gros_plan(t, 820 + 40 * k, 2500 + 700 * vite(u, .5, .85), None, jaw=.2 + .45 * k + .3 * M.PARLE, yeux=1.4, paup=1.0, fissure=.8 + .2 * k)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(10): x = 300 + i * 52; y = 1050 + ((t * 300 + i * 97) % 500); d.line([(x, y), (x, y + 40)], fill=(150, 255, 120, 180), width=8)
    if u > .7: fissures(d, 540, 760, 1.0, 11, 22, 260)
    return secoue(rouge(img, .4 * k), t, 6 + 34 * pic(u, .72, .1))
def v_A(t, e, u):                            # A : tu cours vers la porte
    c = F.marche(Cam(z=2.0 - 5.5 * u, lacet=math.pi, champ=88), t, 2.2, .8); img = salle(c, t, flou_avant=.4); mains_course(img, t); return secoue(img, t, 8)
def v_B(t, e, u): return v_bouton(t, e, (u * 2) % 1)          # B : tu verses encore l'acide
def v_dec(t, e, u): return coeur(v_sourire(t, e, .2 + .4 * u), t, 1 + 2 * u)
def v_fin(t, e, u): return v_sourire(t, e, u * .6)
def v_garde(t, e, u):                        # (court) tu surveilles la cuve, seul
    c = F.marche(Cam(z=2.0 + .6 * e, champ=66, lacet=.08 * S(e * 1.3)), t, .3, .2); return salle(c, t, "plein")
def v_pompe_stop(t, e, u): return v_pompe(t, e, .3 + .7 * u)

SHOTS = {0: [(0, v_griffure), (.5, v_peau_main)], 1: [(0, v_silhouette), (.5, v_ecailles)], 2: [(0, v_dossier)], 3: [(0, v_essais)], 4: [(0, v_regle), (.55, v_couvert)],
         5: [(0, v_entree)], 6: [(0, v_ligne)], 7: [(0, v_horloge)], 8: [(0, v_pompe)], 9: [(0, v_baisse), (.55, v_jauge)], 10: [(0, v_tete)], 11: [(0, v_repousse)],
         12: [(0, v_oeil)], 13: [(0, v_manivelle)], 14: [(0, v_replonge)], 15: [(0, v_fumee)], 16: [(0, v_calme)], 17: [(0, v_vanne_vite), (.45, v_habitue)],
         18: [(0, v_griffe)], 19: [(0, v_fissure), (.55, v_recule)], 20: [(0, v_parle)], 21: [(0, v_bouton), (.45, v_cascade)], 22: [(0, v_leve)], 23: [(0, v_sourire)],
         24: [(0, v_A), (.27, v_B), (.50, v_dec)], 25: [(0, v_fin)],
         26: [(0, v_garde), (.42, v_pompe_stop)], 27: [(0, v_ecailles), (.45, v_dossier)], 28: [(0, v_leve), (.42, v_sourire)]}
PLAN_CHOIX, CHOIX_ANIME, PARLANTS = 24, True, (20, 23, 28)
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(29)}
ICONES = {"A": (24, .12), "B": (24, .38)}
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u); return (f or v_griffure)(t, el, ul).convert("RGB")
