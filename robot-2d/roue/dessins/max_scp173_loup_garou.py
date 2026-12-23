# Roues horreur « qualité max » : SCP-173 (la statue) contre un loup-garou, de nuit dans un entrepôt de confinement.
# plan(i, e, u, t) : i = scène ; n = 21 -> choix A / B, n + 1 -> appel à commenter ; 100 / 101 = portraits du duel.
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from max2d import *
import max2d as M
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from horreur_peau import horreur
from max_scp049 import beton, sol, lampe, d_couloir
from max_roue_scp096 import loup, neige, debris, lune, ciel, sil

S = math.sin
FROID = (.72, .92, 1.0); BETON = (176, 160, 136)

# ================= décors =================
def d_cell(porte_ouverte=False):
    c = Cv(); beton(c, 0, 0, W, 1380, (88, 104, 106), 173); sol(c, 1380, (72, 82, 84)); c.r((0, 1352, W, 1384), (48, 58, 60))
    c.rr((780, 230, 1010, 380), 8, (44, 52, 54)); [c.r((794, 246 + i * 20, 996, 256 + i * 20), (18, 22, 24)) for i in range(6)]
    c.r((100, 250, 360, 330), (214, 176, 42)); c.d.text((460, 580), "SCP-173", font=police(94), fill=(26, 24, 22), anchor="mm")
    if porte_ouverte:
        c.r((640, 420, 990, 1380), (30, 34, 36)); c.r((668, 448, 962, 1380), (6, 8, 10)); c.p([(962, 448), (1080, 390), (1080, 1460), (962, 1380)], (104, 112, 114)); c.r((978, 880, 1000, 960), (180, 184, 180))
    lampe(c, 540, 0, 170)
    c.light([(540, 260, 420, 700, FROID, .80), (540, 1600, 460, 300, FROID, .70)], (.20, .24, .27)); c.noise(4, 7); return c
def d_vide(): return d_cell(True)
def d_porte173():
    c = Cv(); beton(c, 0, 0, W, H, (62, 72, 74), 18, 360, 400); c.soft(lambda d: d.rounded_rectangle([130, 260, 950, 1690], 40, fill=255), 30, a=.8); c.rr((140, 260, 940, 1680), 34, (90, 98, 102)); c.rr((166, 286, 914, 1654), 24, (130, 140, 142))
    r = np.random.default_rng(6)
    for _ in range(800): x, y = r.uniform(170, 880), r.uniform(290, 1650); c.l([(x, y), (min(910, x + r.uniform(20, 150)), y)], .6, (255, 255, 255, int(r.uniform(10, 34))) if r.random() < .5 else (0, 0, 0, int(r.uniform(14, 44))))
    for y in (320, 620, 1330, 1620): [(c.e((x - 13, y - 13, x + 13, y + 13), (70, 78, 80)), c.e((x - 10, y - 12, x + 10, y + 8), (166, 176, 176))) for x in (196, 884)]
    c.d.text((1080, 1180), "173", font=police(470), fill=(132, 26, 24), anchor="mm")
    c.rr((260, 880, 820, 1180), 10, (230, 224, 200)); c.d.text((1080, 1960), "NE PAS QUITTER", font=police(84), fill=(34, 30, 28), anchor="mm"); c.d.text((1080, 2160), "DES YEUX", font=police(124), fill=(150, 30, 26), anchor="mm")
    c.r((166, 1380, 914, 1500), (214, 176, 42)); [c.p([(166 + i * 94, 1500), (212 + i * 94, 1500), (268 + i * 94, 1380), (222 + i * 94, 1380)], (26, 26, 26)) for i in range(7)]
    c.light([(540, 200, 620, 620, (1, .40, .32), .65), (540, 900, 620, 820, FROID, .78)], (.26, .28, .31)); c.noise(4, 6); return c
def d_ext():
    c = Cv(); ciel(c, 1300, 41); lune(c, 830, 320, 80); r = np.random.default_rng(5)
    c.p([(60, 760), (540, 560), (1020, 760)], (36, 40, 48)); c.r((90, 750, 990, 1420), (54, 60, 68)); [c.l([(90 + i * 50, 752), (90 + i * 50, 1420)], 3, (34, 38, 46)) for i in range(19)]
    for x in (150, 320, 740): c.r((x, 860, x + 110, 960), (24, 28, 36)); c.l([(x + 55, 860), (x + 55, 960)], 4, (60, 66, 74))
    c.r((450, 1060, 640, 1420), (20, 22, 28)); c.r((462, 1072, 628, 1420), (240, 214, 150)); c.r((540, 1072, 550, 1420), (90, 70, 40)); c.d.text((1090, 1980), "ENTREPÔT 19", font=police(78), fill=(200, 204, 200), anchor="mm")
    c.r((0, 1420, W, H), (30, 34, 42)); [c.e((x - 60, y - 8, x + 60, y + 8), (66, 80, 104, 110)) for x, y in zip(r.uniform(0, W, 40), r.uniform(1450, H, 40))]
    for x in range(0, W + 40, 46): c.l([(x, 1520), (x, 1330)], 4, (14, 16, 20)); c.l([(x - 8, 1326), (x + 8, 1340)], 3, (14, 16, 20))
    for y in (1360, 1490): c.l([(0, y), (W, y)], 5, (14, 16, 20))
    c.light([(830, 330, 600, 600, (.7, .84, 1.0), .7), (545, 1300, 380, 400, (1.0, .80, .52), 1.0), (540, 1750, 800, 300, FROID, .45)], (.34, .36, .46)); c.noise(3, 9); return c
def d_bureau():
    c = Cv(); [wood(c, 0, i * 214, W, 212 + i * 214, jit((96, 66, 46), np.random.default_rng(i), 9), seed=50 + i) for i in range(9)]; c.e((760, 190, 940, 370), (60, 42, 30, 140)); c.e((774, 204, 926, 356), (96, 66, 46))
    c.light([(520, 900, 560, 780, (1.0, .84, .60), 1.2)], (.17, .17, .22)); c.noise(4, 6); return c
def d_salle():                       # la salle de garde : grande verrière cassable, mur de béton
    c = Cv(); beton(c, 0, 0, W, 1420, (78, 88, 94), 55); sol(c, 1420, (66, 72, 76)); g = Cv(); ciel(g, H, 8); lune(g, 780, 560, 90)
    c.r((250, 260, 830, 900), (30, 34, 38)); pane(c, (275, 285, 805, 875), g.out(), (300, 200, 1000, 980))
    for x in (452, 628): c.r((x - 7, 285, x + 7, 875), (44, 50, 54))
    c.r((275, 572, 805, 588), (44, 50, 54)); c.r((230, 900, 850, 930), (130, 140, 142))
    c.light([(540, 560, 420, 460, (.7, .86, 1.0), 1.0), (540, 1600, 640, 380, FROID, .6)], (.24, .27, .34)); c.noise(4, 8); return c
DEC = {"couloir": d_couloir, "cell": d_cell, "vide": d_vide, "porte": d_porte173, "ext": d_ext, "bureau": d_bureau, "salle": d_salle}
ROUES = "couloir"
def fond(n): return decor("r173_" + n, DEC[n])
def flou(n, r): return fond(n).filter(ImageFilter.GaussianBlur(r))

# ================= la statue SCP-173 =================
def statue(img, x, y, h, incline=0.0, ombre=0.0, yeux=0.0, griffures=0.0, alpha=1.0):
    """béton brut, tête en bloc, deux orbites creuses, coulure de rouille, fers à béton. Ne s'anime JAMAIS toute seule."""
    f = 2 if h < 900 else 1.5 if h < 1500 else 1.1
    x0, y0, x1, y1 = [int(v) for v in (max(x - h * .62, -140), max(y - h * 1.2, -140), min(x + h * .62, W + 140), min(y + h * .12, H + 140))]
    ims, d, P = calque(x0, y0, x1, y1, f, BETON); q = h * f; X, Y = P(x, y); dk, md, lt = shade_of(BETON, .55), shade_of(BETON, .24), light_of(BETON, .45); w1 = max(1, int(q * .003))
    A = lambda u, v: (X + u * q, Y - v * q); pg = lambda pts, c: d.polygon([A(*z) for z in pts], fill=c); li = lambda pts, c, w: d.line([A(*z) for z in pts], fill=c, width=max(1, int(w)), joint="curve")
    for s in (-1, 1):                                    # fers à béton rouillés
        for u0, v0, u1, v1, u2, v2 in ((.17, .66, .26, .74, .25, .81), (.15, .62, .27, .63, .31, .58), (.07, .76, .11, .86, .17, .88)):
            li([(s * u0, v0), (s * u1, v1), (s * u2, v2)], (104, 54, 32), q * .012); li([(s * u0, v0 + .004), (s * u1, v1 + .004)], (168, 100, 60), q * .003)
    for s in (-1, 1): pg([(s * .015, .26), (s * .135, .27), (s * .120, .09), (s * .140, .0), (s * .035, .0), (s * .040, .12)], BETON)
    pg([(-.135, .25), (-.180, .46), (-.205, .64), (-.150, .71), (-.050, .735), (.050, .735), (.150, .71), (.205, .64), (.180, .46), (.135, .25), (.0, .22)], BETON)
    for s in (-1, 1):                                    # bras courts collés au corps
        pg([(s * .190, .66), (s * .262, .55), (s * .235, .36), (s * .180, .31), (s * .150, .36), (s * .185, .50), (s * .150, .60)], BETON); li([(s * .190, .63), (s * .165, .52), (s * .150, .38)], dk, q * .006)
        d.ellipse([A(s * .207, .325)[0] - q * .038, A(s * .207, .325)[1] - q * .034, A(s * .207, .325)[0] + q * .038, A(s * .207, .325)[1] + q * .034], fill=md)
    pg([(-.118, .725), (-.150, .80), (-.138, .93), (-.085, .985), (.060, .995), (.135, .945), (.152, .84), (.118, .725), (.0, .70)], BETON)
    pg([(.060, .995), (.135, .945), (.152, .84), (.118, .725), (.070, .72), (.095, .86)], md)
    rg = np.random.default_rng(173)
    for _ in range(420):                                 # grain du béton
        u, v = rg.uniform(-.14, .14), rg.uniform(.05, .97); r = q * rg.uniform(.0015, .006); p = A(u, v); d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(md if rg.random() < .65 else lt))
    for pts in (((-.10, .96), (-.06, .90), (-.085, .855), (-.05, .80)), ((.12, .62), (.07, .55), (.10, .47), (.05, .40), (.07, .33)), ((-.17, .58), (-.11, .53), (-.13, .44)), ((-.07, .20), (-.09, .12), (-.06, .06))):
        li(pts, dk, q * .006); li([(a + .004, b - .003) for a, b in pts], lt, q * .0025)
    for s in (-1, 1):                                    # orbites creuses
        e_ = [A(s * .060 + .040 * math.cos(a), .875 + (.030 + .006 * s * math.cos(a)) * math.sin(a)) for a in np.arange(0, 6.28, .25)]; d.polygon(e_, fill=(18, 12, 10)); li([(s * .018, .915), (s * .060, .928), (s * .108, .900)], dk, q * .012)
        p = A(s * .056, .871); r = q * .0065; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(232, 224, 200))
    pg([(-.012, .862), (.012, .862), (.020, .810), (-.016, .812)], md)
    pg([(-.075, .775), (-.035, .793), (.010, .778), (.055, .794), (.080, .770), (.040, .748), (-.040, .746)], (30, 18, 14))
    for z in range(7): u = -.058 + z * .019; li([(u, .786 - (z % 2) * .01), (u + .004, .768)], (196, 184, 160), q * .006)
    for u, v0, v1, w in ((-.058, .84, .62, .016), (-.040, .835, .72, .008), (.066, .845, .70, .012), (.010, .748, .60, .022), (.022, .60, .50, .010)):
        li([(u, v0), (u + .006, (v0 + v1) / 2), (u + .002, v1)], (128, 52, 30), q * w)
    if griffures > 0:
        for k in range(3):
            a, b = (-.13 + k * .055, .68 - k * .01), (-.01 + k * .055, .44 - k * .01); m = (a[0] + (b[0] - a[0]) * griffures, a[1] + (b[1] - a[1]) * griffures); li([a, m], (52, 40, 34), q * .016); li([a, m], (250, 242, 222), q * .004)
    if incline: ims = ims.rotate(incline, Image.BICUBIC, center=(X, Y - q * .1))
    if ombre: a = ims.getchannel("A"); ims = Image.blend(ims, Image.new("RGBA", ims.size, (8, 10, 14, 255)), ombre); ims.putalpha(a)
    ims = horreur(ims, 173, .7, .9)
    relief(img, ims, x0, y0, h, f, alpha)
    if yeux and not incline:
        for s in (-1, 1): lueur(img, x + s * .056 * h, y - .871 * h, max(8, h * .04), (255, 236, 200), yeux)

# ================= outils =================
def froid(k=1.0, d=(0, -1)): lumiere(d=d, rim=(200, 224, 236), sh=(8, 14, 26), ks=.72, kr=.45 * k, cast=.30, co=(10, 18))
def chaud(d=(-.6, -.6), k=1.0): lumiere(d=d, rim=(255, 200, 130), sh=(20, 10, 22), ks=.68, kr=.46 * k, cast=.34, co=(16, 14))
def toi(img, x, y, h, **k): return perso(img, x, y, h, 'garde', **k)
def ambiance(img, t, bas=1200, a=.24): fog(img, bas, t, 30, a, (150, 174, 184)); motes(img, t, (80, 500, 1000, 1700), (226, 236, 240), 90)
def couloir(t, a=0.0): img = fond("couloir"); return assombrir(img, a) if a else img
def neon(t): return .35 if S(t * 29) > .86 and S(t * 3.1) > .4 else 1.0
def cellule(t, n="cell"):
    img = fond(n); k = neon(t); faisceau(img, (440, 640, 60), (170, 910, 1640), a=.16 * k, flou=30); lueur(img, 540, 62, 190, (214, 236, 226), .55 * k); return img if k == 1 else assombrir(img, .22)
def paupieres(img, k):
    """deux paupières noires au bord flou ; k = 0 ouvert .. 1 fermé"""
    if k <= 0: return img
    h = int(980 * k); m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); d.ellipse([-500, -900, W + 500, h + 60], fill=255); d.ellipse([-500, H - h - 60, W + 500, H + 900], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(34)); img.paste((10, 3, 4), (0, 0), m)
    if k > .97: img.paste((6, 2, 3), (0, 0, W, H))
    return img
def clin(u, a, l=.09): return max(0.0, 1 - abs(u - a) / l)
def grand_oeil(img, cx, cy, q, iris, pupille, ouvert, look=0.0, rouge=0.0, seed=2):
    haut = [(cx - q + 2 * q * v, cy - q * .58 * ouvert * S(math.pi * v) ** .8) for v in np.linspace(0, 1, 36)]; bas = [(cx + q - 2 * q * v, cy + q * .46 * ouvert * S(math.pi * v) ** .8) for v in np.linspace(0, 1, 36)]
    z = Image.new("RGB", (W, H), mixc((244, 236, 230), (226, 150, 140), rouge * .6)); d = ImageDraw.Draw(z); r = np.random.default_rng(seed)
    for _ in range(int(16 + 40 * rouge)):
        s = 1 if r.random() < .5 else -1; p = [(cx + s * q, cy + r.uniform(-.3, .3) * q)]
        for k in range(4): p.append((p[-1][0] - s * r.uniform(.07, .14) * q, p[-1][1] + r.uniform(-.09, .09) * q))
        d.line(p, fill=(196, 70, 64), width=int(2 + 4 * rouge))
    X = cx + look * q * .3; R = q * .44; d.ellipse([X - R, cy - R, X + R, cy + R], fill=shade_of(iris, .5))
    for a in np.arange(0, 6.28, .08): d.line([(X + math.cos(a) * R * .35, cy + math.sin(a) * R * .35), (X + math.cos(a) * R * .93, cy + math.sin(a) * R * .93)], fill=mixc(iris, (255, 240, 200), r.random() * .45), width=7)
    a_, b_ = pupille; d.ellipse([X - R * a_, cy - R * b_, X + R * a_, cy + R * b_], fill=(8, 6, 8)); d.ellipse([X - R * .55, cy - R * .6, X - R * .2, cy - R * .25], fill=(255, 255, 255))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(haut + bas, fill=255); img.paste(z, (0, 0), m); d = ImageDraw.Draw(img)
    d.line(haut, fill=(34, 18, 18), width=int(q * .06), joint="curve"); d.line(bas, fill=(96, 56, 50), width=int(q * .035), joint="curve"); return z

# ================= plans =================
def v_site(t, e, u):              # l'entrepôt la nuit, tu marches vers la porte
    img = fond("ext"); froid(); lueur(img, 545, 1240, 260, (255, 210, 140), .45 + .05 * S(t * 9)); y = 1880 - 380 * ease(u); h = 600 - 220 * ease(u); ombre_sol(img, 540, y, h * .2, h * .03, .6); toi(img, 540, y, h, back=True, walk=t * 7); rain(img, t, (0, 0, W, H), 140, 70); fog(img, 1330, t, 60, .35); return img
def v_ronde(t, e, u):             # ta lampe torche dans le couloir
    img = couloir(t, .30); froid(1.1); x = 250 + 260 * u; h = 760; ombre_sol(img, x, 1790, 170, 26); toi(img, x, 1790, h, walk=t * 6, look=(.10 * S(t * 2), 0), aR=(62, 96))
    bx = x + 150; cible = 640 + 260 * S(t * 1.7); faisceau(img, (bx - 8, bx + 8, 1330), (cible - 190, cible + 190, 560), (255, 240, 200), .30, 20); lueur(img, cible, 620, 230, (255, 236, 190), .35); ambiance(img, t); return img
def v_approche(t, e, u):          # la porte grandit au bout du couloir
    img = fond("porte"); z = .34 + .30 * ease(u); p = img.resize((int(W * z), int(H * z)), Image.LANCZOS); b = couloir(t, .12); b.paste(p, (540 - p.width // 2, 830 - p.height // 2)); froid(); lueur(b, 540, 830 - int(p.height * .42), 120, (255, 60, 40), .5 + .4 * S(t * 7))
    bob = 14 * abs(S(t * 6)); toi(b, 250, 2420 + bob, 1150, back=True, walk=t * 6); ambiance(b, t); return b
def v_plaque(t, e, u):            # la porte 173 : voyant rouge qui clignote
    img = fond("porte").copy(); froid(); lueur(img, 540, 300, 520, (255, 50, 36), .35 + .35 * max(0, S(t * 6))); chaud(); ims, d, P = calque(0, 900, W, H, 1.3, SKIN); k = ease(u * 1.5); hx, hy = 980 - 220 * k, 1900 - 420 * k
    limb(d, [P(hx + 260, hy + 520), P(hx + 90, hy + 170)], 230, (52, 62, 72)); limb(d, [P(hx + 80, hy + 150), P(hx, hy)], 150, SKIN); [limb(d, [P(hx - z * 40, hy + z * 26), P(hx - 110 - z * 26, hy - 130 + z * 46)], 52, SKIN) for z in range(4)]; relief(img, ims, 0, 900, 600, 1.3); ambiance(img, t); return img
def v_statue_cell(t, e, u):       # la statue, immobile, sous le néon qui grésille
    img = cellule(t); froid(); ombre_sol(img, 540, 1650, 300, 40); statue(img, 540, 1650, 1000, yeux=.35); ambiance(img, t); return cam(img, t, 1.0 + .10 * u, (540, 900))
def v_statue_face(t, e, u):       # très gros plan du visage de béton, une goutte de rouille
    img = assombrir(flou("cell", 9), .25); froid(1.3, (.5, -.8)); statue(img, 540, 3000, 2500, yeux=.4 + .4 * u); d = ImageDraw.Draw(img); y = 1030 + 620 * u * u; d.ellipse([388, y, 412, y + 34], fill=(150, 56, 30)); d.line([(400, y - 50), (400, y + 8)], fill=(128, 48, 28), width=9); motes(img, t, (0, 0, W, H), (230, 230, 226), 100); return img
def v_regle(t, e, u):             # le dossier tombe sur la table
    img = fond("bureau"); chaud(d=(-.4, -.8)); k = ease(e / .28); ims, d, P = calque(60, 100, 1020, 1760, 1.4); tx = lambda x, y, s, z, c=(40, 34, 32), an="mm": d.text(P(x, y), s, font=police(z * 1.4), fill=c, anchor=an)
    d.polygon([P(150, 380), P(930, 360), P(952, 1560), P(170, 1590)], fill=(196, 158, 96)); d.polygon([P(196, 430), P(890, 414), P(906, 1520), P(212, 1540)], fill=(236, 230, 212)); tx(545, 510, "FONDATION SCP", 40); tx(545, 610, "SCP-173", 106, (150, 30, 26))
    d.line([P(260, 690), P(840, 680)], fill=(60, 50, 46), width=6); tx(545, 780, "RÈGLE N°1", 54); d.polygon([P(545 + 230 * math.cos(a), 990 + 110 * S(a) * abs(S(a)) ** .2) for a in np.arange(0, 6.28, .12)], outline=(40, 34, 32), width=16); d.ellipse([*P(465, 910), *P(625, 1070)], fill=(40, 34, 32)); d.ellipse([*P(505, 938), *P(548, 980)], fill=(240, 236, 224))
    tx(545, 1220, "NE JAMAIS", 76); tx(545, 1330, "LE QUITTER", 76); tx(545, 1440, "DES YEUX", 92, (150, 30, 26)); relief(img, ims, 60, 100, 900, 1.4)
    if k < 1: o = fond("bureau"); o.paste(img, (0, int(-1500 * (1 - k)))); img = o
    motes(img, t, (0, 0, W, H), (255, 220, 170), 80); return cam(img, t, 1.02, shake=18 * max(0, 1 - abs(e - .3) * 6))
def v_regard(t, e, u):            # tes yeux, grands ouverts, fixés
    img = Image.new("RGB", (W, H), (176, 122, 96)); c = Cv(W, H, (176, 122, 96)); c.light([(540, 900, 700, 800, (1.0, .86, .70), 1.1)], (.3, .24, .26)); c.noise(5, 4); img = c.out()
    for s, x in ((-1, 290), (1, 790)): z = grand_oeil(img, x, 940, 230, (86, 112, 96), (.40, .40), 1.0, look=.06 * S(t * 2.2), rouge=.15, seed=3 + s); ImageDraw.Draw(img).line([(x - 220, 740 - 16 * s), (x, 690), (x + 220, 740 + 16 * s)], fill=(62, 40, 32), width=44, joint="curve")
    d = ImageDraw.Draw(img); d.line([(540, 960), (505, 1270), (545, 1310)], fill=(128, 82, 66), width=14, joint="curve"); y = 1140 + 420 * u; d.ellipse([826, y, 852, y + 40], fill=(196, 220, 232)); return cam(img, t, 1.0 + .06 * u, (540, 940))
def v_cligne(t, e, u):            # un clignement… et la statue est plus près
    img = cellule(t); froid(); pres = u > .5; h = 1500 if pres else 820; y = 1980 if pres else 1560; ombre_sol(img, 540, y, h * .3, h * .04); statue(img, 540, y, h, yeux=.5); ambiance(img, t); return paupieres(img, clin(u, .5, .2) * 1.15)
def v_noir(t, e, u):              # les lumières s'éteignent une à une
    img = couloir(t); n = int(u * 5.5); a = (0, .22, .45, .66, .85, .965)[min(5, n)]; froid(); statue(img, 540, 900, 250, ombre=.35) if n < 4 else None; img = assombrir(img, a)
    for i, (y, r) in enumerate(((250, 420), (420, 300), (520, 210), (580, 150), (615, 100))):
        if i >= n: lueur(img, 540, y, r, (214, 236, 232), .28)
    lueur(img, 540, 556, 70, (255, 40, 30), .6 + .4 * S(t * 8)); return img
def v_lampe_noir(t, e, u):        # dans le noir, ta lampe cherche
    img = assombrir(fond("cell"), .93); froid(1.2); x = 200 + 680 * ease(u); faisceau(img, (515, 565, 1900), (x - 260, x + 260, 760), (255, 240, 200), .16, 24); z = assombrir(fond("cell"), .25); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([x - 270, 560, x + 270, 1120], fill=255); img.paste(z, (0, 0), m.filter(ImageFilter.GaussianBlur(40))); lueur(img, x, 840, 320, (255, 236, 190), .22); toi(img, 540, 2500, 1100, back=True); return img
def v_vide(t, e, u):              # la cellule est vide, la porte bat
    img = cellule(t, "vide"); froid(); d = ImageDraw.Draw(img); r = np.random.default_rng(3)
    for _ in range(160): x, y = r.uniform(380, 660), r.uniform(1540, 1680); q = r.uniform(3, 13); d.ellipse([x - q, y - q * .5, x + q, y + q * .5], fill=jit((150, 138, 118), r, 18))
    for s in (-1, 1): d.line([(540 + s * 90, 1620), (660 + s * 90, 1500), (800 + s * 40, 1390)], fill=(176, 162, 138), width=13)
    fog(img, 1400, t, 70, .5 * u, (190, 184, 170)); ambiance(img, t); return cam(img, t, 1.02 + .12 * u, (700, 1100))
def v_traces(t, e, u):            # ras du sol : des rainures dans le béton, la poussière bouge
    img = fond("cell").crop((270, 1320, 810, 1920)).resize((W, H), Image.BICUBIC); froid(); d = ImageDraw.Draw(img); k = ease(u * 1.5)
    for s in (-1, 1):
        p = [(540 + s * 300, 1960), (540 + s * 190 + 40, 1960 - 700 * k), (540 + s * 100 + 90, 1960 - 1350 * k)]; d.line(p, fill=(30, 28, 28), width=62, joint="curve"); d.line([(x + 30, y) for x, y in p], fill=(190, 176, 150), width=12, joint="curve")
    debris(img, (e * 1.3) % .6, 20, p[-1][0], p[-1][1], (170, 156, 134), 500, 8, 1100, (6, 24)); fog(img, 900, t, 90, .4, (190, 180, 165)); return cam(img, t, 1.03 + .08 * u, (600, 900))
def au_couloir(t, y, h, yeux=.4):
    img = couloir(t, .20 if neon(t) < 1 else .05); froid(1.2); ombre_sol(img, 540, y, h * .3, h * .045); statue(img, 540, y, h, yeux=yeux); ambiance(img, t, 1100, .3); return img
def v_loin(t, e, u): return cam(au_couloir(t, 900, 270, .6), t, 1.0 + .20 * ease(u), (540, 760))
def v_oreille(t, e, u):           # de dos, ta lampe tremble vers le fond
    img = au_couloir(t, 900, 270, .5); j = 26 * S(t * 23); faisceau(img, (700, 716, 1420), (400 + j, 690 + j, 690), (255, 240, 200), .30, 20); chaud(); toi(img, 660 + 6 * S(t * 31), 2320, 1150, back=True, aR=(48, 78)); return img
def v_mi(t, e, u):
    img = au_couloir(t, 900 if u < .42 else 1300, 270 if u < .42 else 760, .6); return paupieres(img, clin(u, .42, .18) * 1.15)
def v_pieds(t, e, u):             # ses pieds de béton, à quelques mètres ; tes chaussures reculent
    img = couloir(t).crop((230, 900, 850, 1920)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)); froid(); ombre_sol(img, 540, 1330, 420, 70); statue(img, 540, 1330, 2900); ims, d, P = calque(0, 1200, W, H, 1.2, (20, 22, 26))
    k = ease(u * 1.4)
    for s in (-1, 1): x = 540 + s * 300; y = 1660 + 120 * k * (1 if s < 0 else .5) + 40 * max(0, S(t * 8) * s); limb(d, [P(x + s * 40, 2100), P(x, y + 60)], 190, (40, 46, 56)); d.ellipse([*P(x - 130, y - 80), *P(x + 130, y + 110)], fill=(24, 24, 28)); d.arc([*P(x - 100, y - 60), *P(x + 100, y + 80)], 200, 340, fill=(110, 116, 124), width=10)
    relief(img, ims, 0, 1200, 600, 1.2); fog(img, 1250, t, 120, .3); return cam(img, t, 1.02, shake=6)
def v_proche(t, e, u):            # il est devant ton visage
    img = assombrir(couloir(t).filter(ImageFilter.GaussianBlur(10)), .25); froid(1.4, (.4, -.8)); statue(img, 540, 3150, 2600, yeux=.8); d = ImageDraw.Draw(img); motes(img, t * 2, (0, 0, W, H), (230, 226, 214), 130); return cam(img, t, 1.0 + .08 * u, (540, 900), shake=10 * max(0, 1 - e * 1.5) + 3)
def v_brule(t, e, u):             # ton œil rougit, la paupière lutte
    c = Cv(W, H, (170, 112, 92)); c.light([(540, 900, 640, 760, (1.0, .80, .70), 1.1)], (.28, .22, .24)); c.noise(5, 9); img = c.out(); o = 1.0 - .42 * ease(u) - .5 * clin(u, .72, .07) + .05 * S(t * 27)
    grand_oeil(img, 540, 960, 480, (86, 112, 96), (.36, .36), max(.16, o), rouge=.3 + .7 * u, seed=4); d = ImageDraw.Draw(img); d.line([(90, 620 + 90 * u), (540, 520 + 60 * u), (990, 640 + 80 * u)], fill=(62, 40, 32), width=80, joint="curve"); y = 1240 + 480 * u * u; d.ellipse([760, y, 806, y + 66], fill=(200, 224, 236)); return cam(img, t, 1.03, shake=3 + 7 * u)
def v_epaule(t, e, u):            # par-dessus ton épaule : lui, à un mètre ; tu te frottes les yeux
    img = au_couloir(t, 1600, 1150, .7); chaud(); j = 9 * S(t * 33); k = ease(u * 1.6); toi(img, 250 + j, 2450, 1350, back=True, aL=(20 + 100 * k, 30 + 180 * k)); return img
def v_vitre(t, e, u):             # la verrière explose, le loup bondit
    img = fond("salle"); froid(1.2, (.3, -.8)); ombre_sol(img, 850, 1640, 200, 28); statue(img, 850, 1640, 760, yeux=.4); k = ease(e / .42)
    if e > .03:
        d = ImageDraw.Draw(img); d.polygon([(300, 300), (470, 420), (560, 290), (790, 330), (700, 560), (790, 850), (560, 760), (430, 865), (290, 700), (390, 560)], fill=(10, 16, 30))
    loup(img, 420 - 60 * k, 700 + 1020 * k, 620 + 520 * k, aL=(130 - 80 * k, 120), aR=(140 - 80 * k, 130), gueule=1.0, look=.6, incline=-14 * (1 - k)); debris(img, e, 70, 540, 580, (200, 224, 244), 1500, 11, 2000, (12, 54)); return cam(img, t, 1.05, shake=22 * math.exp(-max(0, e - .3) * 4))
def gros_loup(t, e, u, look=0.0, gueule=.3):
    img = assombrir(flou("salle", 10), .20); froid(1.4, (.4, -.8)); k = ease(u); loup(img, 540, 2520 + 130 * k, 1980 + 160 * k, gueule=gueule + .08 * S(t * 3), look=look, tilt=.05 * S(t * 2), bave=True); ambiance(img, t); return img
def v_loup_parle(t, e, u): return gros_loup(t, e, u, .35)
def v_yeux_loup(t, e, u):         # ses yeux jaunes ne clignent pas : la statue s'y reflète
    c = Cv(W, H, (64, 50, 44)); r = np.random.default_rng(12)
    for _ in range(2600): x, y = r.uniform(0, W), r.uniform(200, 1700); a = math.atan2(y - 960, x - 540) + r.uniform(-.2, .2); l_ = r.uniform(30, 90); c.l([(x, y), (x + math.cos(a) * l_, y + math.sin(a) * l_)], r.uniform(1, 4), jit((100, 80, 66), r, 26))
    img = c.out(); froid()
    for s, x in ((-1, 290), (1, 790)):
        grand_oeil(img, x, 920, 236, (250, 180, 40), (.13, .62), .86, rouge=.1, seed=8 + s); d = ImageDraw.Draw(img); d.line([(x - s * 240, 660), (x, 740), (x + s * 250, 800)] if s > 0 else [(x + 240, 800), (x, 740), (x - 250, 660)], fill=(36, 26, 22), width=70, joint="curve"); statue(img, x + 40, 1000, 130, ombre=.1)
    motes(img, t, (0, 0, W, H), (240, 220, 190), 80); return cam(img, t, 1.0 + .12 * ease(u), (540, 920))
def v_face_a_face(t, e, u):       # de profil : le loup et la statue, le loup avance
    img = fond("salle"); froid(1.1, (.2, -.8)); ombre_sol(img, 800, 1690, 260, 34); statue(img, 800, 1690, 1040, yeux=.5); k = ease(u); x = 220 + 110 * k; ombre_sol(img, x, 1710, 280, 36); loup(img, x, 1710, 1100, look=.9, walk=t * 5, gueule=.5, aL=(40, 60), aR=(60 + 30 * k, 90)); ambiance(img, t); return cam(img, t, 1.0 + .06 * u, (540, 1200))
def v_frappe(t, e, u):            # la patte s'abat sur la statue : étincelles
    img = assombrir(flou("salle", 6), .15); froid(1.2, (.4, -.8)); k = ease(e / .24); hit = e > .2; ombre_sol(img, 660, 1900, 420, 40); statue(img, 660 + 18 * S(t * 40) * hit * max(0, 1 - e), 1900, 1500, griffures=ease((e - .2) / .2), yeux=.4)
    chaud(); ims, d, P = calque(-200, 200, W + 100, H, 1.2, (84, 72, 66)); col = (84, 72, 66); mx, my = 180 + 480 * k, 560 + 460 * k; limb(d, [P(-220, my + 620), P(mx - 190, my + 90), P(mx, my)], 215, col); fur(d, P(-100, my + 540), P(mx, my), 230, 900, col, np.random.default_rng(3), 260, 90); hand(d, P(mx, my), P(mx - 280, my + 120), 3400, shade_of(col, .35), 1.5, True); relief(img, ims, -200, 200, 900, 1.2)
    if hit: debris(img, e - .2, 40, 660, 1020, (255, 214, 130), 1500, 9, 2200, (5, 18)); lueur(img, 660, 1020, 300, (255, 220, 150), max(0, .9 - (e - .2) * 2.4))
    return cam(img, t, 1.05, shake=24 * math.exp(-max(0, e - .2) * 4) if hit else 4)
def v_rayures(t, e, u):           # très gros plan : les griffes raclent le béton
    img = Image.new("RGB", (W, H), (60, 56, 50)); c = Cv(); beton(c, 0, 0, W, H, (150, 138, 118), 77, 1500, 2300); c.light([(400, 700, 700, 900, (1.0, .94, .84), 1.1)], (.3, .3, .34)); img = c.out(); d = ImageDraw.Draw(img); k = ease(u * 1.5)
    for i in range(3):
        a = (200 + i * 250, 260 + i * 40); b = (a[0] + 260, a[1] + 1250); m = lerp(a, b, k); d.line([a, m], fill=(44, 36, 32), width=54); d.line([(a[0] + 20, a[1]), (m[0] + 20, m[1])], fill=(236, 228, 206), width=9); d.polygon([(m[0] - 60, m[1] - 90), (m[0] + 50, m[1] - 120), (m[0] + 14, m[1] + 80)], fill=(232, 224, 200), outline=(40, 30, 24), width=8)
        lueur(img, m[0], m[1], 120, (255, 210, 130), .8 * (1 - u))
    debris(img, (e * 1.6) % .5, 26, 200 + 540 * k, 600 + 1000 * k, (255, 206, 120), 900, int(e * 3), 2000, (4, 16)); return cam(img, t, 1.04, shake=12)
def v_souleve(t, e, u):           # il soulève la statue au-dessus de sa tête
    img = fond("salle"); froid(1.1, (.3, -.8)); k = ease(u * 1.4); ombre_sol(img, 540, 1760, 340, 40); loup(img, 540, 1760, 1120, aL=(70 + 80 * k, 120 + 70 * k), aR=(70 + 80 * k, 120 + 70 * k), gueule=.9, tilt=.04 * S(t * 30)); statue(img, 810 + 10 * S(t * 27), 1520 - 900 * k, 640, incline=88); debris(img, e, 14, 540, 800, (160, 148, 126), 400, 5, 1500, (6, 20)); ambiance(img, t); return cam(img, t, 1.04, shake=5 + 6 * k)
def v_jette(t, e, u):             # la statue s'écrase contre le mur
    img = fond("salle"); froid(1.1, (.3, -.8)); k = cl(e / .30); hit = e > .3; x = 180 + 640 * k; y = 1000 + 420 * k * k
    loup(img, 180, 1760, 920, aL=(96, 110), aR=(110, 120), gueule=.8, look=.9, incline=-10); statue(img, x, y + 200, 700, incline=-90 * (1 - cl((e - .42) / .16)))
    if hit: debris(img, e - .3, 56, 920, 1150, (132, 138, 138), 1400, 13, 2100, (14, 60)); fog(img, 1100, t, 90, .7 * max(0, 1 - (e - .3) * .7), (188, 184, 172))
    return cam(img, t, 1.05, shake=30 * math.exp(-max(0, e - .3) * 4) if hit else 6)
def v_intacte(t, e, u):           # la poussière retombe : debout, intacte, tournée vers le loup
    img = fond("salle"); froid(1.2, (.2, -.8)); ombre_sol(img, 620, 1650, 260, 34); statue(img, 620, 1650, 980, yeux=.3 + .6 * u, griffures=1.0); fog(img, 1000, t, 80, .85 * (1 - ease(u * 1.3)), (196, 188, 172)); fog(img, 1350, t, -60, .6 * (1 - u), (196, 188, 172), seed=1); ambiance(img, t); return cam(img, t, 1.0 + .16 * ease(u), (620, 900))
def v_nuages(t, e, u):            # la lune sort des nuages
    c = "nu"
    if c not in _C: z = Cv(); ciel(z, H, 23); lune(z, 540, 820, 250); _C[c] = z.out()
    img = _C[c].copy(); k = ease(u * 1.3)
    for i, (y, s, sg) in enumerate(((700, 1.25, -1), (940, 1.4, 1), (820, 1.0, -1), (1060, 1.1, 1))):
        m = Image.new("L", (W // 4, H // 4), 0); d = ImageDraw.Draw(m); x = 540 + sg * 680 * k + 40 * S(t + i)
        for j in range(9): a, b, r = x + (j - 4) * 70 * s, y + 46 * S(j * 2.1 + i), 120 * s; d.ellipse([(a - r) / 4, (b - r * .6) / 4, (a + r) / 4, (b + r * .6) / 4], fill=240)
        img.paste((22, 30, 46), (0, 0), m.filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BICUBIC))
    lueur(img, 540, 820, 640, (190, 214, 250), .12 + .4 * k); d = ImageDraw.Draw(img); [d.line([(x, 0), (x, H)], fill=(10, 14, 20), width=34) for x in (210, 870)]; d.line([(0, 1330), (W, 1330)], fill=(10, 14, 20), width=44); return img
_C = {}
def v_lutte(t, e, u):             # il se tient la tête, il résiste
    img = assombrir(fond("salle"), .10); froid(1.4, (.1, -.9)); faisceau(img, (300, 780, 570), (80, 1000, 1800), (190, 214, 250), .26, 30); ombre_sol(img, 540, 1760, 320, 40); j = 26 * S(t * 26) * (.4 + u); loup(img, 540 + j, 1760, 1240, aL=(150, 205), aR=(150, 205), tilt=.22 * S(t * 9), gueule=.3 + .5 * u, incline=8 * S(t * 7)); return cam(img, t, 1.04, shake=4 + 10 * u)
def v_loup_non(t, e, u):
    img = gros_loup(t, e, u, .25 * S(t * 7), .5); lueur(img, 540, 200, 800, (190, 214, 250), .35); return img
def v_hurle(t, e, u):             # il hurle à la lune… les yeux fermés
    img = assombrir(fond("salle"), .08); froid(1.5, (.3, -.9)); lueur(img, 660, 470, 500, (200, 222, 255), .5); faisceau(img, (300, 800, 500), (60, 1040, 1800), (190, 214, 250), .28, 30); k = ease(u * 1.8); ombre_sol(img, 540, 1770, 320, 40); loup(img, 540, 1770, 1250, hurle=True, tilt=.3 * (1 - k) + .03 * S(t * 24), aL=(40 + 30 * k, 60), aR=(40 + 30 * k, 60)); return cam(img, t, 1.0 + .10 * u, (540, 800), shake=8)
def v_ombres(t, e, u):            # sur le mur : l'ombre de béton surgit, l'ombre du loup tombe
    if "om" not in _C: z = Cv(); beton(z, 0, 0, W, H, (150, 160, 160), 61); z.light([(540, 960, 640, 800, (.9, .96, 1.0), 1.1)], (.24, .28, .34)); _C["om"] = z.out()
    img = _C["om"].copy(); choc = e > .42; k = ease((e - .42) / .35)
    def deux(m): statue(m, 820 if not choc else 640, 1650, 1000); loup(m, 320 - 60 * k, 1650 + 200 * k, 950, hurle=not choc, incline=62 * k, aL=(60, 90), aR=(60, 90))
    img.paste((14, 16, 22), (0, 0), sil(deux, 7).point(lambda v: int(v * .93)))
    if choc: lueur(img, 500, 900, 620, (255, 250, 236), max(0, 1 - (e - .42) * 5)); debris(img, e - .42, 24, 480, 900, (40, 44, 52), 1100, 4, 2000, (10, 40))
    return cam(img, t, 1.04, shake=30 * math.exp(-max(0, e - .42) * 5) if choc else 3)
def v_loup_sol(t, e, u):          # le loup assommé au sol, il respire encore
    img = fond("salle"); froid(1.1, (.2, -.8)); ombre_sol(img, 560, 1650, 520, 90, .7); b = 10 * S(t * 3.4); loup(img, 1040, 1540 + b * .4, 900 + b, incline=84, aL=(30, 40), aR=(70, 30)); statue(img, 250, 1360, 620, yeux=.3); fog(img, 1450, t, 50, .45, (170, 186, 200)); return cam(img, t, 1.02 + .10 * u, (560, 1450))
def v_tourne(t, e, u):            # il est maintenant face à toi
    img = fond("salle"); froid(1.3, (.3, -.8)); y = 1620 if u < .55 else 1850; h = 900 if u < .55 else 1350; ombre_sol(img, 540, y, h * .3, h * .04); statue(img, 540, y, h, yeux=.9); ambiance(img, t); return paupieres(img, clin(u, .55, .14) * 1.1)
def v_paupieres(t, e, u):         # tes paupières tombent, à chaque fois il est plus près
    n = min(2, int(u * 3)); img = assombrir(flou("salle", 3), .15); froid(1.3, (.4, -.8)); h = (1300, 1900, 2700)[n]; statue(img, 540, (1780, 2300, 3200)[n], h, yeux=.9); v = (u * 3) % 1; return paupieres(img, .22 + .2 * u + .75 * max(0, (v - .7) / .3) + .5 * max(0, (.18 - v) / .18) * (n > 0))
def v_optA(t, e, u):              # A : tu secoues le loup pour le réveiller
    img = assombrir(fond("salle"), .12); froid(1.1, (.2, -.8)); ombre_sol(img, 560, 1720, 520, 80, .7); j = 22 * S(t * 24); loup(img, 1080 + j, 1620, 960, incline=84, aL=(30, 40), aR=(60, 30)); chaud(); toi(img, 200, 2020, 1000, aR=(70 + 14 * S(t * 24), 84), expr="peur", look=(.14, .08), incline=-16); return img
def v_optB(t, e, u):              # B : tu recules vers la sortie sans cligner
    img = assombrir(fond("porte"), .15); froid(); k = ease(u); h = 1500 - 280 * k; ombre_sol(img, 540, 1880, 300, 36); toi(img, 540, 1900 - 60 * k, h, walk=t * 7, expr="peur", look=(0, .02), aL=(40, 66), aR=(40, 66)); ambiance(img, t); return img
def v_decompte(t, e, u):          # la statue attend, tes yeux se ferment presque
    img = assombrir(flou("salle", 3), .2); froid(1.3, (.4, -.8)); statue(img, 540, 2250 + 260 * u, 1750 + 260 * u, yeux=.9); motes(img, t, (0, 0, W, H), (230, 226, 214), 100); return paupieres(img, .10 + .22 * u + .14 * max(0, S(t * 5)))
def v_ecran(t, e, u):             # caméra de surveillance : la statue avance à chaque saut d'image
    img = au_couloir(t, (900, 1080, 1340)[min(2, int(u * 3))], (270, 480, 900)[min(2, int(u * 3))]); g = img.convert("L"); img = Image.merge("RGB", (g.point(lambda v: int(v * .72)), g.point(lambda v: min(255, int(v * 1.08 + 8))), g.point(lambda v: int(v * .76)))); d = ImageDraw.Draw(img)
    for y in range(int(t * 90) % 12, H, 12): d.line([(0, y), (W, y)], fill=(6, 16, 10), width=3)
    d.text((90, 230), "CAM 173", font=police(64), fill=(220, 255, 220)); d.text((90, 310), "03:17:%02d" % (int(t * 2) % 60), font=police(52), fill=(220, 255, 220))
    if int(t * 2) % 2: d.ellipse([900, 240, 950, 290], fill=(230, 40, 34))
    r = np.random.default_rng(int(t * 9)); [d.rectangle([0, y, W, y + int(r.integers(4, 30))], fill=(150, 190, 160)) for y in r.integers(0, H, 2 if (u % .333) < .06 else 0)]; return img
def v_fin(t, e, u):               # plus personne devant l'écran… puis son visage
    if u < .45: img = assombrir(couloir(t), .4 * u); froid(); lueur(img, 540, 556, 90, (255, 40, 30), .6 + .4 * S(t * 8)); ambiance(img, t); return img
    img = assombrir(flou("couloir", 8), .6); froid(1.5, (.5, -.8)); statue(img, 540, 3400, 2900, yeux=1.0); return cam(img, t, 1.04, shake=16 * max(0, 1 - (u - .45) * 3))

def base(i, e, u, t):
    if i == 100:      # portrait du tueur : visage vers (540, 960)
        img = assombrir(flou("couloir", 7), .2); froid(1.4, (.5, -.8)); statue(img, 540, 2900 + 60 * u, 2200 + 80 * u, yeux=.8); motes(img, t, (0, 0, W, H), (230, 230, 226), 110); return img
    img = assombrir(flou("salle", 9), .15); froid(1.3, (.4, -.8)); loup(img, 540, 2500 + 50 * u, 1760 + 90 * u, gueule=.3 + .6 * ease((u - .45) / .2), tilt=.06 * S(t * 4), aL=(50, 130), aR=(50, 130)); ambiance(img, t); return img

SHOTS = {      # scène -> [(moment, plan)]
 0: [(0, v_site), (.52, v_ronde)],
 1: [(0, v_approche), (.52, v_plaque)],
 2: [(0, v_statue_cell), (.55, v_statue_face)],
 3: [(0, v_regle), (.55, v_regard)],
 4: [(0, v_cligne)],
 5: [(0, v_noir)],
 6: [(0, v_lampe_noir), (.45, v_vide)],
 7: [(0, v_traces), (.50, v_oreille)],
 8: [(0, v_mi), (.66, v_pieds)],
 9: [(0, v_proche)],
 10: [(0, v_brule), (.55, v_epaule)],
 11: [(0, v_vitre), ("dit", v_loup_parle)],
 12: [(0, v_yeux_loup), (.55, v_face_a_face)],
 13: [(0, v_frappe), (.52, v_rayures)],
 14: [(0, v_souleve), (.30, v_jette), ("dit", v_loup_parle)],
 15: [(0, v_intacte)],
 16: [(0, v_nuages)],
 17: [(0, v_lutte), ("dit", v_loup_non)],
 18: [(0, v_hurle)],
 19: [(0, v_ombres), (.52, v_loup_sol)],
 20: [(0, v_tourne), (.50, v_paupieres)],
 21: [(0, v_optA), (.27, v_optB), (.50, v_decompte)],      # le choix A / B, puis le décompte
 22: [(0, v_ecran), (.55, v_fin)],                          # l'appel à commenter
}
PLAN_CHOIX = 21
CHOIX_ANIME = True
PARLANTS = (11, 14, 17)
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
CAMERA = {
 "v_site": [(0, 1.05, 540, 1100, "c")], "v_ronde": [(0, 1.05, 540, 1100, "c")], "v_approche": [(0, 1.04, 540, 900, "c")], "v_plaque": [(0, 1.05, 540, 960, "c"), (.45, 1.4, 540, 1050, "z")],
 "v_statue_cell": [(0, 1.04, 540, 960, "choc")], "v_regle": [(0, 1.03, 540, 950, "c"), (.55, 1.35, 540, 1300, "z")], "v_cligne": [(0, 1.04, 540, 960, "c")], "v_noir": [(0, 1.04, 540, 800, "c")],
 "v_vide": [(0, 1.04, 540, 1000, "choc")], "v_proche": [(0, 1.04, 540, 900, "choc")], "v_vitre": [(0, 1.03, 540, 960, "choc")], "v_loup_parle": [(0, 1.08, 540, 880, "choc")],
 "v_frappe": [(0, 1.04, 600, 1000, "choc")], "v_souleve": [(0, 1.04, 540, 950, "c")], "v_jette": [(0, 1.04, 560, 1100, "choc")], "v_loup_non": [(0, 1.10, 540, 870, "choc")], "v_ombres": [(0, 1.04, 540, 1100, "c")],
 100: [(0, 1.03, 540, 960, "c")], 101: [(0, 1.03, 540, 960, "c")],
}
ICONES = {"A": (21, .12), "B": (21, .38)}
