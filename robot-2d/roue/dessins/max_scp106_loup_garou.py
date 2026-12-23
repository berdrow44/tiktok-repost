# Roues horreur « qualité max » : SCP-106 (le Vieil Homme) contre un loup-garou, dans un sous-sol de confinement.
# plan(i, e, u, t) : i = scène ; n = 21 -> choix A / B, n + 1 -> appel à commenter ; 100 / 101 = portraits du duel.
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from max2d import *
from langue import L as TL
import max2d as M
from horreur_peau import horreur
from max_scp049 import beton, sol, lampe, d_couloir
from max_roue_scp096 import loup, debris, sil
from max_scp173_loup_garou import grand_oeil, paupieres

S = math.sin
FROID = (.74, .90, .92); CHAUD = (1.0, .78, .50)
CHAIR = (112, 94, 74); NOIR = (14, 9, 8)

# ================= décors =================
def tuyaux(c, ys, seed=4):
    r = np.random.default_rng(seed)
    for y in ys:
        c.r((0, y, W, y + 34), (82, 74, 64)); c.l([(0, y + 6), (W, y + 6)], 3, (150, 136, 112)); c.l([(0, y + 33), (W, y + 33)], 4, (30, 26, 22))
        for x in range(120, W, 270): c.r((x, y - 8, x + 30, y + 42), (60, 54, 48)); c.l([(x + 14, y + 42), (x + 12, y + 42 + r.uniform(40, 150))], 3, (110, 66, 38, 130))
def d_soussol():
    c = Cv(); beton(c, 0, 0, W, 1380, (96, 100, 94), 106); sol(c, 1380, (74, 70, 64)); tuyaux(c, (150, 250)); c.r((0, 1352, W, 1384), (40, 40, 38))
    c.rr((760, 560, 1000, 960), 8, (70, 80, 76)); c.r((782, 590, 978, 700), (216, 180, 44)); c.d.text((1760, 1290), TL("SECTEUR 106"), font=police(46), fill=(30, 26, 20), anchor="mm"); lampe(c, 340, 290, 160)
    c.light([(340, 500, 460, 700, CHAUD, .85), (600, 1650, 500, 320, FROID, .55)], (.22, .23, .25)); c.noise(4, 7); return c
def d_escalier():
    c = Cv(); c.r((0, 0, W, H), (46, 48, 46)); beton(c, 0, 0, W, H, (80, 84, 80), 31)
    for i in range(13):
        y = 620 + i * 100; w = 190 + i * 42; c.p([(540 - w, y), (540 + w, y), (540 + w + 20, y + 58), (540 - w - 20, y + 58)], (126, 122, 110)); c.r((540 - w - 20, y + 58, 540 + w + 20, y + 100), (40, 38, 36))
    c.r((390, 230, 690, 620), (20, 20, 22)); c.r((410, 250, 670, 610), (190, 200, 196))
    for x in (70, 990): c.l([(x + (460 if x < 500 else -460) * .65, 500), (x, 1500)], 16, (60, 50, 40))
    c.light([(540, 330, 420, 560, FROID, 1.1), (540, 1500, 500, 500, FROID, .5)], (.16, .18, .20)); c.noise(4, 8); return c
def d_porte():
    c = Cv(); beton(c, 0, 0, W, H, (74, 76, 72), 12, 330, 340); c.rr((160, 250, 920, 1700), 30, (84, 78, 70)); c.rr((196, 286, 884, 1668), 18, (112, 104, 92))
    r = np.random.default_rng(3)
    for _ in range(500): x, y = r.uniform(200, 870), r.uniform(290, 1650); c.e((x, y, x + r.uniform(3, 18), y + r.uniform(3, 30)), (120, 66, 34, int(r.uniform(30, 110))))
    for y in (340, 700, 1240, 1600): [c.e((x - 14, y - 14, x + 14, y + 14), (60, 56, 52)) for x in (226, 854)]
    c.e((420, 820, 660, 1060), None, (50, 46, 42), 26); c.l([(430, 940), (650, 940)], 22, (50, 46, 42)); c.l([(540, 830), (540, 1050)], 22, (50, 46, 42))
    c.r((300, 1300, 780, 1410), (216, 180, 44)); c.d.text((1080, 2710), TL("VERROUILLÉ"), font=police(92), fill=(40, 20, 16), anchor="mm")
    c.light([(540, 500, 600, 800, CHAUD, .9)], (.22, .22, .25)); c.noise(4, 6); return c
def d_vestiaire():
    c = Cv(); beton(c, 0, 0, W, 1420, (80, 88, 86), 44); sol(c, 1420, (68, 68, 64)); tuyaux(c, (130,), 9)
    for i in range(5):
        x = 40 + i * 204; c.r((x, 420, x + 192, 1430), (74, 96, 94)); c.r((x + 8, 430, x + 184, 1420), (96, 120, 116))
        for j in range(5): c.r((x + 40, 470 + j * 26, x + 150, 480 + j * 26), (26, 34, 34))
        c.r((x + 150, 880, x + 164, 960), (190, 196, 190))
    c.light([(540, 300, 700, 700, CHAUD, .75), (540, 1600, 600, 340, FROID, .55)], (.22, .24, .27)); c.noise(4, 5); return c
def d_levier():
    c = Cv(); beton(c, 0, 0, W, H, (88, 90, 84), 66); tuyaux(c, (180, 1560), 2); c.rr((230, 480, 850, 1340), 22, (84, 94, 90)); c.rr((258, 508, 822, 1312), 14, (112, 124, 118))
    c.r((300, 540, 780, 650), (216, 180, 44)); c.d.text((1080, 1190), TL("PROJECTEURS"), font=police(92), fill=(30, 24, 18), anchor="mm"); c.r((500, 720, 580, 1200), (30, 32, 32))
    for x in (340, 740): c.e((x - 34, 1220, x + 34, 1288), (150, 34, 28))
    c.light([(540, 900, 620, 760, CHAUD, .95)], (.20, .22, .26)); c.noise(4, 4); return c
def d_bureau():
    c = Cv(); [wood(c, 0, i * 214, W, 212 + i * 214, jit((90, 64, 46), np.random.default_rng(i), 9), seed=60 + i) for i in range(9)]
    c.light([(520, 900, 560, 780, (1.0, .84, .60), 1.2)], (.16, .16, .21)); c.noise(4, 6); return c
DEC = {"soussol": d_soussol, "escalier": d_escalier, "porte": d_porte, "vestiaire": d_vestiaire, "levier": d_levier, "bureau": d_bureau, "couloir": d_couloir}
ROUES = "couloir"
def fond(n): return decor("r106_" + n, DEC[n])
def flou(n, r): return fond(n).filter(ImageFilter.GaussianBlur(r))

# ================= SCP-106 =================
def vieux(img, x, y, h, aL=(24, 10), aR=(24, 10), walk=None, rire=.4, tilt=0.0, incline=0.0, ombre=0.0, yeux=.7, fume=0.0, alpha=1.0):
    """vieillard voûté, chair pourrie brun noir, orbites creuses, large sourire, longs doigts, il dégouline."""
    f = 2 if h < 900 else 1.5 if h < 1500 else 1.15
    x0, y0, x1, y1 = [int(v) for v in (max(x - h * .7, -140), max(y - h * 1.2, -140), min(x + h * .7, W + 140), min(y + h * .14, H + 140))]
    ims, d, P = calque(x0, y0, x1, y1, f, CHAIR); q = h * f; X, Y = P(x, y); N = M.NOW; dk, md, lt = shade_of(CHAIR, .62), shade_of(CHAIR, .28), light_of(CHAIR, .30); w1 = max(1, int(q * .004))
    sp = S(walk) if walk is not None else 0; X += sp * q * .016 + q * .003 * S(N * 2.1)
    if walk is not None: aL = (aL[0] + 12 * sp, aL[1] - 16 * sp); aR = (aR[0] - 12 * sp, aR[1] + 16 * sp)
    A = lambda u, v: (X + u * q, Y - v * q); pg = lambda p, c: d.polygon([A(*z) for z in p], fill=c); r = np.random.default_rng(106)
    for s in (-1, 1):
        lv = max(0, sp * s) * .06; hp, kn, ft = A(s * .065, .42), A(s * .105, .22 + lv), A(s * .085, .02 + lv)
        limb(d, [hp, kn], q * .066, md); limb(d, [kn, ft], q * .048, md); d.ellipse([ft[0] - q * .065, ft[1] - q * .022, ft[0] + q * .065, ft[1] + q * .022], fill=dk)
    pg([(-.115, .40), (-.135, .55), (-.180, .68), (-.150, .775), (-.055, .80), (.060, .80), (.160, .770), (.180, .66), (.130, .54), (.110, .40), (0, .37)], CHAIR)
    pg([(.060, .80), (.160, .770), (.180, .66), (.130, .54), (.110, .40), (.050, .40), (.085, .62)], md)
    for i in range(6):
        v = .70 - i * .042
        for s in (-1, 1): d.line([A(s * .012, v), A(s * .060, v - .012), A(s * (.120 - i * .007), v - .040)], fill=dk, width=w1 * 2, joint="curve")
    for _ in range(150):
        u, v = r.uniform(-.14, .14), r.uniform(.40, .78); k = q * r.uniform(.002, .010); p = A(u, v); d.ellipse([p[0] - k, p[1] - k * 1.4, p[0] + k, p[1] + k * 1.4], fill=(md if r.random() < .6 else shade_of(CHAIR, .45) if r.random() < .6 else (96, 62, 44)))
    for i in range(14):                                  # coulures noires
        u = r.uniform(-.14, .14); v = r.uniform(.40, .62); ln = r.uniform(.05, .16) * (1 + .25 * S(N * 2 + i)); d.line([A(u, v), A(u + .004, v - ln)], fill=NOIR, width=w1 * 2); p = A(u + .004, v - ln); k = q * .008; d.ellipse([p[0] - k, p[1] - k, p[0] + k, p[1] + k * 1.8], fill=NOIR)
    out = {}
    for s, a in ((-1, aL), (1, aR)):
        S0 = A(s * .150, .735); e, m = arm_pts(*S0, q * .23, q * .22, a[0], a[1], s); limb(d, [S0, e], q * .054, CHAIR); limb(d, [e, m], q * .040, md)
        d.ellipse([S0[0] - q * .040, S0[1] - q * .036, S0[0] + q * .040, S0[1] + q * .036], fill=CHAIR); d.line([lerp(S0, e, .15), lerp(S0, e, .85)], fill=dk, width=w1 * 2); d.line([lerp(e, m, .1), lerp(e, m, .9)], fill=NOIR, width=w1)
        hand(d, m, e, q * 1.0, dk, 2.1, True); out[s] = (m[0] / f + x0, m[1] / f + y0)
    hx, hy = A(tilt * .08, .845); ct, st = math.cos(tilt), math.sin(tilt); B = lambda u, v: (hx + (u * ct - v * st) * q, hy + (u * st + v * ct) * q)
    el = lambda u, v, a, b, col: d.polygon([B(u + a * math.cos(z), v + b * math.sin(z)) for z in np.arange(0, 6.28, .2)], fill=col)
    el(0, -.005, .082, .102, CHAIR); el(.040, .0, .036, .086, md); el(-.014, -.060, .045, .028, lt)
    for s in (-1, 1):
        d.polygon([B(s * .074, -.030), B(s * .104, -.014), B(s * .080, .030)], fill=md)
        el(s * .032, -.012, .026, .022 + .003 * s, NOIR); p = B(s * .030, -.008); k = q * .0062; d.ellipse([p[0] - k, p[1] - k, p[0] + k, p[1] + k], fill=(232, 222, 190))
        d.line([B(s * .008, -.040), B(s * .038, -.048), B(s * .066, -.030)], fill=dk, width=w1 * 3, joint="curve")
        d.line([B(s * .066, .020), B(s * .052, .052)], fill=dk, width=w1 * 2)
        for z in range(3): d.line([B(s * .020, -.066 - z * .012), B(s * .056, -.060 - z * .010)], fill=md, width=w1)
    d.polygon([B(0, .000), B(-.014, .034), B(.014, .034)], fill=dk)
    o = .012 + .045 * max(rire, M.PARLE); haut = [B(u, .050 + .010 * (1 - (u / .058) ** 2) - .016 * (u / .058) ** 4) for u in np.linspace(-.058, .058, 13)]; bas = [B(u, .050 + (o + .010) * (1 - (u / .058) ** 2) - .012 * (u / .058) ** 4) for u in np.linspace(.058, -.058, 13)]
    d.polygon(haut + bas, fill=(30, 8, 6)); d.line(haut + bas + [haut[0]], fill=dk, width=w1 * 2)
    for z in range(9): u = -.044 + z * .011; v = .050 + .010 * (1 - (u / .058) ** 2); d.polygon([B(u - .0045, v), B(u + .0045, v), B(u, v + .014 + .004 * (z % 2))], fill=(206, 188, 140))
    for u, ln in ((-.03, .06), (.022, .09), (.045, .04)): d.line([B(u, .09), B(u, .09 + ln * (1 + .3 * S(N * 2.4 + u * 90)))], fill=NOIR, width=w1 * 2)
    if incline: ims = ims.rotate(incline, Image.BICUBIC, center=(X, Y - q * .1))
    if ombre: a = ims.getchannel("A"); ims = Image.blend(ims, Image.new("RGBA", ims.size, (8, 10, 12, 255)), ombre); ims.putalpha(a)
    ims = horreur(ims, 106, .8, .85)
    relief(img, ims, x0, y0, h, f, alpha)
    if yeux and not incline:
        for s in (-1, 1): p = B(s * .030, -.008); lueur(img, p[0] / f + x0, p[1] / f + y0, max(7, h * .028), (255, 236, 190), yeux)
    if fume > 0:
        for k in range(8): v = (t_() * .5 + k / 8) % 1; lueur(img, x + h * (.18 * S(k * 2.4)), y - h * (.35 + .6 * v), h * (.05 + .10 * v), (214, 214, 200), .55 * fume * (1 - v))
    out["tete"] = (hx / f + x0, hy / f + y0); return out
def t_(): return M.NOW

# ================= outils =================
def froid(k=1.0, d=(0, -1)): lumiere(d=d, rim=(204, 226, 220), sh=(8, 12, 20), ks=.70, kr=.46 * k, cast=.30, co=(10, 18))
def chaud(d=(-.6, -.6), k=1.0): lumiere(d=d, rim=(255, 196, 120), sh=(22, 10, 18), ks=.66, kr=.48 * k, cast=.34, co=(16, 14))
def toi(img, x, y, h, **k): return perso(img, x, y, h, 'garde', **k)
def air(img, t, y=1300, a=.22): fog(img, y, t, 34, a, (140, 150, 128)); motes(img, t, (60, 400, 1020, 1750), (220, 214, 190), 80)
def soussol(t, a=0.0):
    img = fond("soussol"); k = .28 if S(t * 27) > .88 and S(t * 2.7) > .3 else 0; faisceau(img, (300, 380, 350), (80, 640, 1650), (255, 214, 150), .13, 30); return assombrir(img, a + k) if a or k else img
def tache(img, cx, cy, rx, ry, t, seed=5):
    """flaque / tache de pourriture noire, bords qui rampent, veines"""
    if rx < 6: return img
    r = np.random.default_rng(seed); n = 34; an = np.linspace(0, 6.28, n)[:-1]; ra = r.uniform(.78, 1.18, n - 1)
    p = [(cx + math.cos(a) * rx * (q + .06 * S(t * 3 + a * 5)), cy + math.sin(a) * ry * (q + .06 * S(t * 2 + a * 7))) for a, q in zip(an, ra)]
    d = ImageDraw.Draw(img)
    for a in an[::3]:
        v = [(cx + math.cos(a) * rx * .9, cy + math.sin(a) * ry * .9)]
        for k in range(4): a2 = a + r.uniform(-.6, .6); v.append((v[-1][0] + math.cos(a2) * rx * .16, v[-1][1] + math.sin(a2) * ry * .16))
        d.line(v, fill=(22, 14, 10), width=max(2, int(min(rx, ry) * .03)), joint="curve")
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(p, fill=255); img.paste((10, 6, 5), (0, 0), m.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(img)
    d.line(p + [p[0]], fill=(52, 32, 20), width=12, joint="curve")
    for k in range(16):
        x = cx + r.uniform(-.65, .65) * rx; y = cy + r.uniform(-.6, .6) * ry; b = (t * .7 + r.uniform(0, 1)) % 1; q = 6 + 22 * b; d.ellipse([x - q, y - q * .6, x + q, y + q * .6], outline=(int(90 - 60 * b), int(60 - 40 * b), int(40 - 26 * b)), width=4)
    return img
def main_noire(img, x0, y0, x1, y1, gros, t, col=None):
    """bras pourri qui part de (x0, y0) vers la main en (x1, y1)"""
    col = col or CHAIR; ims, d, P = calque(-200, -200, W + 200, H + 200, 1.0, col); mx, my = x1, y1 + 8 * S(t * 7); el = ((x0 + mx) / 2 + 40, (y0 + my) / 2 + 60)
    limb(d, [P(x0, y0), P(*el)], gros, col); limb(d, [P(*el), P(mx, my)], gros * .72, shade_of(col, .2)); d.line([P(x0, y0), P(*el), P(mx, my)], fill=shade_of(col, .55), width=max(3, int(gros * .12)), joint="curve")
    hand(d, P(mx, my), P(*el), gros * 17, shade_of(col, .42), 2.2, True); relief(img, ims, -200, -200, 900, 1.0)

# ================= plans =================
def v_descente(t, e, u):          # tu descends l'escalier, vu de dos
    img = fond("escalier").copy(); froid(); k = ease(u); h = 900 - 300 * k; y = 1900 - 620 * (1 - k) * 0 - 420 * k; ombre_sol(img, 540, y, h * .2, h * .03, .6); toi(img, 540, y, h, back=True, walk=t * 6.5); air(img, t); return img
def v_lampe(t, e, u):             # ta lampe balaie le sous-sol
    img = soussol(t, .35); froid(1.1); x = 240 + 160 * u; ombre_sol(img, x, 1800, 170, 26); toi(img, x, 1800, 860, walk=t * 6, look=(.12 * S(t * 2), 0), aR=(62, 96))
    cible = 720 + 200 * S(t * 2.1); faisceau(img, (x + 150, x + 170, 1350), (cible - 190, cible + 190, 640), (255, 240, 200), .30, 20); lueur(img, cible, 690, 240, (255, 236, 190), .35); air(img, t); return img
def v_tache(t, e, u):             # la tache noire s'agrandit sur le mur
    img = soussol(t); tache(img, 540, 840, 60 + 300 * ease(u), 90 + 430 * ease(u), t); froid(); air(img, t); return img
def v_toi_recule(t, e, u):
    img = soussol(t); tache(img, 800, 800, 250 + 60 * u, 380 + 80 * u, t); chaud(); k = ease(u); x = 430 - 160 * k; ombre_sol(img, x, 1810, 200, 30); toi(img, x, 1810, 960, expr="inquiet", walk=t * 8, look=(.14, -.04)); air(img, t); return img
def v_gouttes(t, e, u):           # la rouille et la pourriture coulent des tuyaux
    img = fond("soussol").crop((200, 80, 700, 970)).resize((W, H), Image.BICUBIC); d = ImageDraw.Draw(img)
    for i, x in enumerate((230, 520, 800)):
        L = 140 + 300 * ((u * .8 + i * .33) % 1); d.line([(x, 620), (x + 6, 620 + L)], fill=NOIR, width=26); d.ellipse([x - 18, 600 + L, x + 30, 670 + L], fill=NOIR); y = 700 + L + 1400 * ((t * .9 + i * .4) % 1); d.ellipse([x - 8, y, x + 22, y + 46], fill=(30, 18, 10))
    air(img, t, 1500, .35); return img
def v_nez(t, e, u):               # ton visage : l'odeur
    img = assombrir(flou("soussol", 10), .25); chaud(); k = ease(u * 2); toi(img, 540, 2900, 2100, expr="inquiet", look=(.10 * S(t * 2), -.02), aR=(40 * k + 14, 170 * k + 6)); motes(img, t, (0, 0, W, H), (190, 180, 130), 120); return img
def v_dossier(t, e, u):           # le dossier tombe sur la table
    img = fond("bureau").copy(); chaud(d=(-.4, -.8)); k = ease(e / .28); ims, d, P = calque(60, 100, 1020, 1760, 1.4); tx = lambda x, y, s, z, c=(40, 34, 32): d.text(P(x, y), s, font=police(z * 1.4), fill=c, anchor="mm")
    d.polygon([P(150, 380), P(930, 360), P(952, 1560), P(170, 1590)], fill=(196, 158, 96)); d.polygon([P(196, 430), P(890, 414), P(906, 1520), P(212, 1540)], fill=(236, 230, 212)); tx(545, 500, "FONDATION SCP", 40); tx(545, 605, "SCP-106", 106, (150, 30, 26)); tx(545, 712, "LE VIEIL HOMME", 54)
    d.rectangle([*P(330, 790), *P(760, 1270)], fill=(48, 44, 38)); d.ellipse([*P(440, 860), *P(650, 1130)], fill=(116, 98, 76)); [d.ellipse([*P(x, 950), *P(x + 44, 990)], fill=NOIR) for x in (478, 570)]; d.arc([*P(470, 990), *P(622, 1090)], 20, 160, fill=NOIR, width=18)
    d.polygon([P(348, 1110), P(742, 1080), P(760, 1270), P(330, 1270)], fill=(30, 22, 16)); tx(545, 1390, "DANGER : KETER", 66, (150, 30, 26)); relief(img, ims, 60, 100, 900, 1.4)
    if k < 1: o = fond("bureau").copy(); o.paste(img, (0, int(-1500 * (1 - k)))); img = o
    motes(img, t, (0, 0, W, H), (255, 220, 170), 80); return img
def v_tache_photo(t, e, u):       # une tache noire ronge le dossier
    img = v_dossier(t, 9, 1.0); tache(img, 700, 1180, 40 + 300 * ease(u), 40 + 320 * ease(u), t, 9); return img
def v_traverse(t, e, u):          # il sort à moitié du mur
    img = soussol(t); tache(img, 540, 850, 380, 600, t); froid(); k = ease(u); vieux(img, 540, 1560 + 80 * k, 900 + 280 * k, walk=t * 4, aL=(40 + 20 * k, 60), aR=(40 + 20 * k, 60), alpha=.45 + .55 * k); air(img, t); return img
def v_prisonniers(t, e, u):       # sa collection : des mains piégées dans le noir
    img = Image.new("RGB", (W, H), (32, 22, 18)); tache(img, 540, 960, 900, 1300, t, 12); froid(); r = np.random.default_rng(8)
    for i, (x, y) in enumerate(((230, 700), (760, 560), (520, 1100), (180, 1420), (880, 1300), (600, 1560))):
        a = 90 * ease(u) * r.uniform(.5, 1); main_noire(img, x + r.uniform(-80, 80), y + 420, x + 16 * S(t * 5 + i), y - a, 58, t + i, (150, 140, 128))
    fog(img, 1400, t, 50, .5, (60, 50, 44)); return img
def v_main_mur(t, e, u):          # la main sort du béton
    img = assombrir(flou("soussol", 3), .1); tache(img, 420, 760, 320, 420, t); froid(1.2); k = ease(u * 1.3); main_noire(img, 300, 700, 380 + 380 * k, 800 + 260 * k, 90 + 50 * k, t); air(img, t); return img
def v_beton(t, e, u):             # le béton pourrit autour de ses doigts
    img = fond("soussol").crop((250, 500, 790, 1460)).resize((W, H), Image.BICUBIC); tache(img, 540, 900, 300 + 200 * u, 420 + 260 * u, t, 3); froid(1.3)
    for i in range(4): main_noire(img, 540, 900, 300 + i * 170, 1080 + 90 * S(i * 2) + 160 * ease(u), 46, t + i)
    return img
def v_visage(t, e, u):            # très gros plan : son sourire
    img = assombrir(flou("soussol", 10), .3); tache(img, 540, 900, 620, 800, t); froid(1.4, (.4, -.8)); vieux(img, 540, 3050, 2500, rire=.2 + .8 * ease(u), tilt=.14 * ease(u), yeux=.8, aL=(10, 10), aR=(10, 10)); return img
def v_oeil(t, e, u):              # ton œil grand ouvert : il s'y reflète
    c = Cv(W, H, (168, 112, 92)); c.light([(540, 900, 640, 760, (1.0, .84, .72), 1.1)], (.28, .22, .24)); c.noise(5, 9); img = c.out()
    grand_oeil(img, 540, 950, 480, (90, 112, 92), (.40, .40), 1.0, rouge=.3, seed=6); vieux(img, 560, 1110, 270, yeux=.5); return img
def v_course(t, e, u):            # tu cours vers la porte, de dos
    img = fond("porte").copy(); k = ease(u); z = .55 + .35 * k; p = img.resize((int(W * z), int(H * z)), Image.LANCZOS); b = assombrir(flou("couloir", 4), .2); b.paste(p, (540 - p.width // 2, 800 - p.height // 2)); chaud(); toi(b, 540 + 40 * S(t * 11), 2350 - 200 * k, 1250 - 200 * k, back=True, walk=t * 13); air(b, t); return b
def v_bloquee(t, e, u):           # tu tires le volant : il ne bouge pas
    img = fond("porte").copy(); chaud(); j = 14 * S(t * 34); ombre_sol(img, 560, 1840, 280, 34); toi(img, 560 + j, 1870, 1150, back=True, aL=(120, 160), aR=(120, 160)); lueur(img, 540, 330, 380, (255, 50, 36), .3 + .35 * max(0, S(t * 9))); return img
def v_casier_court(t, e, u):      # tu te glisses dans un casier
    img = fond("vestiaire").copy(); froid(); d = ImageDraw.Draw(img); d.rectangle([448, 430, 632, 1420], fill=(14, 18, 18)); k = ease(u * 1.3); x = 960 - 420 * k; ombre_sol(img, x, 1700 - 260 * k, 170, 26); toi(img, x, 1700 - 260 * k, 900 - 100 * k, expr="peur", walk=t * 11, look=(-.14, 0))
    d = ImageDraw.Draw(img); d.polygon([(632, 430), (632 + 190 * (1 - k) + 4, 380), (632 + 190 * (1 - k) + 4, 1470), (632, 1420)], fill=(82, 104, 102)); return img
def fentes(img, hauteurs=(560, 760, 960)):
    m = Image.new("L", (W, H), 255); d = ImageDraw.Draw(m)
    for y in hauteurs: d.rounded_rectangle([130, y, 950, y + 130], 50, fill=0)
    img.paste((12, 16, 18), (0, 0), m.filter(ImageFilter.GaussianBlur(4))); return img
def v_fentes(t, e, u):            # vu du casier, par les fentes
    img = soussol(t); froid(); vieux(img, 920 - 300 * u, 1500, 1000, walk=t * 4, aL=(20, 8), aR=(30, 14)); return fentes(img)
def v_pieds(t, e, u):             # ses pieds collent au sol, traces noires
    img = fond("soussol").crop((200, 1100, 900, 1920)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)); froid()
    for i in range(3): tache(img, 320 + 260 * i % 560 + 60, 760 + 330 * i, 110, 60, t, 20 + i)
    vieux(img, 540, 1650 + 60 * u, 2700, walk=t * 4.5, yeux=0); tache(img, 540, 1720, 380, 110, t, 30); return img
def v_dedans(t, e, u):            # toi dans le noir, la main sur la bouche
    img = Image.new("RGB", (W, H), (26, 30, 32)); chaud(d=(0, -1), k=1.3); toi(img, 540 + 5 * S(t * 31), 2850, 2050, expr="peur", look=(.12 * S(t * 2.6), -.02), aR=(60, 196))
    for y in (840, 1010): lueur(img, 540 + 300 * S(t * 1.3), y, 420, (210, 230, 220), .20)
    return img
def v_fentes_proche(t, e, u):     # son œil dans la fente
    img = assombrir(flou("soussol", 6), .3); froid(1.4, (.3, -.8)); vieux(img, 540, 2900 + 100 * u, 2300 + 300 * u, rire=.3, yeux=.9, aL=(10, 10), aR=(10, 10)); return fentes(img, (660, 900, 1140))
def v_silence(t, e, u):           # le sous-sol vide, la lampe qui grésille
    img = soussol(t, .15 + .2 * max(0, S(t * 13))); froid(); air(img, t, 1500, .35); d = ImageDraw.Draw(img)
    for i in range(7): x = 160 + i * 130; y = 1500 + 90 * S(i * 2); d.ellipse([x, y, x + 90, y + 40], fill=(16, 10, 8))
    return img
def v_souffle(t, e, u):           # tu soupires, de profil dans le casier
    img = assombrir(flou("vestiaire", 8), .55); chaud(d=(-.8, -.3)); toi(img, 500, 2700, 1950, expr="inquiet", look=(.14, 0), aL=(14, 6), aR=(14, 6)); fog(img, 1100, t, 90, .18, (220, 230, 230)); return img
def v_bras_dos(t, e, u):          # la main traverse le métal derrière toi
    img = Image.new("RGB", (W, H), (50, 66, 66)); c = Cv(); beton(c, 0, 0, W, H, (84, 104, 102), 91, 420, 900); img = c.out(); tache(img, 830, 620, 80 + 200 * ease(u * 2), 100 + 260 * ease(u * 2), t)
    chaud(); toi(img, 440, 2650, 1850, expr="peur", look=(.14, -.06)); froid(1.2); k = ease(u * 1.4); main_noire(img, 1000, 560, 900 - 360 * k, 800 + 400 * k, 120, t); return img
def v_agrippe(t, e, u):           # ses doigts sur ton épaule
    img = assombrir(flou("vestiaire", 9), .35); chaud(); j = 10 * S(t * 41); toi(img, 620 + j, 3100, 2300, expr="peur", look=(-.10, -.04)); froid(1.3); main_noire(img, -100, 700, 330 + j, 1420, 190, t); return img
def v_fond_sol(t, e, u):          # le sol devient noir, tu t'enfonces
    img = soussol(t); k = ease(u * 1.2); tache(img, 540, 1640, 220 + 320 * k, 80 + 130 * k, t); chaud(); o = 1500 * 0; y = 1650 + 250 * k
    z = img.copy(); toi(z, 540 + 9 * S(t * 27), y, 940, expr="peur", aL=(120, 150), aR=(120, 150), look=(0, -.1)); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, W, 1640], fill=255); img.paste(z, (0, 0), m); tache(img, 540, 1690, 260 + 200 * k, 70 + 40 * k, t, 7); air(img, t); return img
def v_genoux(t, e, u):            # gros plan : tes jambes aspirées, des mains noires
    img = fond("soussol").crop((200, 1200, 880, 1920)).resize((W, H), Image.BICUBIC); ims, d, P = calque(0, 0, W, H, 1.2, (40, 46, 56)); k = ease(u)
    for s in (-1, 1): x = 540 + s * 190; limb(d, [P(x + s * 60, -100), P(x, 700 + 200 * k)], 250, (48, 56, 68)); limb(d, [P(x, 700 + 200 * k), P(x - s * 10, 1300 + 200 * k)], 190, (40, 46, 56))
    froid(); relief(img, ims, 0, 0, 900, 1.2); tache(img, 540, 1450 - 180 * k, 650, 330 + 100 * k, t)
    for s in (-1, 1): main_noire(img, 540 + s * 620, 1600, 540 + s * 250, 1250 - 260 * k, 80, t + s)
    return img
def v_grille(t, e, u):            # la grille du plafond explose, le loup tombe
    img = soussol(t); tache(img, 540, 1640, 430, 160, t); froid(1.2, (.3, -.8)); d = ImageDraw.Draw(img); d.rectangle([280, 0, 800, 240], fill=(120, 150, 180)); lueur(img, 540, 100, 420, (200, 224, 255), .7); faisceau(img, (300, 780, 100), (150, 930, 1700), (200, 224, 255), .28, 30)
    k = ease(e / .40); loup(img, 540, 560 + 1140 * k, 780 + 320 * k, aL=(140 - 80 * k, 130), aR=(140 - 80 * k, 130), gueule=1.0); debris(img, e, 60, 540, 220, (150, 156, 160), 1300, 11, 2100, (14, 56)); return cam(img, t, 1.05, shake=20 * math.exp(-max(0, e - .3) * 4))
def gros_loup(t, e, u, look=0.0, gueule=.3, f="soussol"):
    img = assombrir(flou(f, 10), .20); froid(1.4, (.4, -.8)); k = ease(u); loup(img, 540, 2520 + 130 * k, 1980 + 160 * k, gueule=gueule + .08 * S(t * 3), look=look, tilt=.05 * S(t * 2), bave=True); motes(img, t, (0, 0, W, H), (220, 214, 190), 80); return img
def v_loup_parle(t, e, u): return gros_loup(t, e, u, .35)
def v_arrache(t, e, u):           # il te saisit et te tire hors de la flaque
    img = soussol(t); froid(1.1, (.3, -.8)); k = ease(u * 1.5); tache(img, 640, 1680, 420, 150, t); ombre_sol(img, 280, 1780, 260, 30); o = loup(img, 280, 1780, 1100, aL=(30, 40), aR=(90 + 40 * k, 110 + 60 * k), look=.6, gueule=.5)
    chaud(); toi(img, 700 - 70 * k, 1900 - 620 * k, 760, expr="peur", incline=18 - 10 * k, aL=(130, 160), aR=(130, 160)); debris(img, e, 22, 650, 1660, (30, 18, 12), 1000, 5, 1800, (10, 34)); return cam(img, t, 1.04, shake=8)
def v_pose(t, e, u):              # tu atterris derrière lui
    img = soussol(t, .1); froid(); tache(img, 800, 1700, 260, 90, t); chaud(); ombre_sol(img, 240, 1800, 220, 30); toi(img, 240, 1800, 700 - 20 * u, expr="peur", look=(.14, -.1)); froid(1.2); ombre_sol(img, 650, 1760, 320, 40); loup(img, 650, 1760, 1150, dos=True, aL=(40 + 20 * u, 40), aR=(40 + 20 * u, 40)); air(img, t); return img
def v_coup(t, e, u):              # la patte traverse sa poitrine
    img = soussol(t, .1); froid(1.1, (.4, -.8)); k = ease(e / .28); ombre_sol(img, 690, 1760, 300, 36); vieux(img, 700, 1760, 1150, rire=.9, aL=(40, 70), aR=(40, 70)); ombre_sol(img, 250, 1780, 300, 36); loup(img, 230 + 80 * k, 1780, 1120, aL=(20, 30), aR=(60 + 45 * k, 100 - 10 * k), look=.9, gueule=.8)
    debris(img, e - .2, 40, 690, 1000, (44, 28, 18), 1100, 9, 1900, (10, 36)); return cam(img, t, 1.05, shake=18 * math.exp(-max(0, e - .2) * 4) if e > .2 else 4)
def v_rire(t, e, u):              # la plaie se referme, il rit
    img = assombrir(flou("soussol", 8), .2); froid(1.4, (.3, -.8)); vieux(img, 540, 2350, 1800, rire=.6 + .4 * abs(S(t * 9)), tilt=.12 * S(t * 3), aL=(30, 40), aR=(30, 40)); tache(img, 540, 1400, 190 * (1 - ease(u * 1.3)) + 8, 230 * (1 - ease(u * 1.3)) + 8, t, 4); return img
def v_bruler(t, e, u):            # sa main pourrie serre le bras du loup
    img = assombrir(flou("soussol", 7), .15); froid(1.2, (.4, -.8)); ims, d, P = calque(-200, 200, W + 200, H, 1.1, (86, 74, 68)); col = (86, 74, 68); limb(d, [P(-200, 1500), P(520, 1020)], 300, col); limb(d, [P(520, 1020), P(960, 800)], 220, col); fur(d, P(-100, 1430), P(900, 830), 260, 900, col, np.random.default_rng(3), 520, 90); hand(d, P(960, 800), P(520, 1020), 3000, shade_of(col, .35), 1.5, True); relief(img, ims, -200, 200, 900, 1.1)
    k = ease(u * 1.4); tache(img, 520, 1040, 60 + 210 * k, 60 + 150 * k, t, 14); main_noire(img, 1150, 1700, 520, 1050, 150, t)
    for i in range(7): v = (t * .8 + i / 7) % 1; lueur(img, 500 + 120 * S(i * 3), 1000 - 500 * v, 60 + 90 * v, (210, 210, 200), .55 * (1 - v))
    return cam(img, t, 1.04, shake=6 + 8 * u)
def v_hurle(t, e, u):             # il hurle de douleur
    img = assombrir(fond("soussol"), .12); froid(1.5, (.3, -.9)); ombre_sol(img, 540, 1770, 320, 40); loup(img, 540, 1770, 1250, hurle=True, tilt=.04 * S(t * 26), aL=(60, 90), aR=(60 + 20 * S(t * 22), 130)); air(img, t); return cam(img, t, 1.0 + .10 * u, (540, 800), shake=9)
def v_regard_levier(t, e, u):     # ses yeux jaunes : le levier s'y reflète
    c = Cv(W, H, (64, 50, 44)); r = np.random.default_rng(12)
    for _ in range(2200): x, y = r.uniform(0, W), r.uniform(200, 1700); a = math.atan2(y - 960, x - 540) + r.uniform(-.2, .2); l_ = r.uniform(30, 90); c.l([(x, y), (x + math.cos(a) * l_, y + math.sin(a) * l_)], r.uniform(1, 4), jit((100, 80, 66), r, 26))
    img = c.out(); look = .5 * ease((u - .2) / .4)
    for s, x in ((-1, 290), (1, 790)):
        grand_oeil(img, x, 920, 236, (250, 180, 40), (.13, .62), .86, look=look, rouge=.15, seed=8 + s); d = ImageDraw.Draw(img); d.rectangle([x + 20 + look * 70, 860, x + 40 + look * 70, 990], fill=(236, 60, 40))
    return img
def v_panneau(t, e, u):           # le panneau des projecteurs
    img = fond("levier").copy(); d = ImageDraw.Draw(img); d.line([(540, 1100), (540, 860)], fill=(150, 156, 150), width=46); d.ellipse([478, 790, 602, 914], fill=(190, 40, 30)); lueur(img, 540, 852, 130, (255, 90, 60), .3 + .3 * max(0, S(t * 8))); return cam(img, t, 1.0 + .12 * ease(u), (540, 880))
def v_tire(t, e, u):              # la patte abat le levier
    img = fond("levier").copy(); k = ease((e - .15) / .22); d = ImageDraw.Draw(img); hy = 852 + 330 * k; d.line([(540, 1000), (540, hy)], fill=(150, 156, 150), width=46); d.ellipse([478, hy - 62, 602, hy + 62], fill=(190, 40, 30))
    ims, d, P = calque(0, 200, W + 200, H, 1.2, (84, 72, 66)); col = (84, 72, 66); limb(d, [P(1300, hy + 420), P(620, hy - 40)], 210, col); fur(d, P(1200, hy + 360), P(620, hy - 40), 230, 900, col, np.random.default_rng(5), 300, 80); hand(d, P(620, hy - 40), P(900, hy + 120), 2700, shade_of(col, .35), 1.45, True); relief(img, ims, 0, 200, 900, 1.2)
    if e > .37: img = Image.blend(img, Image.new("RGB", (W, H), (255, 250, 226)), max(0, .9 - (e - .37) * 2.6))
    return cam(img, t, 1.04, shake=22 * math.exp(-max(0, e - .37) * 4) if e > .37 else 3)
def projos(img, k=1.0):
    for x in (120, 540, 960): faisceau(img, (x - 50, x + 50, 0), (x - 330, x + 330, 1750), (255, 250, 222), .30 * k, 30); lueur(img, x, 40, 260, (255, 252, 230), .95 * k)
    return img
def v_lumiere(t, e, u):           # les projecteurs l'aveuglent : il fume
    img = assombrir(fond("soussol"), .05); lumiere(d=(0, -1), rim=(255, 252, 228), sh=(30, 20, 14), ks=.55, kr=.8, cast=.3, co=(10, 18)); j = 18 * S(t * 33); ombre_sol(img, 540, 1760, 300, 40); vieux(img, 540 + j, 1760, 1220, aL=(130, 170), aR=(130, 170), rire=1.0, tilt=.14 * S(t * 7), fume=1.0, yeux=0); projos(img, ease(e / .2)); return cam(img, t, 1.04, shake=9)
def v_fume(t, e, u):              # très gros plan : son visage brûle
    img = assombrir(flou("soussol", 9), .05); lumiere(d=(0, -1), rim=(255, 252, 228), sh=(30, 20, 14), ks=.55, kr=.8, cast=.3, co=(10, 18)); vieux(img, 540 + 24 * S(t * 37), 3000, 2450, rire=1.0, tilt=.1 * S(t * 11), fume=1.0, yeux=0, aL=(20, 20), aR=(20, 20)); projos(img, .7); return img
def v_fond_vieux(t, e, u):        # il s'enfonce dans le sol
    img = soussol(t); projos(img, .7); tache(img, 540, 1640, 460, 170, t); lumiere(d=(0, -1), rim=(255, 250, 222), sh=(24, 16, 12), ks=.6, kr=.6, cast=.2, co=(10, 18)); k = ease(u * 1.15); z = img.copy(); vieux(z, 540 + 10 * S(t * 30), 1680 + 960 * k, 1080, aL=(150, 180), aR=(150, 180), rire=1.0, fume=1 - k, yeux=0); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, W, 1650], fill=255); img.paste(z, (0, 0), m); tache(img, 540, 1700, 420, 90, t, 7); return cam(img, t, 1.03, shake=8)
def v_flaque_reste(t, e, u):      # il ne reste qu'une flaque, une main disparaît
    img = fond("soussol").crop((200, 1100, 880, 1920)).resize((W, H), Image.BICUBIC); tache(img, 540, 1100, 520 - 90 * u, 330 - 60 * u, t); froid(); k = ease(u)
    if k < .93: main_noire(img, 540, 1200 + 200 * k, 540, 650 + 600 * k, 100, t); tache(img, 540, 1240, 300, 130, t, 7)
    air(img, t); return img
def v_tourne(t, e, u):            # le loup se retourne vers toi
    img = soussol(t, .1); froid(1.3, (.3, -.8)); ombre_sol(img, 540, 1760, 340, 40); k = u > .45; loup(img, 540, 1760 + 90 * k, 1150 + 230 * k, dos=not k, look=0, gueule=.4 if k else 0, aL=(30, 30), aR=(30, 30)); tache(img, 140, 1780, 200, 70, t); air(img, t); return img
def v_faim(t, e, u): return gros_loup(t, e, u, 0.0, .55)
def v_optA(t, e, u):              # A : tu grimpes à l'échelle
    img = assombrir(fond("soussol"), .2); d = ImageDraw.Draw(img); d.ellipse([330, 30, 750, 250], fill=(150, 176, 204)); lueur(img, 540, 140, 420, (200, 224, 255), .7)
    for x in (430, 650): d.line([(x, 140), (x, 1800)], fill=(150, 144, 130), width=30)
    for y in range(260, 1800, 120): d.line([(430, y), (650, y)], fill=(120, 116, 106), width=22)
    chaud(); y = 1800 - 420 * ease(u); toi(img, 540 + 10 * S(t * 9), y, 820, back=True, walk=t * 9, aL=(140 + 20 * S(t * 9), 170), aR=(140 - 20 * S(t * 9), 170)); return img
def v_optB(t, e, u):              # B : tu sautes dans la flaque noire
    img = soussol(t, .15); k = ease(u); tache(img, 540, 1620, 460, 180, t); chaud(); z = img.copy(); toi(z, 540, 1360 + 520 * k ** 2, 820, expr="peur", aL=(130, 160), aR=(130, 160), incline=8 * S(t * 3)); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, W, 1630], fill=255); img.paste(z, (0, 0), m); tache(img, 540, 1690, 330, 80, t, 7); return img
def v_decompte(t, e, u):          # le loup approche, la flaque remue
    img = assombrir(flou("soussol", 3), .2); froid(1.3, (.4, -.8)); tache(img, 180, 1760, 280 + 20 * S(t * 3), 120, t); loup(img, 600, 2150 + 280 * u, 1300 + 300 * u, walk=t * 4, gueule=.5 + .3 * u, look=0); motes(img, t, (0, 0, W, H), (220, 214, 190), 90); return img
def v_doigts(t, e, u):            # une main noire ressort de la flaque
    img = fond("soussol").crop((200, 1100, 880, 1920)).resize((W, H), Image.BICUBIC); froid(1.2); tache(img, 540, 1150, 500, 320, t); k = ease(u * 1.3); main_noire(img, 540, 1500, 560, 1150 - 420 * k, 110, t); tache(img, 540, 1350, 330, 150, t, 7); return img
def v_yeux_noir(t, e, u):         # dans le noir, deux yeux jaunes… puis un sourire
    img = assombrir(fond("couloir"), .7); froid(1.6, (.4, -.8))
    if u < .5:
        loup(img, 540, 2300, 1500, ombre=.75, gueule=.3 * u)
    else:
        tache(img, 540, 900, 500, 700, t); vieux(img, 540, 2600, 2000, ombre=.3, rire=.8, yeux=1.0, aL=(10, 10), aR=(10, 10))
    return img

def base(i, e, u, t):
    if i == 100:      # portrait du tueur
        img = assombrir(flou("soussol", 7), .2); tache(img, 540, 900, 560, 760, t); froid(1.4, (.5, -.8)); vieux(img, 540, 2750 + 60 * u, 2100 + 80 * u, yeux=.9, rire=.5 + .4 * u, aL=(10, 10), aR=(10, 10)); return img
    img = assombrir(flou("soussol", 9), .15); froid(1.3, (.4, -.8)); loup(img, 540, 2500 + 50 * u, 1760 + 90 * u, gueule=.3 + .6 * ease((u - .45) / .2), tilt=.06 * S(t * 4), aL=(50, 130), aR=(50, 130)); motes(img, t, (0, 0, W, H), (220, 214, 190), 90); return img

SHOTS = {      # scène -> [(moment, plan)]
 0: [(0, v_descente), (.52, v_lampe)],
 1: [(0, v_tache), (.55, v_toi_recule)],
 2: [(0, v_gouttes), (.52, v_nez)],
 3: [(0, v_dossier), (.55, v_tache_photo)],
 4: [(0, v_traverse), (.48, v_prisonniers)],
 5: [(0, v_main_mur), (.55, v_beton)],
 6: [(0, v_visage), (.55, v_oeil)],
 7: [(0, v_course), (.48, v_bloquee)],
 8: [(0, v_casier_court), (.55, v_fentes)],
 9: [(0, v_pieds), (.52, v_dedans)],
 10: [(0, v_silence), (.55, v_souffle)],
 11: [(0, v_bras_dos), (.52, v_agrippe)],
 12: [(0, v_fond_sol), (.52, v_genoux)],
 13: [(0, v_grille), ("dit", v_loup_parle)],
 14: [(0, v_arrache), (.55, v_pose)],
 15: [(0, v_coup), (.52, v_rire)],
 16: [(0, v_bruler), (.55, v_hurle)],
 17: [(0, v_regard_levier), (.34, v_panneau), (.66, v_tire)],
 18: [(0, v_lumiere), (.52, v_fume)],
 19: [(0, v_fond_vieux), (.55, v_flaque_reste)],
 20: [(0, v_tourne), ("dit", v_faim)],
 21: [(0, v_optA), (.27, v_optB), (.50, v_decompte)],      # le choix A / B, puis le décompte
 22: [(0, v_doigts), (.55, v_yeux_noir)],                  # l'appel à commenter
}
PLAN_CHOIX = 21
CHOIX_ANIME = True
PARLANTS = (13, 20)
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
CAMERA = {
 "v_descente": [(0, 1.04, 540, 1000, "c")], "v_tache": [(0, 1.03, 540, 900, "c")], "v_dossier": [(0, 1.03, 540, 950, "c")], "v_traverse": [(0, 1.04, 540, 900, "choc")],
 "v_visage": [(0, 1.04, 540, 900, "choc")], "v_bloquee": [(0, 1.05, 540, 1100, "c")], "v_bras_dos": [(0, 1.04, 600, 1000, "choc")], "v_agrippe": [(0, 1.05, 540, 1200, "choc")],
 "v_grille": [(0, 1.03, 540, 960, "choc")], "v_loup_parle": [(0, 1.08, 540, 880, "choc")], "v_coup": [(0, 1.05, 600, 1100, "choc")], "v_lumiere": [(0, 1.04, 540, 900, "choc")], "v_faim": [(0, 1.10, 540, 870, "choc")],
 100: [(0, 1.03, 540, 960, "c")], 101: [(0, 1.03, 540, 960, "c")],
}
ICONES = {"A": (21, .12), "B": (21, .38)}
