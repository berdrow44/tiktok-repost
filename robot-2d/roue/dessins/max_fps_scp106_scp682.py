# SUITE « l'échelle » : SCP-106 contre SCP-682, 100 % PREMIÈRE PERSONNE (3D fps3d + plans 2D vus par toi).
# plan(i, e, u, t) : i = scène (0 à 20) ; 21 = choix A / B ; 22 = appel à commenter ; 100 / 101 = portraits du duel.
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.dirname(ICI))
from max2d import *
import max2d as M
import fps3d as F
from langue import L as TL
from horreur_peau import horreur
from max_roue_scp096 import debris
from max_scp049 import beton
from max_scp106_loup_garou import vieux, main_noire, froid, chaud, tache, flou
import max_scp106_scp096 as P
from max_scp106_scp096 import bras, paupiere, jambes, MANCHE
import max_fps_scp106_scp096 as T
from max_fps_scp106_scp096 import s106, mains_course, secoue, rouge, coeur, torche, H106

DEC, fond, ROUES = P.DEC, P.fond, P.ROUES
S = math.sin
def E(u): return ease(u)
def vite(u, a, b): return ease((u - a) / (b - a))
ECAILLE = (92, 100, 58)

# ================= SCP-682 =================
def reptile(img, x, y, h, jaw=.4, walk=None, tete=0.0, ronge=0.0, yeux=1.0):
    """le reptile indestructible, de face, pieds en y, hauteur h : dos à pointes, pattes griffues, gueule énorme."""
    f = 1.4 if h < 1500 else 1.0
    x0, y0, x1, y1 = int(max(x - .66 * h, -200)), int(max(y - 1.12 * h, -200)), int(min(x + .66 * h, W + 200)), int(min(y + .06 * h, H + 200))
    ims, d, Pt = calque(x0, y0, x1, y1, f, ECAILLE)
    N = M.NOW; r = np.random.default_rng(682); c = ECAILLE; dk = shade_of(c, .38); lt = light_of(c, .16)
    pas_ = S(walk) if walk is not None else 0.0
    br = .008 * S(N * 2.6)
    q = lambda u, v: Pt(x + u * h, y - v * h)
    poly = lambda pts, col: d.polygon([q(*p) for p in pts], fill=col)
    def ell(u, v, a, b, col): d.ellipse([*q(u - a, v + b), *q(u + a, v - b)], fill=col)
    def membre(pts, w, col): limb(d, [q(*p) for p in pts], w * h * f, col)
    membre([(.20, .34), (.46, .24 + .02 * S(N * 1.7)), (.56, .10), (.40, .03)], .11, dk)            # queue
    for s in (-1, 1):                                    # pattes arrière
        a = .05 * max(0, pas_ * s)
        membre([(s * .24, .48), (s * .46, .34 + a), (s * .38, .05 + a)], .12, dk)
        for k in range(3): poly([(s * (.33 + k * .055), .06 + a), (s * (.37 + k * .055), .06 + a), (s * (.37 + k * .065), -.005 + a)], (206, 194, 150))
    ell(0, .56 + br, .36, .30, shade_of(c, .12))         # bosse du dos
    for k in range(11):                                  # pointes d'os
        a = math.pi * (k + .5) / 11; ux, vy = -math.cos(a) * .35, .56 + br + math.sin(a) * .29
        poly([(ux - .025, vy - .02), (ux - math.cos(a) * .11, vy + math.sin(a) * .11), (ux + .025, vy - .02)], (186, 174, 130))
    for _ in range(170):                                 # écailles
        u, v = r.uniform(-.33, .33), r.uniform(.32, .82)
        if (u / .34) ** 2 + ((v - .56) / .29) ** 2 < 1:
            k = r.uniform(.012, .034); ell(u, v + br, k, k * .7, jit(c, r, 20)); d.arc([*q(u - k, v + br + k * .7), *q(u + k, v + br - k * .7)], 20, 160, fill=dk, width=max(1, int(h * f * .004)))
    for s in (-1, 1):                                    # pattes avant
        a = .06 * max(0, -pas_ * s)
        membre([(s * .24, .56), (s * .40, .30 + a), (s * .27, .05 + a)], .135, c)
        ell(s * .27, .05 + a, .085, .048, c)
        for k in range(4):
            u = s * .27 + (k - 1.5) * .046; poly([(u - .016, .05 + a), (u + .016, .05 + a), (u + (k - 1.5) * .008, -.02 + a)], (222, 212, 170))
    for u, v, a, b in ((-.20, .66, .07, .09), (.23, .47, .06, .08)):   # chair à vif, côtes
        ell(u, v, a, b, (120, 44, 38))
        for k in range(3): d.line([q(u - a * .7, v + b * .5 - k * b * .5), q(u + a * .7, v + b * .3 - k * b * .5)], fill=(200, 188, 150), width=max(2, int(h * f * .009)))
    hx, hv = .03 * S(tete) + .006 * S(N * 2), .60 + br * 1.6 - .02 * abs(pas_)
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
        ell(hx + s * .12, hv + .12, .055, .042, (16, 8, 6)); ell(hx + s * .115, hv + .118, .038, .027, (255, 186, 30)); ell(hx + s * .115, hv + .118, .007, .027, (10, 4, 2))
        ell(hx + s * .045, hv - .015, .018, .014, (16, 8, 6))
        for k in range(2): poly([(hx + s * (.13 + k * .05), hv + .21), (hx + s * (.20 + k * .07), hv + .34 - k * .04), (hx + s * (.18 + k * .04), hv + .19)], (188, 176, 130))
    for k in range(10):                                  # crocs
        u = hx - .15 + k * .0333; lg = r.uniform(.04, .085) * (1.25 if k in (1, 8) else 1)
        poly([(u - .014, hv - .045), (u + .014, hv - .045), (u + r.uniform(-.01, .01), hv - .045 - lg)], jit((222, 214, 176), r, 16))
    for k in range(7):
        u = hx - .09 + k * .03; lg = r.uniform(.035, .065)
        poly([(u - .012, hv - .115 - o), (u + .012, hv - .115 - o), (u + r.uniform(-.008, .008), hv - .115 - o + lg)], jit((212, 202, 160), r, 16))
    if ronge > 0:                                        # la pourriture noire de 106
        rr = np.random.default_rng(106)
        for i in range(int(22 * ronge) + 1):
            u, v = rr.uniform(-.30, .30), rr.uniform(.14, .80); k = rr.uniform(.02, .06) * min(1, ronge * 1.6)
            if abs(u - hx) < .17 and abs(v - hv - .11) < .07: continue        # les yeux restent visibles
            poly([(u + math.cos(a) * k * rr.uniform(.5, 1.6), v + math.sin(a) * k * rr.uniform(.4, 1.3)) for a in np.linspace(0, 6.28, 12)], (20, 11, 8))
            poly([(u - k * .25, v), (u + k * .25, v), (u + rr.uniform(-.01, .01), v - k - rr.uniform(.03, .11))], (20, 11, 8))
    relief(img, horreur(ims, 23, .8, .9), x0, y0, min(h, 1500), f)
    if yeux > 0:
        for s in (-1, 1): lueur(img, x + (hx + s * .115) * h, y - (hv + .118) * h, max(8, .06 * h), (255, 176, 30), .75 * yeux)

H682 = 1.95
def s682(t, v=8, jaw=.5, ronge=0.0):
    k = int(t * v / (2 * math.pi) * 8) % 8 if v else 0
    def d(im): M.horloge(k * .2); reptile(im, 540, 1650, 900, jaw=jaw, walk=k * math.pi / 4 if v else None, ronge=ronge)
    return F.sprite(("682", k, jaw, ronge, bool(v)), d, 900)

def cam3d(t, z, v=.2, peur=.8, **k): return F.marche(F.Cam(z=z, **k), t, v, peur)
def mains_peur(img, t, y=1500, a=170):
    chaud(); j = 18 * S(t * 37)
    for s in (-1, 1): bras(img, (540 + s * 260 + j * s, y + j), (540 + s * 560, 2450), a)

# ================= décors 2D =================
def puits(img, t, defile=0.0, bas=False):
    """puits de l'échelle : parois en béton, deux montants et des barreaux qui défilent."""
    d = ImageDraw.Draw(img); d.rectangle([0, 0, W, H], fill=(14, 16, 17))
    vx, vy = (540, 900) if bas else (540, 520)
    for i in range(13, -1, -1):
        k = ((i + (defile % 1)) / 13) ** 1.8
        r = 90 + 900 * k; g = int(20 + 84 * min(1, k * 1.4))
        d.rounded_rectangle([vx - r, vy - r * 1.35, vx + r, vy + r * 1.35], int(r * .25), outline=(g, g + 6, g + 2), width=max(3, int(34 * k)))
    for i in range(12, -1, -1):
        k = ((i + (defile % 1)) / 12) ** 1.7
        y = vy + 60 + 1150 * k if not bas else vy + 30 + 980 * k
        w = 60 + 340 * k
        d.line([(vx - w, y), (vx + w, y)], fill=(int(60 + 110 * k), int(56 + 100 * k), int(48 + 84 * k)), width=max(4, int(46 * k)))
        d.line([(vx - w, y - 16 * k), (vx + w, y - 16 * k)], fill=(int(90 + 130 * k), int(86 + 120 * k), int(74 + 100 * k)), width=max(1, int(8 * k)))
    for s in (-1, 1): d.line([(vx + s * 60, vy + 60), (vx + s * 470, H)], fill=(126, 110, 90), width=40)

def mains_echelle(img, t, f=7.0, y=1180):
    chaud()
    for s in (-1, 1):
        a = S(t * f) * s
        bras(img, (540 + s * 290, y - 260 * a), (540 + s * 520, 2450), 160, .55)

CUVE_NOM = "cuve682"
def cuve_base():
    c = Cv(); beton(c, 0, 0, W, H, (88, 94, 90), 682, 320, 300)
    c.rr((70, 380, 1010, 1420), 40, (60, 56, 50)); c.rr((110, 420, 970, 1380), 24, (14, 26, 18))
    for x in range(100, 1000, 90): c.e((x, 392, x + 18, 410), (150, 140, 120)); c.e((x, 1392, x + 18, 1410), (150, 140, 120))
    c.rr((300, 220, 780, 340), 10, (220, 182, 44)); c.d.text((1080, 560), TL("CUVE 682"), font=police(84), fill=(30, 20, 14), anchor="mm")
    c.r((0, 1500, W, H), (48, 48, 46))
    for x in (40, 1040): c.l([(x, 0), (x, 1500)], 44, (96, 82, 62)); c.l([(x - 12, 0), (x - 12, 1500)], 8, (150, 134, 108))
    c.light([(540, 900, 620, 760, (.66, .95, .66), .7), (540, 250, 500, 260, (1.0, .9, .66), .6)], (.30, .34, .34)); c.noise(5, 6)
    return c.out()

def cuve(t, niveau=1.0, corps=True, ouvert=0.0, k=1.0, fissure=0.0):
    """la vitre de la cuve : acide vert jusqu'à `niveau`, le reptile dedans, ses yeux qui s'ouvrent."""
    if CUVE_NOM not in DEC: DEC[CUVE_NOM] = cuve_base
    img = decor(CUVE_NOM, cuve_base)
    dedans = img.crop((110, 420, 970, 1380))
    if corps:
        z = Image.new("RGB", (W, H), (0, 0, 0)); z.paste(dedans, (110, 420)); froid(1.0, (0, -1))
        reptile(z, 540, 1440, 900 * k, jaw=.2 + .5 * ouvert, ronge=0, yeux=ouvert)
        dedans = z.crop((110, 420, 970, 1380))
    d = ImageDraw.Draw(dedans)
    if niveau > 0:
        y = int(960 * (1 - niveau * .93))
        ac = Image.new("RGB", dedans.size, (54, 150, 44)); m = Image.new("L", dedans.size, 0); dm = ImageDraw.Draw(m)
        dm.polygon([(0, y + 14 * S(t * 5)), (290, y - 12 * S(t * 4)), (570, y + 12 * S(t * 6)), (860, y - 14 * S(t * 5)), (860, 960), (0, 960)], fill=150)
        dedans = Image.composite(ac, dedans, m); d = ImageDraw.Draw(dedans)
        for i in range(16):
            bx = (i * 137) % 860; by = y + (960 - y) * (1 - ((t * (.25 + (i % 5) * .06) + i * .19) % 1)); q = 6 + i % 4 * 4
            d.ellipse([bx - q, by - q, bx + q, by + q], outline=(190, 255, 160), width=3)
    img.paste(dedans, (110, 420)); d = ImageDraw.Draw(img)
    d.line([(160, 480), (330, 460)], fill=(190, 220, 200), width=10); d.line([(150, 540), (150, 800)], fill=(150, 190, 170), width=8)
    if fissure > 0:
        r = np.random.default_rng(9)
        for i in range(13):
            a = i / 13 * 6.28; p = [(540, 900)]
            for j in range(1, 6): p.append((540 + math.cos(a + r.uniform(-.2, .2)) * j * 96 * fissure, 900 + math.sin(a + r.uniform(-.2, .2)) * j * 108 * fissure))
            d.line(p, fill=(222, 244, 232), width=6)
    return img

def levier(img, k, t):
    """gros levier rouge sur le mur ; k = 0 levé, 1 baissé"""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([250, 420, 830, 1380], 30, fill=(70, 74, 72), outline=(20, 20, 20), width=12)
    d.rounded_rectangle([290, 460, 790, 640], 14, fill=(220, 182, 44))
    d.text((540, 550), TL("VIDANGE"), font=police(88), fill=(30, 20, 14), anchor="mm")
    d.rounded_rectangle([500, 700, 580, 1300], 30, fill=(18, 16, 16))
    y = 730 + 500 * k
    d.line([(540, 1000), (540, y)], fill=(150, 150, 156), width=56); d.ellipse([440, y - 100, 640, y + 100], fill=(176, 30, 26), outline=(50, 8, 8), width=12)
    d.ellipse([480, y - 66, 540, y - 20], fill=(236, 110, 96))
    lueur(img, 540, 250, 420, (255, 50, 36), .25 + .3 * max(0, S(t * 9)))
    return (540, y)

def mur_local(t, seed=33):
    c = DEC.get("mur682")
    if c is None:
        def f():
            c = Cv(); beton(c, 0, 0, W, H, (92, 96, 90), seed, 360, 320); c.r((0, 1480, W, 1540), (150, 44, 34)); c.noise(5, 4); c.light([(540, 800, 640, 800, (1.0, .9, .7), .8)], (.28, .3, .34)); return c.out()
        DEC["mur682"] = f
    return decor("mur682", DEC["mur682"])

def dossier(img, t, y):
    ims, d, Pt = calque(60, 100, 1020, 1900, 1.3)
    tx = lambda x, yy, s, z, c=(40, 34, 32): d.text(Pt(x, yy + y), s, font=police(z * 1.3), fill=c, anchor="mm")
    q = lambda pts, c: d.polygon([Pt(a, b + y) for a, b in pts], fill=c)
    q([(160, 420), (920, 400), (942, 1500), (180, 1530)], (196, 158, 96)); q([(206, 470), (880, 454), (896, 1460), (222, 1480)], (236, 230, 212))
    tx(545, 560, "SCP-682", 106, (150, 30, 26)); tx(545, 690, TL("REPTILE"), 62); tx(545, 770, TL("INDESTRUCTIBLE"), 62)
    d.rectangle([*Pt(300, 850 + y), *Pt(790, 1290 + y)], fill=(40, 40, 34)); tx(545, 1390, TL("NE PAS LIBÉRER"), 62, (150, 30, 26))
    relief(img, ims, 60, 100, 900, 1.3)
    z = img.copy(); froid(); reptile(z, 545, 1280 + y, 420, jaw=.6); img.paste(z.crop((300, int(max(0, 850 + y)), 790, int(min(H, 1290 + y)))), (300, int(max(0, 850 + y)))) if 0 <= 850 + y < H - 440 else None
    for s in (-1, 1): bras(img, (540 + s * 440, 1500 + y), (540 + s * 640, 2400), 150)

# ================= plans =================
def v_echelle(t, e, u):           # tu grimpes : tes mains se relaient sur les barreaux
    img = Image.new("RGB", (W, H)); froid(); puits(img, t, e * 2.4); lueur(img, 540, 420, 300, (255, 240, 200), .5); mains_echelle(img, t, 9)
    return cam(img, t, 1.08, (540 + 26 * S(t * 4.5), 960 + 30 * abs(S(t * 9))), shake=4)
def v_regard_bas(t, e, u):        # tu regardes en bas : une tache noire au fond
    img = Image.new("RGB", (W, H)); froid(); puits(img, t, -e * .4, True); tache(img, 540, 900, 110 + 110 * E(u), 120 + 130 * E(u), t)
    mains_echelle(img, t, 3, 1700); return cam(img, t, 1.05 + .12 * u, (540, 900), shake=3)
def v_flaque_monte(t, e, u):      # la flaque monte, sa main sort
    img = Image.new("RGB", (W, H)); froid(1.2); puits(img, t, -e * 1.2, True); q = E(u); tache(img, 540, 920, 240 + 330 * q, 280 + 420 * q, t)
    main_noire(img, 540, 1000, 430 + 40 * S(t * 7), 1400 + 120 * q, 70 + 50 * q, t); return cam(img, t, 1.05, shake=6 + 8 * u)
def v_pieds_echelle(t, e, u):     # tes jambes sur les barreaux, le noir t'attrape presque
    img = Image.new("RGB", (W, H)); froid(); puits(img, t, -e * 2.0, True); tache(img, 540, 900, 560, 640, t); chaud(); jambes(img, t, .3 + .3 * S(t * 9))
    main_noire(img, 200, 500, 300 + 200 * E(u), 900 + 280 * E(u), 100, t); return secoue(img, t, 18)
def v_trappe(t, e, u):            # tu pousses la trappe, la lumière entre
    img = Image.new("RGB", (W, H)); froid(); puits(img, t, e * 1.5); q = vite(u, .1, .8); d = ImageDraw.Draw(img)
    d.ellipse([180, 180, 900, 900], fill=(190, 214, 210)); d.ellipse([180 + 620 * q, 180 - 420 * q, 900 + 620 * q, 900 - 420 * q], fill=(58, 58, 54), outline=(20, 20, 20), width=24); lueur(img, 540, 540, 620, (220, 240, 230), .35 * q)
    chaud()
    for s in (-1, 1): bras(img, (540 + s * 260 + 300 * q * (s > 0), 800 - 260 * q), (540 + s * 520, 2450), 160)
    return cam(img, t, 1.05 + .2 * u, (540, 700), shake=7)
def v_couloir(t, e, u):           # tu te relèves dans le couloir, la lampe balaie
    k = vite(u, 0, .45); c = cam3d(t, 1.0 + 2.2 * E(u), 1.2, .6, y=-.75 * (1 - k), tangage=-.45 * (1 - k), lacet=.3 * S(e * 3), lampe=1.2)
    return torche(F.vue(c, t), t, 60 * S(t * 5.6))
def v_pourrit(t, e, u):           # demi-tour : la trappe pourrit
    k = vite(u, 0, .25); c = cam3d(t, 7.0, .3, .8, lacet=math.pi * k, tangage=-.3 * k, lampe=1.3)
    return secoue(F.vue(c, t, taches=[("sol", 0, 3.6, .3 + 1.2 * E(u), .3 + 1.2 * E(u), 1)], flou_lacet=.8 * max(0, 1 - abs(u - .14) / .12)), t, 6)
def v_recule(t, e, u):
    c = cam3d(t, 7.0 - 1.0 * u, 1.3, 1.2, lacet=math.pi, tangage=-.28)
    img = F.vue(c, t, taches=[("sol", 0, 3.6, 1.5 + .5 * u, 1.5 + .5 * u, 1)]); froid(1.2); main_noire(img, 560, 1420, 520 + 30 * S(t * 8), 1380 - 420 * E(u), 90, t); return secoue(img, t, 10)
def v_course(t, e, u):
    c = cam3d(t, 7.0 + 6.0 * u, 2.2, .6, champ=90, fond=15); img = F.vue(c, t, flou_avant=.35); mains_course(img, t); return secoue(img, t, 9)
def v_bloquee(t, e, u): return T.v_bloquee(t, e, u)
def v_vitre(t, e, u):             # la vitre : une silhouette dans l'acide
    img = cuve(t, 1.0); return cam(img, t, 1.0 + .12 * E(u), (540 + 16 * S(t * 2), 930), shake=2)
def v_vitre_main(t, e, u):        # tu poses la main sur la vitre
    img = cuve(t, 1.0); img = cam(img, t, 1.35, (540, 900)).copy(); chaud(); bras(img, (780, 1800 - 620 * vite(u, 0, .6)), (1100, 2450), 170); return cam(img, t, 1.03, shake=3)
def v_dossier(t, e, u):
    img = assombrir(mur_local(t), .35); chaud(); dossier(img, t, int(900 * (1 - vite(u, 0, .25)) + 8 * S(t * 3))); return img
def v_oeil_dossier(t, e, u):      # tu lèves les yeux : sa tête contre la vitre
    img = cuve(t, 1.0, True, vite(u, .2, .6), 1.35); return cam(img, t, 1.3 + .5 * E(u), (540, 860), shake=4)
def v_main_sol(t, e, u):          # une main noire traverse le sol
    c = cam3d(t, 2.0, .2, 1.2, tangage=-.62); img = F.vue(c, t, taches=[("sol", .2, 3.4, .9, .9, 1)]); froid(1.2)
    q = vite(u, .1, .7); main_noire(img, 700, 1100, 720 - 120 * q, 1100 - 420 * q, 130, t); return secoue(img, t, 20 * max(0, 1 - abs(u - .3) / .2) + 4)
def v_pieds_main(t, e, u):        # elle frôle tes pieds, tu recules
    c = cam3d(t, 2.0 - .8 * u, 1.4, 1.5, tangage=-.7); img = F.vue(c, t, taches=[("sol", 0, 2.6, .9 + .5 * u, .9 + .5 * u, 1)]); froid(); jambes(img, t, .2 + .5 * S(t * 11))
    main_noire(img, 1150, 900, 800 - 200 * E(u), 1250 + 100 * E(u), 100, t); return secoue(img, t, 14)
def v_sort(t, e, u):              # il sort du sol, lentement
    k = E(u); c = cam3d(t, 2.0, .1, .8, tangage=-.22 + .2 * k, lampe=1.2)
    return F.vue(c, t, [(s106(t, 0, "repos", .5 + .5 * k), 0, 4.8, H106, {"sol": F.SOL - 2.0 * (1 - k), "coupe": True})], [("sol", 0, 4.8, 1.2, 1.1, 1)])
def v_sourire(t, e, u):
    img = P.base(100, e, u, t); return secoue(img, t, 5 + 8 * u)
def v_levier(t, e, u):
    img = mur_local(t); levier(img, 0, t); return cam(img, t, .98 + .22 * E(u) + .02, (540, 900), shake=3)
def v_main_levier(t, e, u):       # ta main s'approche, hésite
    img = mur_local(t); y = levier(img, 0, t)[1]; chaud(); q = vite(u, 0, .7); bras(img, (760 - 170 * q + 10 * S(t * 33), 1500 - 700 * q), (1150, 2450), 170); return cam(img, t, 1.2, (540, 850), shake=4)
def v_oeil682(t, e, u):           # son œil, énorme, derrière la vitre
    img = assombrir(cuve(t, 1.0, False), .4); froid(1.4, (.4, -.8)); reptile(img, 800, 2830, 2600, jaw=.25 + .2 * u, yeux=.55); return cam(img, t, 1.0 + .2 * u, (500, 900), shake=4)
def v_hesite(t, e, u):            # tes deux mains qui tremblent devant la vitre
    img = assombrir(cuve(t, 1.0, True, 1, 1.2), .25); mains_peur(img, t, 1350); return coeur(img, t, 2.4)
def v_approche(t, e, u):          # il avance vers toi
    c = cam3d(t, 2.0 - .5 * u, .8, 1.2, lampe=1.3)
    return secoue(F.vue(c, t, [(s106(t, 6, "tend"), .15 * S(t * 3), 5.8 - 2.6 * E(u), H106)], [("d", 4.0, 0, 1.0, 1.0, 1)]), t, 7)
def v_tire(t, e, u):              # tu tires le levier d'un coup
    q = vite(u, .15, .5); img = mur_local(t); x, y = levier(img, q, t); chaud(); bras(img, (x + 30, y + 30), (1150, 2450), 190, .5); return cam(img, t, 1.1, (540, 960), shake=26 * max(0, 1 - abs(u - .5) / .15) + 4)
def v_vidange(t, e, u):           # l'acide descend
    img = cuve(t, 1.0 - .95 * E(u), True, 0); return cam(img, t, 1.1, (540, 930 + 90 * u), shake=8)
def v_yeux_ouvrent(t, e, u):      # les yeux jaunes s'ouvrent
    img = cuve(t, .05, True, vite(u, .25, .5), 1.45); return cam(img, t, 1.35 + .35 * E(u), (540, 780), shake=4 + 14 * vite(u, .4, .7))
def v_explose(t, e, u):           # la vitre éclate, il bondit
    q = vite(u, .25, .75)
    if u < .3: img = cuve(t, 0, True, 1, 1.3, fissure=vite(u, 0, .3)); return cam(img, t, 1.1, (540, 900), shake=22)
    img = cuve(t, 0, False, 0, 1, fissure=1.0); froid(1.3, (.3, -.8)); reptile(img, 540, 1600 + 400 * q, 900 + 800 * q, jaw=.9, walk=t * 12)
    debris(img, e * .9, 70, 540, 900, (196, 230, 220), 1900, 4, 1700, (10, 40)); return secoue(img, t, 30 * (1 - .5 * q))
def v_rugit(t, e, u):             # sa gueule devant ton visage
    c = cam3d(t, 2.0, .3, 2.0, champ=84, tangage=.05, lampe=1.3)
    return secoue(F.vue(c, t, [(s682(t, 0, 1.0), 0, 3.6 - 1.0 * E(u), H682)]), t, 20 + 12 * S(t * 13))
def v_charge(t, e, u):            # il te dépasse et fonce sur le Vieil Homme
    k = E(u); c = cam3d(t, 2.0, .6, 1.2, lampe=1.3, lacet=.16 - .16 * k)
    img = F.vue(c, t, [(s106(t, 4, "haut"), 0, 6.2, H106), (s682(t, 15, .9), 1.3 - 1.3 * k, 2.4 + 3.0 * k, H682)], flou_avant=.14); return secoue(img, t, 16)
def v_ecrase(t, e, u):            # il l'écrase au sol
    k = vite(u, 0, .4); c = cam3d(t, 2.6, .4, 1.6, tangage=-.12, lampe=1.3)
    img = F.vue(c, t, [(s106(t, 0, "haut"), .2, 4.9, H106, {"sol": F.SOL - 1.5 * k, "coupe": True}), (s682(t, 10, .8), 0, 4.6, H682)], [("sol", 0, 4.6, 1.6, 1.3, 1)])
    debris(img, e, 40, 540, 1300, (128, 130, 124), 1500, 4); return secoue(img, t, 34 * max(0, 1 - abs(u - .4) / .2) + 6)
def v_machoires(t, e, u):         # les mâchoires se referment sur lui
    img = assombrir(flou("soussol", 8), .2); froid(1.3, (.4, -.8)); vieux(img, 540 + 12 * S(t * 29), 1780, 1150, rire=.8, aL=(120, 160), aR=(120, 160))
    q = vite(u, .1, .55); d = ImageDraw.Draw(img)
    for s, y in ((1, 60 + 520 * q), (-1, 1880 - 520 * q)):
        d.polygon([(0, 0 if s > 0 else H), (W, 0 if s > 0 else H), (W, y - s * 40), (820, y + s * 10), (540, y - s * 60), (260, y + s * 10), (0, y - s * 40)], fill=(58, 66, 36))
        for i in range(8):
            x = 70 + i * 134; yy = y + s * (60 - 110 * (1 - abs(x - 540) / 540)) * .5 - s * 24; lg = 110 + 130 * (i in (1, 6)) + 40 * ((i * 7) % 3)
            d.polygon([(x - 48, yy), (x + 48, yy), (x + 9 * ((i % 3) - 1), yy + s * lg)], fill=(222, 212, 172), outline=(70, 50, 30))
        d.line([(0, y - s * 46), (260, y + s * 4), (540, y - s * 66), (820, y + s * 4), (W, y - s * 46)], fill=(112, 32, 32), width=44, joint="curve")
    return secoue(img, t, 36 * max(0, 1 - abs(u - .55) / .14) + 5)
def v_secoue(t, e, u):            # il le secoue dans tous les sens
    c = cam3d(t, 2.4, .5, 2.0, lampe=1.3, roulis=6 * S(t * 7))
    x = .7 * S(t * 9); img = F.vue(c, t, [(s106(t, 0, "haut"), x, 4.3, H106 * .8, {"sol": F.SOL + .5}), (s682(t, 12, .25), x * .5, 4.4, H682)], flou_lacet=.05); return secoue(img, t, 18)
def v_reforme(t, e, u):           # il passe à travers, il se reforme derrière le reptile
    k = E(u); c = cam3d(t, 2.2, .2, .8, lampe=1.3)
    return F.vue(c, t, [(s106(t, 3, "tend"), -.9, 4.9, H106, {"sol": F.SOL - 1.8 * (1 - k), "coupe": True}), (s682(t, 0, .5), .45, 4.4, H682)], [("sol", -.9, 4.9, .9, .9, 1)])
def v_rire(t, e, u):              # il rit, gros plan
    img = assombrir(flou("soussol", 9), .3); froid(1.4, (.4, -.8)); vieux(img, 540, 3500 + 120 * u, 2850 + 200 * u, rire=.6 + .4 * S(t * 11), yeux=1, aL=(10, 10), aR=(10, 10)); return secoue(img, t, 6)
def v_ronge(t, e, u):             # la pourriture ronge sa peau
    img = assombrir(flou("soussol", 8), .2); froid(1.3, (.4, -.8)); reptile(img, 540, 1950, 1400, jaw=.5 + .3 * S(t * 9), ronge=E(u))
    main_noire(img, 1150, 500, 780 - 80 * u, 1000, 110, t); return secoue(img, t, 10)
def v_hurle682(t, e, u):
    c = cam3d(t, 2.2, .3, 2.0, tangage=.04, lampe=1.3)
    return secoue(rouge(F.vue(c, t, [(s682(t, 6, 1.0, 1.0), 0, 3.8, H682)]), .5 * u), t, 24)
def v_sol_noir(t, e, u):          # le sol devient noir sous leurs pattes
    c = cam3d(t, 2.0, .3, 1.0, tangage=-.18, lampe=1.3); r = .5 + 1.9 * E(u)
    return secoue(F.vue(c, t, [(s682(t, 9, .7, .7), 0, 4.5, H682)], [("sol", 0, 4.4, r, r, 1)]), t, 10)
def v_griffes(t, e, u):           # ses griffes rayent le béton, le noir l'aspire
    img = assombrir(mur_local(t), .4); froid(1.2); tache(img, 540, 420, 640, 520 + 150 * u, t)
    y = 1350 - 420 * E(u); ims, d, Pt = calque(0, 0, W, H, 1.0, ECAILLE)
    limb(d, [Pt(540, y - 640), Pt(560, y - 280)], 250, ECAILLE); limb(d, [Pt(560, y - 280), Pt(540, y - 80)], 200, ECAILLE)
    d.ellipse([*Pt(370, y - 190), *Pt(710, y + 80)], fill=ECAILLE)
    bouts = []
    for i in range(4):
        x = 390 + i * 100; bx = x + (i - 1.5) * 62; limb(d, [Pt(x, y), Pt(bx, y + 170)], 74, ECAILLE)
        d.polygon([Pt(bx - 34, y + 160), Pt(bx + 34, y + 160), Pt(bx - 6, y + 300)], fill=(226, 216, 176)); bouts.append((bx - 6, y + 300))
    l = ImageDraw.Draw(img)
    for bx, by in bouts: l.line([(bx, by), (bx + 26, 1900)], fill=(206, 200, 184), width=14)
    relief(img, horreur(ims, 7, .8, .9), 0, 0, 900, 1.0); return secoue(img, t, 16)
def v_coule(t, e, u):             # il l'entraîne au fond
    k = E(u); c = cam3d(t, 2.2, .2, 1.0, tangage=-.14 - .12 * k, lampe=1.3); s = F.SOL - 2.3 * k
    return secoue(F.vue(c, t, [(s106(t, 0, "haut"), -.55, 4.3, H106, {"sol": s + .1, "coupe": True}), (s682(t, 9, .9, 1.0), .25, 4.5, H682, {"sol": s, "coupe": True})], [("sol", 0, 4.4, 1.9, 1.6, 1)]), t, 14)
def v_calme(t, e, u):             # la flaque se referme, plus un bruit
    r = 1.8 * (1 - .75 * E(u)); c = cam3d(t, 2.2, .15, .5, tangage=-.4, lampe=1.3)
    return torche(F.vue(c, t, taches=[("sol", 0, 4.2, r, r, 1)]), t, 230)
def v_remonte(t, e, u):           # il remonte, seul
    k = E(u); c = cam3d(t, 2.2, .1, 1.4, tangage=-.26 + .24 * k, lampe=1.2)
    return F.vue(c, t, [(s106(t, 0, "repos", 1.0), 0, 4.6 - .8 * k, H106, {"sol": F.SOL - 2.0 * (1 - k), "coupe": True})], [("sol", 0, 4.3, 1.2, 1.1, 1)])
def v_regarde(t, e, u):           # il te regarde et avance
    c = cam3d(t, 2.0, .4, 1.8, lampe=1.3, champ=74 - 8 * u)
    img = F.vue(c, t, [(s106(t, 5, "tend", 1.0), 0, 3.8 - 1.9 * E(u), H106)]); return secoue(rouge(img, .5 * u), t, 8 + 16 * u)
def v_optA(t, e, u):              # A : dans la cuve vide, il colle à la vitre
    img = assombrir(mur_local(t), .3); froid(); vieux(img, 540, 2000, 1400 + 200 * u, rire=.8, aL=(60, 120), aR=(60, 120))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 90, H], fill=(56, 52, 46)); d.rectangle([W - 90, 0, W, H], fill=(56, 52, 46)); d.rectangle([0, 0, W, 130], fill=(56, 52, 46)); d.line([(150, 220), (420, 190)], fill=(190, 220, 200), width=12)
    chaud(); bras(img, (880, 1900 - 500 * vite(u, 0, .6)), (1150, 2450), 170); return secoue(img, t, 6)
def v_optB(t, e, u):              # B : tu tournes la vanne, l'acide tombe
    img = mur_local(t); d = ImageDraw.Draw(img); cx, cy = 540, 1100; a = 5 * E(u)
    d.ellipse([cx - 320, cy - 320, cx + 320, cy + 320], outline=(176, 30, 26), width=64)
    for i in range(3): q = a + i * 1.047; d.line([(cx - 300 * math.cos(q), cy - 300 * math.sin(q)), (cx + 300 * math.cos(q), cy + 300 * math.sin(q))], fill=(150, 26, 22), width=40)
    for i in range(14):
        x = 90 + i * 70; y = ((t * 1.6 + i * .23) % 1) * 1500 * vite(u, .2, .6); d.line([(x, 0), (x + 4, y)], fill=(100, 210, 70), width=16); d.ellipse([x - 14, y - 10, x + 20, y + 40], fill=(150, 240, 100))
    chaud()
    for s in (-1, 1): q = a + (0 if s > 0 else math.pi); bras(img, (cx + 300 * math.cos(q * .25 + (0 if s > 0 else math.pi - math.pi / 4 * 0)), cy + 110 * S(q)), (540 + s * 620, 2450), 160, .5)
    return secoue(img, t, 10)
def v_decompte(t, e, u):          # il approche, tes yeux se ferment
    c = cam3d(t, 2.0 - .4 * u, .6, 1.2, lampe=1.1)
    img = F.vue(c, t, [(s106(t, 5, "tend", 1.0), 0, 5.2 - 2.8 * u, H106)])
    return paupiere(coeur(img, t, 1 + 2 * u), .1 + .3 * u + .1 * max(0, S(t * 5)))
def v_grogne(t, e, u):            # la flaque bouillonne derrière lui
    c = cam3d(t, 2.2, .1, .8, tangage=-.34, lampe=1.3)
    img = F.vue(c, t, taches=[("sol", 0, 4.4, 1.3 + .1 * S(t * 8), 1.3, 1)]); q = vite(u, .2, .9); z = img.copy(); froid(); reptile(z, 540, 1900 - 420 * q, 700, jaw=.4)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, W, 1240], fill=255); img.paste(z, (0, 0), m); return secoue(img, t, 8 + 14 * q)
def v_yeux_noir(t, e, u):         # le noir, puis son visage
    k = u > .5; c = cam3d(t, 2.0, .2, 1.2, lampe=.3 + .9 * k)
    img = F.vue(c, t, [(s106(t, 0, "tend" if k else "repos", 1.0), 0, 2.2 if k else 6.5, H106)]); return secoue(rouge(img, .7 * k), t, 34 * max(0, 1 - abs(u - .56) / .1))

def base(i, e, u, t):
    if i == 100: return P.base(100, e, u, t)
    img = assombrir(flou("soussol", 7), .15); froid(1.4, (.5, -.8)); reptile(img, 540, 1880 + 40 * u, 1250 + 90 * u, jaw=.25 + .6 * vite(u, .3, .6), tete=t * 3); motes(img, t, (0, 0, W, H), (220, 214, 190), 90); return img

SHOTS = {
 0: [(0, v_echelle), (.55, v_regard_bas)],
 1: [(0, v_flaque_monte), (.55, v_pieds_echelle)],
 2: [(0, v_trappe), (.5, v_couloir)],
 3: [(0, v_pourrit), (.55, v_recule)],
 4: [(0, v_course), (.5, v_bloquee)],
 5: [(0, v_vitre), (.55, v_vitre_main)],
 6: [(0, v_dossier), (.55, v_oeil_dossier)],
 7: [(0, v_main_sol), (.55, v_pieds_main)],
 8: [(0, v_sort), (.55, v_sourire)],
 9: [(0, v_levier), (.55, v_main_levier)],
 10: [(0, v_oeil682), (.55, v_hesite)],
 11: [(0, v_approche), (.55, v_tire)],
 12: [(0, v_vidange), (.55, v_yeux_ouvrent)],
 13: [(0, v_explose), (.55, v_rugit)],
 14: [(0, v_charge), (.55, v_ecrase)],
 15: [(0, v_machoires), (.55, v_secoue)],
 16: [(0, v_reforme), (.55, v_rire)],
 17: [(0, v_ronge), (.55, v_hurle682)],
 18: [(0, v_sol_noir), (.55, v_griffes)],
 19: [(0, v_coule), (.55, v_calme)],
 20: [(0, v_remonte), (.55, v_regarde)],
 21: [(0, v_optA), (.27, v_optB), (.50, v_decompte)],
 22: [(0, v_grogne), (.5, v_yeux_noir)],
}
PLAN_CHOIX = 21
CHOIX_ANIME = True
PARLANTS = (13, 17)
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
CAMERA = {100: [(0, 1.03, 540, 960, "c")], 101: [(0, 1.03, 540, 960, "c")]}
ICONES = {"A": (21, .12), "B": (21, .38)}
